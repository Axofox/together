"""Home level 1, the teapot cottage: one room, swoop roof, copper teapot on the chimney.

It is the Studio's Painted House without its upper floor and steam engine (same walls, roof curve and stones),
rebuilt with few triangles, an open door, a floor and furniture. Mirrored left to right so the door stays where the
old hut had it. Painted textures are drawn here and embedded, so the house is one file.

Run: python3 tools/first_house.py   (needs numpy and pillow, no Blender)
Writes site/assets/buildings/hut.json (glTF: an empty with `shell` and `roof`, game data in its extras).

Coordinates below are Blender's: x right, y back, z up, metres. The door faces -y.
"""
import base64
import io
import json
import math
import os
import random
from math import cos, pi, sin

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'site', 'assets', 'buildings', 'hut.json')
rnd = random.Random(1221)

X, Y, WALL, TOP = 2.0, 1.6, .2, 2.6          # half width, half depth, wall thickness, wall top
FLOOR = .055                                 # the game's invisible floor is at 0.06
DOOR, DOOR_R, SPRING = .6, .55, 1.68         # door middle, half width, height where the arch starts
LEAN = math.tan(math.radians(2))             # calm house: the roof and chimney lean 2 degrees
CHIMNEY = (-1.05, .95)
# underside of the roof: distance from the ridge, height (the Painted House curve, 2.15 m lower)
CURVE = [(0, 5.38), (.4, 4.62), (.8, 3.97), (1.2, 3.41), (1.6, 2.97), (1.95, 2.78), (2.45, 2.63)]
TILE = {'Roof': 2.0, 'Wood': 1.6, 'Stone': 1.4, 'Plaster': 2.4}     # metres per texture repeat


# ---------------------------------------------------------------- painted textures
def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c]


def blotches(size, cells, seed):
    """Soft tileable noise, 0 to 1."""
    r = np.random.default_rng(seed).random((cells, cells)).astype(np.float32)
    big = np.tile(r, (3, 3))
    im = Image.fromarray((big * 255).astype(np.uint8)).resize((size * 3, size * 3), Image.BICUBIC)
    return np.asarray(im.crop((size, size, size * 2, size * 2)), np.float32) / 255


def finish(im, seed, amount=.16):
    a = np.asarray(im, np.float32)
    n = blotches(im.width, 5, seed) * .5 + blotches(im.width, 17, seed + 1) * .3 + blotches(im.width, 61, seed + 2) * .2
    return Image.fromarray(np.clip(a * (1 + (n[..., None] - .5) * 2 * amount), 0, 255).astype(np.uint8))


def shade(h, k):
    return tuple(int(max(0, min(255, int(h[i:i + 2], 16) * k))) for i in (1, 3, 5))


def paint_roof(s=512, rows=8, cols=6):
    """Chunky staggered tiles: light worn lip at the bottom, dark gap under the row above."""
    im = Image.new('RGB', (s, s), shade('#c46a4a', .42))
    d = ImageDraw.Draw(im)
    h, w = s / rows, s / cols
    for r in range(rows):
        for c in range(cols):
            tone = rnd.uniform(.86, 1.12)
            base = rnd.choice(['#c46a4a', '#c46a4a', '#b9612f', '#d77a3e'])
            x0, drop = (c + (r % 2) / 2) * w + 3, rnd.uniform(0, 5)
            for ox in (0, -s):
                for i in range(int(h) - 5):
                    t = i / (h - 6)
                    k = tone * (.62 + .42 * min(1, t * 2.4) + (.2 if t > .86 else 0))
                    inset = max(0, (t - .8) * 5) ** 2 * 7
                    d.line([(x0 + ox + inset, r * h + i + drop * .4), (x0 + ox + w - 7 - inset, r * h + i + drop * .4)], fill=shade(base, k))
    return finish(im, 3)


