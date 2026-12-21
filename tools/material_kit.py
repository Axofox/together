#!/usr/bin/env python3
"""Material kit: repeating textures for the game (style/STYLE.md, section 6).

  python3 tools/material_kit.py        writes site/assets/materials/<name>_{color,normal,orm}.webp + aging.png

Same recipes as the Blender test sheet (2026-12-21), rebuilt so every edge tiles. Per material:
  color   base colour with painted depth (dark gaps, light tops), sRGB
  normal  bumps, OpenGL direction (green = up)
  orm     R soft shadows (ambient occlusion), G roughness, B height (the aging layer uses it to find gaps)
aging.png holds four repeating noises (R mid, G big, B fine, A streaks) for dust, dirt, wear and moss,
which site/materials-kit.js adds on top, so clean and aged share one texture set.
"""
import math
import pathlib
import numpy as np
from PIL import Image, ImageDraw

OUT = pathlib.Path(__file__).resolve().parent.parent / 'site/assets/materials'
N, SIZE = 1024, 512                       # work at N, save at SIZE
g = (np.arange(N) + .5) / N
U, V = np.meshgrid(g, g[::-1])            # U right, V up, 0..1 over one tile


def perlin(u, v, px, py, seed):
    r = np.random.default_rng(seed)
    a = r.uniform(0, 2 * np.pi, (py, px))
    gx, gy = np.cos(a), np.sin(a)
    x, y = u * px, v * py
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - i, y - j
    s = lambda t: t * t * t * (t * (t * 6 - 15) + 10)

    def c(di, dj):
        jj, ii = (j + dj) % py, (i + di) % px
        return gx[jj, ii] * (fx - di) + gy[jj, ii] * (fy - dj)
    sx, sy = s(fx), s(fy)
    return (c(0, 0) * (1 - sx) + c(1, 0) * sx) * (1 - sy) + (c(0, 1) * (1 - sx) + c(1, 1) * sx) * sy


def fbm(px, py, seed, oct=5, rough=.55, u=None, v=None):
    """Repeating cloud noise around .5; px, py = lumps per tile."""
    u, v = U if u is None else u, V if v is None else v
    t, a, n = 0, 1., 0
    for o in range(oct):
        t = t + a * perlin(u, v, px << o, py << o, seed + o)
        n += a
        a *= rough
    return np.clip(.5 + t / n * 1.15, 0, 1)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ramp(x, *stops):
    p = [s[0] for s in stops]
    c = np.array([np.atleast_1d(s[1]) for s in stops], float)
    r = np.stack([np.interp(x, p, c[:, k]) for k in range(c.shape[1])], -1)
    return r if c.shape[1] > 1 else r[..., 0]


def mix(a, b, f):
    return a + (np.asarray(b) - a) * f[..., None]


def blur(x, sigma):                       # repeating gaussian blur, sigma in tiles
    f = np.fft.fftfreq(N) * N
    k = np.exp(-2 * (np.pi * sigma) ** 2 * (f[:, None] ** 2 + f[None] ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(x) * k))


def cells(pts):
    """Repeating cells: distance to the nearest edge, the cell's number, distance to its centre."""
    f1 = np.full((N, N), 9.)
    f2 = f1.copy()
    n1, n2 = np.zeros((N, N), int), np.zeros((N, N), int)
    P = np.array([(x + a, y + b, k) for k, (x, y) in enumerate(pts) for a in (-1, 0, 1) for b in (-1, 0, 1)
                  if -.3 < x + a < 1.3 and -.3 < y + b < 1.3])
    for m, (x, y, _) in enumerate(P):
        d = (U - x) ** 2 + (V - y) ** 2
        a = d < f1
        b = ~a & (d < f2)
        f2, n2 = np.where(a, f1, np.where(b, d, f2)), np.where(a, n1, np.where(b, m, n2))
        f1, n1 = np.where(a, d, f1), np.where(a, m, n1)
    sep = np.hypot(P[n1, 0] - P[n2, 0], P[n1, 1] - P[n2, 1])
    return (f2 - f1) / (2 * sep), P[n1, 2].astype(int), np.sqrt(f1)