def paint_wood(s=256):
    im = Image.new('RGB', (s, s), '#c08a5a')
    d = ImageDraw.Draw(im)
    for _ in range(150):
        y, x, n = rnd.uniform(0, s), rnd.uniform(0, s), rnd.uniform(40, 200)
        a, col = rnd.uniform(1, 3), shade('#c08a5a', rnd.choice([.68, .78, .86, 1.12, 1.2]))
        for ox in (0, -s):
            d.line([(x + ox + t, y + a * sin((x + t) * 2 * pi / s)) for t in range(0, int(n), 6)], fill=col, width=rnd.choice([1, 1, 2, 3]))
    return finish(im.filter(ImageFilter.GaussianBlur(.6)), 9, .12)


def paint_flat(col, s, seed, amount):
    return finish(Image.new('RGB', (s, s), col), seed, amount)


def uri(im):
    b = io.BytesIO()
    im.save(b, 'JPEG', quality=86)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


# ---------------------------------------------------------------- geometry
parts = {'shell': {}, 'roof': {}}
node = 'shell'
sub = lambda a, b: [a[i] - b[i] for i in range(3)]
dot = lambda a, b: sum(p * q for p, q in zip(a, b))
cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
norm = lambda a: [v / (math.sqrt(dot(a, a)) or 1) for v in a]


def face(mat, pts, color, out, grain=None, off=(0, 0)):
    """One flat polygon that looks towards `out`. grain: the direction the wood runs."""
    n = cross(sub(pts[1], pts[0]), sub(pts[2], pts[0]))
    if dot(n, n) < 1e-12 and len(pts) > 3: n = cross(sub(pts[2], pts[0]), sub(pts[3], pts[0]))
    if dot(n, out) < 0: pts, n = pts[::-1], [-v for v in n]
    n = norm(n)
    u = grain if grain and abs(dot(grain, n)) < .8 else ([1, 0, 0] if abs(n[0]) < .7 else [0, 1, 0])
    u = norm(sub(u, [v * dot(u, n) for v in n]))
    v = cross(n, u)
    k = TILE.get(mat, 1)
    P = parts[node].setdefault(mat, {'p': [], 'u': [], 'c': []})
    if node == 'roof': shift = lambda p: [p[0] + LEAN * max(0, p[2] - TOP), p[1], p[2]]
    else: shift = lambda p: p
    for i in range(1, len(pts) - 1):
        for p in (pts[0], pts[i], pts[i + 1]):
            q = shift(p)
            P['p'].append((q[0], q[2], -q[1]))                     # glTF is Y up
            P['u'].append((dot(p, u) / k + off[0], -dot(p, v) / k + off[1]))
            P['c'].append(color)


def tint(c, jitter=.05):
    k = 1 + rnd.uniform(-jitter, jitter)
    return [v * k for v in (lin(c) if isinstance(c, str) else c)]


def solid(mat, a, b, color, along=None, skip=()):
    """A convex block between two outlines with the same number of corners (a at the start, b at the end)."""
    mid = [sum(p[i] for p in a + b) / len(a + b) for i in range(3)]
    n, one = len(a), mat == 'Plaster'                              # plaster runs on over the seams, every other part is its own piece
    col, off = tint(color, 0 if one else .05), (0, 0) if one else (rnd.random(), rnd.random())
    faces = [a, b] + [[a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]] for i in range(n)]
    for i, f in enumerate(faces):
        if i in skip: continue
        c = [sum(p[k] for p in f) / len(f) for k in range(3)]
        face(mat, f, col, sub(c, mid), along, off)


WHITE = (1, 1, 1)


def box(mat, x, y, z, color=WHITE, inset=None, skip=()):
    """Box from ranges. inset = (axis, sign, metres): that side is smaller, like a dressed stone.
    skip: sides nobody can see, as '-z', '+x'."""
    R = [x, y, z]
    size = [r[1] - r[0] for r in R]
    ax = max(range(3), key=lambda i: size[i])
    s = inset[0] if inset else 2
    o = [i for i in range(3) if i != s]
    ends = []
    for side, val in ((-1, R[s][0]), (1, R[s][1])):
        d = inset[2] if inset and inset[1] == side else 0
        ring = []
        for p, q in ((0, 0), (1, 0), (1, 1), (0, 1)):
            v = [0, 0, 0]
            v[s] = val
            v[o[0]] = R[o[0]][p] + (d if p == 0 else -d) * (1 + .6 * rnd.random() if d else 1)
            v[o[1]] = R[o[1]][q] + (d if q == 0 else -d) * (1 + .6 * rnd.random() if d else 1)
            ring.append(v)
        ends.append(ring)
    names = {('-' if i == 0 else '+') + 'xyz'[s]: i for i in (0, 1)}
    names.update({'-' + 'xyz'[o[1]]: 2, '+' + 'xyz'[o[0]]: 3, '+' + 'xyz'[o[1]]: 4, '-' + 'xyz'[o[0]]: 5})
    solid(mat, ends[0], ends[1], color, [float(i == ax) for i in range(3)], [names[k] for k in skip])


def lathe(mat, prof, c, color, n=10):
    cols = [tint(color, .06) for _ in range(n)]
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        for j in range(n):
            a, b = 2 * pi * j / n, 2 * pi * (j + 1) / n
            P = lambda r, t, z: [c[0] + r * cos(t), c[1] + r * sin(t), c[2] + z]
            f = [P(r0, a, z0), P(r0, b, z0), P(r1, b, z1), P(r1, a, z1)]
            if r0 < 1e-6: f = f[1:]
            elif r1 < 1e-6: f = f[:3]
            m = (a + b) / 2
            face(mat, f, cols[j], [cos(m) * (z1 - z0), sin(m) * (z1 - z0), r0 - r1])


def tube(mat, pts, radii, color, n=6, end=True):
    """A bent pipe in the x-z plane."""
    rings = []
    for i, p in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        t = norm(sub(b, a))
        s = [-t[2], 0, t[0]]
        rings.append([[p[k] + radii[i] * (cos(2 * pi * j / n) * s[k] + (sin(2 * pi * j / n) if k == 1 else 0)) for k in range(3)] for j in range(n)])
    for i in range(len(pts) - 1):
        solid(mat, rings[i], rings[i + 1], color, None, (0,) if end and i == len(pts) - 2 else (0, 1))


# ---------------------------------------------------------------- the shell
box('Wood', (-X + WALL, X - WALL), (-Y + WALL, Y - WALL), (-.05, FLOOR), skip=('-z',))
box('Wood', (DOOR - DOOR_R, DOOR + DOOR_R), (-Y, -Y + WALL), (-.05, FLOOR), skip=('-z',))     # threshold

IN_X, IN_Y = (-X + WALL, X - WALL), (-Y + WALL, Y - WALL)
WIN = (.92, 1.84)                                              # window sill and head


def wall(axis, sign, windows, door=False):
    """One plaster wall with real openings. axis 'y': front or back wall, 'x': a side wall (between the other two)."""
    span = (-X, X) if axis == 'y' else IN_Y
    out = sign * (Y if axis == 'y' else X)
    thick = tuple(sorted((out, out - sign * WALL)))
    put = lambda a, z, mat='Plaster', t=thick, **k: box(mat, a, t, z, **k) if axis == 'y' else box(mat, t, a, z, **k)
    gap = DOOR_R + .13
    lo, hi = ('-x', '+x') if axis == 'y' else ('-y', '+y')     # no faces inside the wall: frames and stones cover the openings
    holes = [(c - w, c + w, WIN) for c, w in windows] + ([(DOOR - gap, DOOR + gap, None)] if door else [])
    at = span[0]
    for a, b, z in sorted(holes):
        put((at, a), (-.4, TOP), skip=(hi,) if axis == 'y' and at == span[0] else (lo, hi)); at = b
        if z:
            put((a, b), (-.4, z[0]), skip=(lo, hi)); put((a, b), (z[1], TOP), skip=(lo, hi))
            window(axis, sign, out, (a + b) / 2, (b - a) / 2)
        else:                                                  # plaster over the arch follows its curve
            n = 6
            for i in range(n):
                t0, t1 = pi - pi * i / n, pi - pi * (i + 1) / n
                p = [(DOOR + gap * cos(t), SPRING + gap * sin(t)) for t in (t0, t1)]
                ring = lambda y: [[p[0][0], y, p[0][1]], [p[1][0], y, p[1][1]], [p[1][0], y, TOP], [p[0][0], y, TOP]]
                solid('Plaster', ring(thick[0]), ring(thick[1]), WHITE, None, (3, 5))
    put((at, span[1]), (-.4, TOP), skip=(lo,) if axis == 'y' else (lo, hi))
    # stone plinth, a little proud of the plaster and sunk into the ground
    base = tuple(sorted((out - sign * .02, out + sign * .06)))
    ends = (-X - .06, X + .06) if axis == 'y' else (-Y, Y)
    runs = [(ends[0], DOOR - .85), (DOOR + .85, ends[1])] if door else [ends]
    for r in runs: put(r, (-.42, .17), 'Stone', base, color='#d8d0c4', skip=('-z',))