def save(name, col, H, rough, metres, depth, cav=.3, ao=1.):
    """col linear 0..1, H height 0..1, depth in metres over a tile of `metres`."""
    H = np.clip(H, 0, 1)
    shade = np.clip(1 - ao * 2.4 * np.clip(blur(H, .012) - H, 0, 1) - ao * 1.2 * np.clip(blur(H, .035) - H, 0, 1), .25, 1)
    col = np.clip(col * ramp(H, (0, cav), (.45, .86), (1, 1.12))[..., None], 0, 1)
    s = depth / metres * N
    nx = -(np.roll(H, -1, 1) - np.roll(H, 1, 1)) / 2 * s
    ny = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / 2 * s            # rows run downwards, green = up
    n = np.stack([nx, ny, np.ones_like(H)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    srgb = np.where(col < .0031308, col * 12.92, 1.055 * np.maximum(col, 1e-6) ** (1 / 2.4) - .055)
    rough = np.broadcast_to(rough, H.shape)
    for kind, a in (('color', srgb), ('normal', n * .5 + .5), ('orm', np.stack([shade, rough, H], -1))):
        im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('uint8')).resize((SIZE, SIZE), Image.BOX)
        im.save(OUT / f'{name}_{kind}.webp', quality=88 if kind == 'color' else 92, method=6)


def wood():                               # 5 planks along U
    rows = 5
    y = V * rows
    k = np.floor(y).astype(int)
    fr = y - k
    r = np.random.default_rng(5)
    rnd, off = r.permutation(rows) / (rows - 1), r.uniform(0, 1, rows)
    u = (U + off[k]) % 1
    warp = (fbm(3, 5, 11, 3) - .5) * .035
    grain = fbm(3, 48, 20, 5, .62, u, (V + warp) % 1)
    crack = ss(.31, .36, fbm(2, 70, 40, 3, .5, u, (V + warp) % 1))
    gap = ramp(np.minimum(fr, 1 - fr), (.02, 0), (.06, .6), (.16, 1))
    joint = np.abs((u - .5 + .5) % 1 - .5)                            # plank ends
    gap = gap * ramp(joint, (.003, .1), (.012, 1))
    c = ramp(grain, (.3, (.16, .065, .025)), (.5, (.38, .185, .08)), (.7, (.60, .34, .165))) * (.66 + .44 * rnd[k])[..., None]
    save('wood', c, gap * (.55 + .4 * grain + .16 * crack - .1), ramp(grain, (.3, .82), (.7, .58)), 1.2, .035)


def stone():
    r = np.random.default_rng(12)
    pts = [((i + .5 + (j % 2) * .5 + r.uniform(-.24, .24)) / 4 % 1, (j + .5 + r.uniform(-.17, .17)) / 6) for j in range(6) for i in range(4)]
    wu, wv = (fbm(5, 5, 60, 3) - .5) * .035, (fbm(5, 5, 70, 3) - .5) * .035
    global U, V
    U0, V0 = U, V
    U, V = (U + wu), (V + wv)
    e, k, _ = cells(pts)
    U, V = U0, V0
    e = blur(e, .003)
    f = ramp(e, (.006, 0), (.020, .55), (.038, .84), (.07, 1))
    n = fbm(6, 6, 80, 6, .6)
    t = ramp(r.random(len(pts))[k], (.1, (.27, .25, .24)), (.5, (.42, .37, .31)), (.9, (.56, .49, .39)))
    lift = r.uniform(.82, 1, len(pts))[k]
    c = mix(np.array([.12, .095, .075]), t * ramp(n, (.3, .74), (.7, 1.08))[..., None], ss(0, .4, f))
    save('stone', c, f * lift * (.74 + .4 * n - .06), .88, 1.6, .055, cav=.22)


def plaster():
    b, f = fbm(3, 6, 100, 4), fbm(14, 14, 110, 4)
    save('plaster', ramp(b, (.3, (.72, .65, .53)), (.7, (.88, .82, .71))), .15 + .75 * b + .2 * f, .93, 2.4, .05, cav=.66, ao=.5)


def tiles():                              # 6 rows, 5 across, rounded lower edges, upper row overlaps the lower
    rows, cols = 6, 5
    w = V * rows + (fbm(4, 4, 130, 2) - .5) * .16
    r = np.random.default_rng(8)
    tint = r.random((rows, cols))
    H, ID = np.full((N, N), .05), np.zeros((N, N))
    base = np.floor(w).astype(int)
    for d in (-1, 0, 1):                                              # the row above lies on top
        row = base + d
        y = w - row                                                   # 0 at the lower edge of this row
        x = U * cols + (row % 2) * .5
        dx = np.abs(x % 1 - .5) * 2
        lip = y + .10 - .34 * dx ** 2.6
        on = (lip > 0) & (dx < .955)
        h = ramp(lip, (0, .5), (.07, .96), (1.1, .42), (2, .05)) * ramp(dx, (.80, 1), (.955, .72))
        H = np.where(on, h, H)
        ID = np.where(on, tint[row % rows, np.floor(x).astype(int) % cols], ID)
    n = fbm(9, 9, 140, 5)
    c = ramp(ID, (0, (.34, .09, .04)), (.5, (.52, .155, .06)), (1, (.66, .25, .10))) * ramp(n, (.3, .75), (.7, 1.05))[..., None]
    save('tiles', c, blur(H, .0012) * (.92 + .16 * n), .74, 1.6, .06, cav=.15)


def grass():                              # thousands of painted blades, later blades on top
    r = np.random.default_rng(3)
    big = fbm(3, 3, 150, 4)
    col, hgt = Image.new('RGB', (N, N), (34, 52, 16)), Image.new('L', (N, N), 40)
    dc, dh = ImageDraw.Draw(col), ImageDraw.Draw(hgt)
    lo, mi, hi = np.array([58, 92, 26]), np.array([112, 146, 52]), np.array([176, 186, 92])
    for i in range(15000):
        t = i / 15000
        x, y = r.uniform(0, N, 2)
        a = r.normal(1.35, .75)
        ln, wd = r.uniform(18, 44), r.uniform(2.2, 4.6)
        dx, dy = math.cos(a), -math.sin(a)
        bend = r.uniform(-.35, .35)
        b = np.clip(t * .75 + r.normal(.1, .16) + (big[int(y) % N, int(x) % N] - .5) * .9, 0, 1)
        c = lo + (mi - lo) * min(1, b * 2) + (hi - mi) * max(0, b * 2 - 1)
        tip = (x + dx * ln - dy * ln * bend, y + dy * ln + dx * ln * bend)
        mid = (x + dx * ln * .5, y + dy * ln * .5)
        poly = [(x - dy * wd / 2, y + dx * wd / 2), (mid[0] - dy * wd / 2, mid[1] + dx * wd / 2), tip,
                (mid[0] + dy * wd / 2, mid[1] - dx * wd / 2), (x + dy * wd / 2, y - dx * wd / 2)]
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                if -60 < x + ox < N + 60 and -60 < y + oy < N + 60:
                    q = [(px + ox, py + oy) for px, py in poly]
                    dc.polygon(q, fill=tuple(int(v) for v in c))
                    dh.polygon(q, fill=int(60 + 150 * t + r.uniform(0, 40)))
    s = np.asarray(col) / 255.
    H = np.asarray(hgt) / 255.
    save('grass', s ** 2.2, blur(H, .0012), .92, 1.8, .03, cav=.5)


def paper():
    f, b = fbm(20, 60, 170, 3), fbm(3, 3, 180, 4)
    crease = lambda k, s: np.abs(fbm(k, k, s, 2) - .5) * 2
    fold = np.minimum(ramp(np.abs(U - .5), (0, .3), (.012, 1)), ramp(np.abs(V - .5), (0, .3), (.012, 1)))
    H = .25 + .55 * crease(3, 190) + .3 * crease(6, 195) + .22 * fold + .05 * f
    save('paper', ramp(b, (.3, (.70, .55, .34)), (.6, (.86, .75, .55))) * ramp(f, (.35, .9), (.6, 1.))[..., None], H, .95, 1., .03, cav=.74, ao=.5)


def copper():                             # hammered plates, seams top and bottom of the tile, rivets beside them
    r = np.random.default_rng(21)
    _, _, d = cells(r.random((150, 2)))
    ham = blur(ss(.0, .06, d), .006)
    dv = np.minimum(V, 1 - V)
    seam = ramp(np.abs(dv - .10), (0, 0), (.012, 1))
    riv = ramp(np.hypot((U * 6 % 1 - .5) / 6, dv - .045), (0, 1), (.016, .8), (.024, 0))
    c = ramp(ham, (.1, (.82, .35, .165)), (.9, (.92, .44, .22)))
    save('copper', c, .42 * seam + .5 * riv + .10 * ham, ramp(fbm(7, 7, 210, 5), (.3, .2), (.7, .38)), 1., .02, cav=.55)


def ripples():                            # only the bumps are used: the colour is made in the game
    a = fbm(4, 4, 230, 3, .45)
    H = .6 * (1 - np.abs(a - .5) * 2) + .4 * fbm(7, 7, 240, 2)
    save('water', np.full((N, N, 3), .5), H, .08, 2., .07)




def aging():
    a = [fbm(5, 5, 300, 6, .68), fbm(2, 2, 310, 5, .62), fbm(26, 26, 320, 3), fbm(16, 1, 330, 4, .6)]
    a = [np.interp(x, np.quantile(x, [0, .02, .5, .98, 1]), [0, .1, .5, .9, 1]) for x in a]   # same spread for each, so thresholds are predictable
    Image.fromarray((np.stack(a, -1) * 255).astype('uint8'), 'RGBA').resize((256, 256), Image.BOX).save(OUT / 'aging.png')


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        for j in [ex.submit(f) for f in (wood, stone, plaster, tiles, grass, paper, copper, ripples, aging)]:
            j.result()
    for p in sorted(OUT.iterdir()):
        print(p.name, p.stat().st_size // 1024, 'KB')