def window(axis, sign, out, c, w):
    def put(a, z, d, mat='Wood', color='#b0805a', **k):         # d = depth range, measured outwards from the wall face
        t = tuple(sorted((out + sign * d[0], out + sign * d[1])))
        box(mat, a, t, z, color, **k) if axis == 'y' else box(mat, t, a, z, color, **k)
    f = .07
    lo, hi = WIN
    put((c - w, c + w), (lo, hi), (-.13, -.10), 'Glow', '#ffae3c')
    for a in ((c - w, c - w + f), (c + w - f, c + w)): put(a, (lo, hi), (-WALL - .02, .03))
    for z in ((lo, lo + f), (hi - f, hi)): put((c - w + f, c + w - f), z, (-WALL - .015, .025))
    put((c - .025, c + .025), (lo + f, hi - f), (-.17, -.05))
    put((c - w + f, c + w - f), (lo + .52, lo + .57), (-.165, -.055))
    axis_n = 1 if axis == 'y' else 0
    put((c - w - .12, c + w + .12), (lo - .15, lo), (-.02, .16), 'Stone', WHITE, inset=(axis_n, sign, .02))
    put((c - w - .1, c + w + .1), (hi, hi + .19), (-.02, .11), 'Stone', WHITE, inset=(axis_n, sign, .025))


wall('y', -1, [(-.95, .42)], door=True)
wall('y', 1, [(.95, .42)])
wall('x', -1, [(0, .42)])
wall('x', 1, [(0, .42)])

# corner stones, long and short in turn on the two faces
for sx in (-1, 1):
    for sy in (-1, 1):
        z = .17
        for i in range(5):
            h = rnd.uniform(.4, .5) if i < 4 else TOP - .04 - z
            lx, ly = (.46, WALL - .02) if i % 2 else (WALL - .02, .46)
            q = rnd.uniform(.05, .08)
            xr, yr = sorted((sx * (X - lx), sx * (X + q))), sorted((sy * (Y - ly), sy * (Y + q)))
            box('Stone', xr, yr, (z + .012, z + h - .012), rnd.choice([WHITE, '#e6ded2', '#efe6da']), inset=(2, 1, .018), skip=('-z',) if i else ())
            z += h

# door arch: jamb stones, then wedge stones round the arch
YF = (-Y - .13, -Y + WALL + .02)
for s in (-1, 1):
    z = -.3
    for i, h in enumerate((.62, .36, .42, .3, .28)):
        w = .25 if i % 2 else .33
        a = sorted((DOOR + s * DOOR_R, DOOR + s * (DOOR_R + w)))
        box('Stone', a, YF, (z + .008, min(z + h, SPRING) - .008), rnd.choice([WHITE, '#e6ded2']), inset=(1, -1, .02))
        z += h
for i in range(7):
    g = .02
    t0, t1 = pi * i / 7 + g, pi * (i + 1) / 7 - g
    R = DOOR_R + (.31 if i == 3 else .25)
    ring = lambda y, k: [[DOOR + r * cos(t), y, SPRING + r * sin(t)] for r, t in ((DOOR_R + k, t0), (R - k, t0), (R - k, t1), (DOOR_R + k, t1))]
    solid('Stone', ring(YF[0] - (.03 if i == 3 else 0), .015), ring(YF[1], 0), rnd.choice([WHITE, '#e6ded2', '#efe6da']))
# doorstep: two worn slabs, low enough to walk over
box('Stone', (DOOR - .85, DOOR + .85), (-Y - .55, -Y - .02), (-.3, .05), '#e6ded2', inset=(2, 1, .03), skip=('-z',))

# the door stands open: hinged on the right, turned into the room
A = math.radians(112)
hinge = (DOOR + DOOR_R - .03, -Y + WALL + .05)


def leaf(u, v, d):
    """Door coordinates (u from the hinge, v up, d thickness) to the room."""
    return [hinge[0] - u * cos(A) + d * sin(A) * -1, hinge[1] + u * sin(A) - d * cos(A), v]


W = 2 * DOOR_R - .08
for i in range(4):                                             # four boards with an arched top
    u0, u1 = W * i / 4 + .004, W * (i + 1) / 4 - .004
    top = lambda u: SPRING + math.sqrt(max(0, (W / 2) ** 2 - (u - W / 2) ** 2)) - .02
    ring = lambda d: [leaf(u0, FLOOR + .02, d), leaf(u1, FLOOR + .02, d), leaf(u1, top(u1), d), leaf(u0, top(u0), d)]
    solid('Wood', ring(0), ring(.06), '#c98a5c', [0, 0, 1])
for v in (.45, 1.45):                                          # iron straps on both sides
    ring = lambda d: [leaf(0, v, d), leaf(W - .1, v, d), leaf(W - .1, v + .07, d), leaf(0, v + .07, d)]
    solid('Paint', ring(-.015), ring(.075), '#55595e')
ring = lambda d: [leaf(W - .15, 1.02, d), leaf(W - .08, 1.02, d), leaf(W - .08, 1.12, d), leaf(W - .15, 1.12, d)]
solid('Paint', ring(-.06), ring(.12), '#e2b23c')

# lamp by the door, on a bracket; the lamp hangs straight down
LX = DOOR + 1.12
box('Paint', (LX - .025, LX + .025), (-Y - .34, -Y + .02), (2.3, 2.35), '#55595e')
box('Paint', (LX - .012, LX + .012), (-Y - .3, -Y - .276), (2.2, 2.31), '#55595e')
lathe('Paint', [(.13, 0), (0, .1)], (LX, -Y - .288, 2.13), '#55595e', 4)
box('Glow', (LX - .06, LX + .06), (-Y - .348, -Y - .228), (1.95, 2.135), '#ffc46b')
box('Paint', (LX - .08, LX + .08), (-Y - .368, -Y - .208), (1.92, 1.952), '#b55a2d')

# ceiling beam ends under the eaves, front and back alike, and the wall plate they carry
for sy in (-1, 1):
    for i in range(6):
        x = -1.75 + i * .7
        box('Wood', (x - .08, x + .08), sorted((sy * (Y - .02), sy * (Y + .38))), (TOP - .15, TOP + .01), '#a97a55')

# ---------------------------------------------------------------- the room
stove = (-1.28, 1.02)
box('Stone', (stove[0] - .46, stove[0] + .46), (stove[1] - .4, stove[1] + .36), (FLOOR - .01, FLOOR + .05), '#e6ded2')
lathe('Paint', [(.24, .05), (.32, .16), (.32, .62), (.35, .66), (.35, .71), (0, .74)], (*stove, FLOOR), '#55595e', 9)
box('Glow', (stove[0] - .13, stove[0] + .13), (stove[1] - .335, stove[1] - .28), (.3, .5), '#ff9a3e')
lathe('Paint', [(.075, .7), (.075, 2.75)], (stove[0], stove[1] + .1, FLOOR), '#b55a2d', 7)
lathe('Paint', [(.11, 1.5), (.11, 1.58)], (stove[0], stove[1] + .1, FLOOR), '#e2b23c', 7)
lathe('Paint', [(.0, .745), (.1, .745), (.12, .82), (.06, .9), (0, .92)], (stove[0] + .13, stove[1] - .13, FLOOR), '#d09a49', 7)   # the everyday kettle

bx, by = (.1, 1.72), (.66, 1.36)                               # bed along the back wall, under the window
box('Wood', bx, by, (.2, .36), '#b0805a')
box('Wood', (bx[1] - .08, bx[1]), (by[0] - .03, by[1] + .02), (FLOOR, .92), '#a97a55')
box('Wood', (bx[0], bx[0] + .08), (by[0] - .03, by[1] + .02), (FLOOR, .62), '#a97a55')
box('Paint', (bx[0] + .09, bx[1] - .09), (by[0] + .03, by[1] - .03), (.36, .5), '#efe8da')
box('Paint', (bx[0] + .085, bx[1] - .52), (by[0] - .02, by[1] - .01), (.38, .55), '#5f7f8f', inset=(2, 1, .03))
box('Paint', (bx[1] - .46, bx[1] - .13), (by[0] + .1, by[1] - .1), (.5, .62), '#efe8da', inset=(2, 1, .05))

tx, ty = -1.25, -.95                                           # table and stool under the front window
box('Wood', (tx - .42, tx + .42), (ty - .34, ty + .34), (.6, .67), '#c0906a')
for a in (-1, 1):
    for b in (-1, 1): box('Wood', sorted((tx + a * .3, tx + a * .38)), sorted((ty + b * .22, ty + b * .3)), (FLOOR, .6), '#a97a55', skip=('+z', '-z'))
lathe('Paint', [(.05, 0), (.06, .1), (0, .1)], (tx + .15, ty + .05, .67), '#efe8da', 6)
lathe('Paint', [(.0, 0), (.09, .0), (.11, .05), (0, .06)], (tx - .15, ty - .05, .67), '#d65a4f', 7)
box('Wood', (tx - .17, tx + .17), (ty + .5, ty + .84), (.36, .42), '#c0906a')
for a in (-1, 1): box('Wood', sorted((tx + a * .08, tx + a * .14)), (ty + .54, ty + .8), (FLOOR, .36), '#a97a55', skip=('+z', '-z'))
lathe('Paint', [(.62, FLOOR), (.62, FLOOR + .015), (.44, FLOOR + .017)], (.1, -.2, 0), '#d65a4f', 12)      # round rug
lathe('Paint', [(.44, FLOOR + .017), (0, FLOOR + .017)], (.1, -.2, 0), '#e9d3b0', 12)

# ---------------------------------------------------------------- the roof (hidden while you are inside)
node = 'roof'
EAVE = 2.42                                                    # half length along the ridge
for sy in (-1, 1): box('Wood', (-X - .03, X + .03), sorted((sy * 1.72, sy * 1.94)), (TOP, TOP + .175), '#a97a55')
for sx in (-1, 1): box('Wood', sorted((sx * (X - .3), sx * (X + .05))), (-1.72, 1.72), (TOP, TOP + .17), '#a97a55')


def curve(d):
    for (a, za), (b, zb) in zip(CURVE, CURVE[1:]):
        if d <= b: return za + (zb - za) * (d - a) / (b - a)
    return CURVE[-1][1]


THICK, NX = .2, 4
dip = lambda x: -.05 * (1 - (x / EAVE) ** 2)                   # long lines sag a little
run = [0]
for (a, za), (b, zb) in zip(CURVE, CURVE[1:]): run.append(run[-1] + math.hypot(b - a, zb - za))
for s in (-1, 1):
    tone = tint(WHITE, 0)
    for i in range(len(CURVE) - 1):
        (d0, z0), (d1, z1) = CURVE[i], CURVE[i + 1]
        up = [0, s * (z0 - z1), d1 - d0]
        for k in range(NX):
            x0, x1 = -EAVE + 2 * EAVE * k / NX, -EAVE + 2 * EAVE * (k + 1) / NX
            quad = [[x, s * d, z + THICK + dip(x)] for x, d, z in ((x0, d0, z0), (x1, d0, z0), (x1, d1, z1), (x0, d1, z1))]
            face('Roof', quad, tone, up)
            P = parts['roof']['Roof']                          # tile rows follow the slope: v is the distance from the ridge
            for m in range(-6, 0):
                x, y = P['p'][m][0] - LEAN * (P['p'][m][1] - TOP), -P['p'][m][2]
                P['u'][m] = (s * x / TILE['Roof'] + .13 * s, (run[i] if abs(abs(y) - d0) < 1e-6 else run[i + 1]) / TILE['Roof'])
        face('Wood', [[x, s * d, z] for x, d, z in ((-EAVE, d0, z0), (EAVE, d0, z0), (EAVE, d1, z1), (-EAVE, d1, z1))], tint('#8a6248'), [-v for v in up], [1, 0, 0])
    d, z = CURVE[-1]
    for k in range(NX):
        x0, x1 = -EAVE + 2 * EAVE * k / NX, -EAVE + 2 * EAVE * (k + 1) / NX
        face('Roof', [[x0, s * d, z], [x1, s * d, z], [x1, s * d, z + THICK + dip(x1)], [x0, s * d, z + THICK + dip(x0)]], tint(WHITE), [0, s, 0])
# curved bargeboards, deeper than the roof is thick, meeting at a finial
for sx in (-1, 1):
    for s in (-1, 1):
        for i in range(len(CURVE) - 1):
            (d0, z0), (d1, z1) = CURVE[i], CURVE[i + 1]
            e = .07 if i == len(CURVE) - 2 else 0
            ring = lambda x: [[x, s * d0, z0 - .13], [x, s * (d1 + e), z1 - .13], [x, s * (d1 + e), z1 + THICK + .06], [x, s * d0, z0 + THICK + .06]]
            solid('Wood', ring(sx * (EAVE - .02)), ring(sx * (EAVE + .1)), '#9a6a48', norm([0, s * (d1 - d0), z1 - z0]), (3, 5) if i < len(CURVE) - 2 else (5,))
    box('Wood', sorted((sx * (EAVE - .04), sx * (EAVE + .14))), (-.08, .08), (5.0, 5.86), '#a97a55')
    # gable: plaster up to the roof, with a round attic window
    gx = sx * (X - .12)
    for i in range(5):
        (d0, z0), (d1, z1) = CURVE[i], CURVE[i + 1]
        for s in (-1, 1):
            face('Plaster', [[gx, s * d0, TOP + .15], [gx, s * d1, TOP + .15], [gx, s * d1, z1 + .03], [gx, s * d0, z0 + .03]], lin('#f6f0e6'), [sx, 0, 0])
    disc = lambda x, r: [[x, r * cos(2 * pi * j / 10), 3.75 + r * sin(2 * pi * j / 10)] for j in range(10)]
    solid('Wood', disc(gx - sx * .02, .42), disc(gx + sx * .1, .4), '#a97a55', None, (0,))
    solid('Lit', disc(gx + sx * .09, .31), disc(gx + sx * .115, .31), '#ffb84e', None, (0,))
    box('Wood', sorted((gx + sx * .1, gx + sx * .15)), (-.025, .025), (3.45, 4.05), '#a97a55')
    box('Wood', sorted((gx + sx * .1, gx + sx * .146)), (-.3, .3), (3.725, 3.775), '#a97a55')
# ridge caps
n = 7
for i in range(n):
    x0, x1 = -EAVE + 2 * EAVE * i / n - .02, -EAVE + 2 * EAVE * (i + 1) / n + .02
    h = CURVE[0][1] + THICK + rnd.uniform(.0, .025)
    ring = lambda x: [[x, -.23, h - .3 + dip(x)], [x, .23, h - .3 + dip(x)], [x, .1, h + .1 + dip(x)], [x, -.1, h + .1 + dip(x)]]
    solid('Clay', ring(x0), ring(x1), rnd.choice(['#b9612f', '#c46a4a', '#b8593c']))

# chimney with stone band and flashing, and the teapot it was built for
cx, cy = CHIMNEY
box('Plaster', (cx - .34, cx + .34), (cy - .34, cy + .34), (2.8, 6.38), '#f6f0e6', skip=('-z',))
foot = curve(cy + .4) + THICK
box('Paint', (cx - .39, cx + .39), (cy - .39, cy + .4), (foot - .06, foot + .07), '#55595e')
box('Stone', (cx - .42, cx + .42), (cy - .42, cy + .42), (6.36, 6.55), WHITE, inset=(2, 1, .03))
pot = (cx, cy, 6.53)
COPPER, BRASS = '#c8673a', '#d9a441'
lathe('Paint', [(.3, 0), (.33, .06), (.51, .22), (.55, .42), (.45, .62), (.3, .71)], pot, COPPER, 10)
lathe('Paint', [(.33, .69), (.34, .76), (.2, .86), (.05, .91), (.1, 1.02), (0, 1.09)], pot, BRASS, 8)
P = lambda x, z: [pot[0] - x, pot[1], pot[2] + z]
tube('Paint', [P(.42, .22), P(.66, .33), P(.79, .58), P(.95, .74)], [.16, .115, .08, .095], COPPER)
tube('Paint', [P(-.42, .6), P(-.7, .64), P(-.84, .42), P(-.74, .2), P(-.46, .17)], [.05] * 5, BRASS, 5)
SMOKE = [pot[0] - .95 + LEAN * 4.6, pot[1], pot[2] + .8]       # steam comes out of the spout

# ---------------------------------------------------------------- game data and export
walls = [[-1.9, -1.5, DOOR - .8, -1.5], [DOOR + .8, -1.5, 1.9, -1.5], [-1.9, 1.5, 1.9, 1.5], [-1.9, -1.5, -1.9, 1.5], [1.9, -1.5, 1.9, 1.5],
         [.25, .85, 1.7, .85], [stove[0], stove[1], stove[0] + .1, stove[1]], [tx, ty - .1, tx, ty + .65]]     # the last three: bed, stove, table and stool
extras = {'walls': json.dumps([[round(v, 3) for v in w] for w in walls]), 'footprint': '[-2.1, -1.8, 2.1, 1.8]',
          'door': json.dumps([DOOR, -1.8]), 'smoke': json.dumps([round(v, 3) for v in SMOKE]), 'level': 1}

images = [('Roof', paint_roof()), ('Wood', paint_wood()), ('Stone', paint_flat('#c2b7a2', 256, 21, .3)), ('Plaster', paint_flat('#fff0d4', 256, 33, .07))]
g = {'asset': {'version': '2.0', 'generator': 'tools/first_house.py'}, 'scene': 0, 'scenes': [{'nodes': [2]}],
     'nodes': [{'mesh': 0, 'name': 'shell'}, {'mesh': 1, 'name': 'roof'}, {'name': 'hut', 'children': [0, 1], 'extras': extras}],
     'images': [{'name': n, 'uri': uri(im)} for n, im in images], 'samplers': [{'wrapS': 10497, 'wrapT': 10497, 'magFilter': 9729, 'minFilter': 9987}],
     'textures': [{'source': i, 'sampler': 0} for i in range(len(images))], 'materials': [], 'meshes': [], 'accessors': [], 'bufferViews': []}
buf, mats, total = b'', {}, 0
for name in ('shell', 'roof'):
    prims = []
    for m, P in parts[name].items():
        if m not in mats:
            mats[m] = len(g['materials'])
            pbr = {'metallicFactor': 0, 'roughnessFactor': .85}
            tex = [i for i, (n, _) in enumerate(images) if n == m]
            if tex: pbr['baseColorTexture'] = {'index': tex[0]}
            g['materials'].append({'name': 'Together' + m, 'pbrMetallicRoughness': pbr})
        attr = {}
        for key, k, typ in (('POSITION', 'p', 'VEC3'), ('COLOR_0', 'c', 'VEC3')) + ((('TEXCOORD_0', 'u', 'VEC2'),) if any(n == m for n, _ in images) else ()):
            a = np.array(P[k], np.float32)
            attr[key] = len(g['accessors'])
            acc = {'bufferView': len(g['bufferViews']), 'componentType': 5126, 'count': len(a), 'type': typ}
            if k == 'p': acc.update(min=a.min(0).tolist(), max=a.max(0).tolist())
            g['accessors'].append(acc)
            g['bufferViews'].append({'buffer': 0, 'byteOffset': len(buf), 'byteLength': a.nbytes, 'target': 34962})
            buf += a.tobytes()
        total += len(P['p']) // 3
        prims.append({'attributes': attr, 'material': mats[m]})
    g['meshes'].append({'name': name, 'primitives': prims})
g['buffers'] = [{'byteLength': len(buf), 'uri': 'data:application/octet-stream;base64,' + base64.b64encode(buf).decode()}]
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w') as f: json.dump(g, f, separators=(',', ':'))
print(f'{total} triangles, {os.path.getsize(OUT) // 1024} KB', {n: {m: len(P["p"]) // 3 for m, P in q.items()} for n, q in parts.items()})
