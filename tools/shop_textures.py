"""Shared painted texture set for the wood workshop and the tool shop, made in Blender.

The way senior stylised artists do it:
1. sculpt: a dense mesh with big, then medium, then small shapes (planks, stones, tiles, plates)
2. bake that sculpt to a flat tile: normal, ambient occlusion, height
3. colour in layers, using the sculpt as the mask: base, variation per piece, dark warm gaps, light worn edges, dirt
4. bake base colour and ORM (occlusion R, roughness G, metal B) for the game

'metal' is neutral grey: brass and steel are the same maps with a tint.
Every tile repeats in both directions. Run: python3 tools/shop_textures.py [--size 1024] [--only wood,stone]
Writes assets/textures/shops/<name>_{color,normal,orm}.png (not in git, rebuilt by this script) and the
small copies the game loads, site/assets/shops/*.webp. Needs: bpy, numpy, scipy, pillow.
"""
import argparse
import os
import sys

import bpy
import numpy as np
from scipy.spatial import cKDTree

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'textures', 'shops')


# ------------------------------------------------------------------ repeating noise
def perlin(u, v, nu, nv, seed):
    """Gradient noise that repeats every 1 in u and v, nu by nv cells, about -1..1."""
    a = np.random.default_rng(seed).uniform(0, 2 * np.pi, (nv, nu))
    x, y = u * nu, v * nv
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - i, y - j
    def corner(di, dj):
        t = a[(j + dj) % nv, (i + di) % nu]
        return np.cos(t) * (fx - di) + np.sin(t) * (fy - dj)
    sx, sy = (t * t * t * (t * (t * 6 - 15) + 10) for t in (fx, fy))
    lo = corner(0, 0) * (1 - sx) + corner(1, 0) * sx
    hi = corner(0, 1) * (1 - sx) + corner(1, 1) * sx
    return (lo * (1 - sy) + hi * sy) * 1.5


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def cells(u, v, pts):
    """Nearest cell and the distance to its border, repeating."""
    n = len(pts)
    ring = np.array([(i, j) for j in (-1, 0, 1) for i in (-1, 0, 1)])
    allp = (pts[None] + ring[:, None]).reshape(-1, 2)
    q = np.stack([u.ravel() % 1, v.ravel() % 1], 1)
    near = cKDTree(allp).query(q, k=9, workers=-1)[1]
    d = q[:, None] - allp[near]
    b = allp[near[:, 1:]] - allp[near[:, :1]]
    edge = (np.linalg.norm(b, axis=2) / 2 - (d[:, :1] * b).sum(2) / np.linalg.norm(b, axis=2)).min(1)
    return (near[:, 0] % n).reshape(u.shape), edge.reshape(u.shape), d[:, 0, 0].reshape(u.shape), d[:, 0, 1].reshape(u.shape)


def curve(h, size, r):
    """How far the surface stands above its surroundings within r metres: + on worn edges, - in hollows."""
    n = len(h)
    f = np.fft.fftfreq(n, size / n)
    k = np.exp(-2 * (np.pi * r) ** 2 * (f[:, None] ** 2 + f[None] ** 2))
    return h - np.fft.ifft2(np.fft.fft2(h) * k).real


def relaxed(n, seed, rounds=12):
    p = np.random.default_rng(seed).random((n, 2))
    g = (np.arange(96) + .5) / 96
    u, v = np.meshgrid(g, g)
    for _ in range(rounds):
        d = np.stack([((u - x + .5) % 1 - .5) ** 2 + ((v - y + .5) % 1 - .5) ** 2 for x, y in p])
        own = d.argmin(0)
        for k in range(n):
            m = own == k
            if m.any():
                p[k, 0] = (p[k, 0] + (((u - p[k, 0] + .5) % 1 - .5)[m]).mean() * .8) % 1
                p[k, 1] = (p[k, 1] + (((v - p[k, 1] + .5) % 1 - .5)[m]).mean() * .8) % 1
    return p


# ------------------------------------------------------------------ the sculpts: height in metres + masks
def wood(u, v):
    """Eight boards, 25 cm each, grain along u."""
    rng = np.random.default_rng(4)
    n = 8
    wob = perlin(u, v, 5, 8, 11) * .010
    row = np.floor(v * n + wob * n * .5).astype(int) % n
    t = (v * n + wob * n * .5) % 1                                   # 0..1 across one board
    side = np.minimum(t, 1 - t) * .25                               # metres to the board edge
    side = side + perlin(u, v, 22, 40, 12) * .0035
    shift = rng.random(n)[row]
    uu = u + shift
    warp = perlin(uu, v, 3, 10, 13) * .55 + perlin(uu, v, 7, 24, 14) * .16
    knot = np.zeros_like(u)
    for _ in range(7):                                              # the grain flows round a few knots
        r, ku, kt = rng.integers(n), rng.random(), rng.uniform(.3, .7)
        x, y = ((u - ku + .5) % 1 - .5) * 2, (t - kt) * .25
        d = np.sqrt((x / 2.3) ** 2 + y ** 2)
        k = np.where(row == r, np.exp(-(d / .030) ** 2), 0)
        warp += k * 2.2
        knot = np.maximum(knot, np.where(row == r, smooth(.022, .012, d), 0))
    f = t * 4.2 + warp * 1.5 + shift * 9
    ring = np.abs((f % 1) * 2 - 1)
    ring = smooth(.0, .55, ring)                                     # wide soft ridges, thin valleys
    calm = smooth(-.35, .45, perlin(uu, v, 4, 16, 15))
    streak = perlin(uu, v, 5, 120, 16) * .6 + perlin(uu, v, 9, 220, 17) * .4
    crack = smooth(.055, .0, np.abs(perlin(uu, v, 3, 34, 18))) * smooth(.22, .5, perlin(uu, v, 5, 16, 19))
    body = smooth(0, .020, side)
    belly = (1 - (2 * t - 1) ** 2) * .004
    lift = (rng.random(n)[row] - .5) * .006
    h = body * (.018 + lift + belly) - (1 - ring) * .0032 * (0.3 + calm) + streak * .0011 - crack * .007 * body
    h += knot * .003 - smooth(.35, .75, knot) * smooth(1, .75, knot) * .004
    grain = np.clip((1 - ring) * (.25 + .75 * calm) * .8 + np.clip(-streak, 0, 1) * .45, 0, 1)
    return h, dict(piece=rng.permutation(n)[row] / (n - 1), grain=grain, dark=np.maximum(crack, knot * .8),
                   gap=1 - body, blotch=perlin(uu, v, 3, 9, 20) * .5 + .5)


def fbm(u, v, n, seed, octaves=4, m=None):
    """Rough natural surface: big lumps with ever smaller ones on top."""
    return sum(perlin(u, v, n * 2 ** i, (m or n) * 2 ** i, seed + i) * .55 ** i for i in range(octaves))


def courses(u, v, size, heights, wide, seed, joint, round_, rough):
    """Stones or bricks laid in rows, the way a mason does: joints never line up. Returns piece id, row, distance to the joint (m)."""
    rng = np.random.default_rng(seed)
    u = u + (perlin(u, v, 7, 7, seed + 1) * .6 + perlin(u, v, 24, 24, seed + 2) * .25) * rough / size
    v = (v + (perlin(u % 1, v, 6, 6, seed + 3) * .6 + perlin(u % 1, v, 24, 24, seed + 4) * .25) * rough / size) % 1
    u = u % 1
    tops = np.concatenate([[0], np.cumsum(heights)]) / np.sum(heights)
    row = np.clip(np.searchsorted(tops, v, side='right') - 1, 0, len(heights) - 1)
    own, d, fx, fy = (np.zeros(u.shape) for _ in range(4))
    n = 0
    for k in range(len(heights)):
        w = rng.uniform(*wide, int(round(size / np.mean(wide)))); w = w / w.sum()
        cut = np.concatenate([[0], np.cumsum(w)])
        x = (u - rng.random()) % 1
        i = np.clip(np.searchsorted(cut, x, side='right') - 1, 0, len(w) - 1)
        hx, hy = w[i] * size / 2, (tops[k + 1] - tops[k]) * size / 2
        px, py = (x - cut[i]) * size - hx, (v - tops[k]) * size - hy
        qx, qy = np.abs(px) - (hx - joint - round_), np.abs(py) - (hy - joint - round_)
        sd = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - round_
        m = row == k
        own[m], d[m], fx[m], fy[m] = (n + i)[m], -sd[m], (px / hx)[m], (py / hy)[m]
        n += len(w)
    return own.astype(int), n, d, fx, fy


def stone(u, v):
    """Field stones laid in rough rows with sunken lime mortar, weathered and a little mossy."""
    own, n, d, fx, fy = courses(u, v, 2, (.36, .27, .40, .25, .34, .38), (.30, .62), 61, .012, .055, .035)
    rng = np.random.default_rng(6)
    d = d + fbm(u, v, 18, 81, 3) * .006
    body = np.sqrt(np.clip(1 - (1 - np.clip(d / .050, 0, 1)) ** 2, 0, 1))
    tilt = fx * rng.uniform(-.010, .010, n)[own] + fy * rng.uniform(-.008, .008, n)[own]
    skin = fbm(u, v, 9, 91, 5) * .0085                               # broken, not polished
    layers = np.abs(fbm(u, v, 5, 97, 3, 12)) * .006                   # the bed of the rock shows as soft ledges
    pits = smooth(.55, .95, fbm(u, v, 44, 101, 2))
    h = body * (.034 + rng.uniform(-.008, .010, n)[own] + tilt + skin - layers - pits * .004)
    sandy = fbm(u, v, 60, 107, 2) * .0018
    h = np.where(body > .02, h + sandy * .4, .004 + sandy + fbm(u, v, 14, 111, 2) * .002)
    moss = smooth(.1, .75, fbm(u, v, 5, 115, 4)) * smooth(.75, .1, body)
    return h, dict(piece=rng.random(n)[own], hue=rng.random(n)[own] ** 1.6, grain=np.clip(smooth(.0, .9, -fbm(u, v, 11, 119, 4)) * .8 + pits * .5, 0, 1),
                   dark=0 * u, gap=(1 - smooth(0, .35, body)) * .75, age=moss * .8, blotch=fbm(u, v, 4, 123, 4) * .5 + .5)


def block(u, v):
    """The face of one dressed stone, no joints: tooled, pitted, stained. For corner stones, steps and arches."""
    skin = fbm(u, v, 4, 131, 5) * .010
    tool = perlin(u + perlin(u, v, 4, 4, 137) * .05, v, 5, 34, 138) * smooth(-.2, .5, perlin(u, v, 4, 4, 139)) * .0022
    pits = smooth(.72, 1.1, fbm(u, v, 26, 141, 2)) * .8
    chip = smooth(.40, .75, fbm(u, v, 5, 145, 4)) * .005
    return skin + tool - pits * .005 - chip, dict(piece=.5 + .4 * perlin(u, v, 2, 2, 149), hue=smooth(-.2, .8, fbm(u, v, 3, 151, 3)),
        grain=np.clip(pits + smooth(.1, .9, -fbm(u, v, 7, 153, 4)) * .7, 0, 1), dark=0 * u, gap=0 * u,
        age=smooth(.25, .85, fbm(u, v, 4, 157, 4)) * .55, blotch=fbm(u, v, 3, 161, 4) * .5 + .5)


def brick(u, v):
    """Old hand-made chimney bricks, soot in the joints. 1 m tile, ten courses."""
    own, n, d, fx, fy = courses(u, v, 1, (1.0, .96, 1.04, 1.0, .97, 1.03, 1.0, .98, 1.04, .98), (.21, .27), 171, .006, .012, .008)
    rng = np.random.default_rng(12)
    d = d + fbm(u, v, 24, 181, 3) * .0028
    body = smooth(0, .014, d)
    broken = (rng.random(n)[own] > .86) * smooth(.0, .5, fbm(u, v, 9, 185, 3))
    h = body * (.013 + rng.uniform(-.003, .003, n)[own] + fbm(u, v, 16, 189, 4) * .0026 - broken * .006) + (1 - body) * fbm(u, v, 40, 193, 2) * .001
    return h, dict(piece=rng.random(n)[own], hue=rng.random(n)[own] ** 3, grain=smooth(.1, .9, fbm(u, v, 22, 197, 3)), dark=0 * u, gap=(1 - body) * .75,
                   age=smooth(.15, .8, fbm(u, v, 4, 199, 4)) * .55, blotch=fbm(u, v, 3, 203, 4) * .5 + .5)


def paint(u, v):
    """The same boards, painted long ago: the paint is chipped at the edges and along the grain."""
    h, m = wood(u, v)
    c = curve(h, 2, .010)
    flake = fbm(u, v, 5, 211, 5, 14) * .8 + smooth(.1, 1, c / np.percentile(c, 98)) * .55 + smooth(.1, 1, m['grain']) * .12
    chip = smooth(.545, .605, flake)
    film = (1 - chip) * (1 - m['gap'])
    return h * .8 + film * .0022, dict(piece=m['piece'] * .5 + .25, grain=m['grain'] * (.25 + .75 * chip), dark=m['dark'] * (.35 + .65 * chip), gap=m['gap'],
                                       age=chip, blotch=fbm(u, v, 3, 215, 4) * .5 + .5)


def roof(u, v):
    """Eight rows of thick hand-made tiles, 25 cm showing. v goes up the slope."""
    rng = np.random.default_rng(8)
    rows, cols = 8, 8
    H = np.zeros_like(u)
    piece, gap, low = np.zeros_like(u), np.ones_like(u), np.zeros_like(u)
    done, tone_b = np.zeros(u.shape, bool), np.zeros_like(u)
    cut = [np.sort((np.arange(cols) + .5 * (r % 2) + rng.uniform(-.13, .13, cols)) / cols) for r in range(rows)]
    drop = rng.uniform(-.016, .016, (rows, cols))
    tone = rng.random((rows, cols))
    lean = rng.uniform(-.05, .05, (rows, cols))
    for up in (1, 0, -1):                                           # the upper row lies on top of the lower one
        r = (np.floor(v * rows).astype(int) + up)
        rr = r % rows
        c = np.stack(cut)[rr]
        k = (u[..., None] >= c).sum(-1) - 1
        kk = k % cols
        left = np.take_along_axis(c, kk[..., None], -1)[..., 0]
        right = np.take_along_axis(c, ((kk + 1) % cols)[..., None], -1)[..., 0]
        x = ((u - left) % 1) * 2
        w = ((right - left) % 1) * 2
        s = np.minimum(x, w - x) + perlin(u, v, 30, 30, 31) * .003
        y = (v - r / rows) * 2 - drop[rr, kk] - lean[rr, kk] * (x - w / 2) + perlin(u, v, 26, 26, 32) * .007 - smooth(.45, .8, perlin(u, v, 13, 13, 37)) * .022   # knocked-off corners
        y = y - np.clip(.055 - s, 0, 1) ** 2 * 9                     # rounded lower corners
        inside = (y > 0) & (s > .003) & ~done
        rim = np.minimum(smooth(0, .016, y), smooth(.003, .017, s))
        h = .046 - .030 * np.clip(y / .27, 0, 1.3) + (rim - 1) * .012 + (x / w - .5) ** 2 * -.012
        H = np.where(inside, h, H)
        piece = np.where(inside, tone[rr, kk], piece)
        tone_b = np.where(inside, (tone[rr, kk] * 7.3 % 1) ** 2.5, tone_b)
        gap = np.where(inside, 1 - rim, gap)
        low = np.where(inside, smooth(.10, .0, y), low)
        done |= inside
    H = np.where(done, H, .002)
    H += fbm(u, v, 12, 331, 5) * .0042
    lichen = smooth(.12, .7, fbm(u, v, 5, 341, 5)) * (.35 + .65 * gap)
    pits = smooth(.66, .95, perlin(u, v, 48, 48, 35)) * .6
    return H - pits * .002, dict(piece=piece, hue=np.clip(tone_b, 0, 1), age=lichen * .75, grain=np.clip(pits + smooth(.05, .9, -fbm(u, v, 9, 351, 4)) * .55, 0, 1), dark=1.0 * ~done, gap=gap * .6, low=low,
                                 blotch=perlin(u, v, 6, 6, 36) * .5 + .5)


def metal(u, v):
    """Hammered sheets (1 m tile, two plates high) with a lapped seam and rivets. Dirt and corrosion start in the hollows."""
    p = relaxed(150, 3, 6)
    own, e, dx, dy = cells(u + perlin(u, v, 8, 8, 41) * .01, v + perlin(u, v, 8, 8, 42) * .01, p)
    r2 = dx * dx + dy * dy
    dent = np.clip(r2 / .0022, 0, 1.6)
    h = dent * .0022 + perlin(u, v, 4, 4, 43) * .002
    t = (v * 2) % 1
    seam = smooth(.0, .016, t) * smooth(.17, .15, t)
    h = h * (1 - seam * .8) + seam * .009
    x = (u * 8) % 1 - .5
    d = np.hypot(x / 8, (t - .085) / 2)
    riv = np.sqrt(np.clip(1 - (d / .0165) ** 2, 0, 1))
    h += riv * .012
    ring = smooth(.028, .017, d) * (riv <= 0)
    line = smooth(.03, .0, t) * (t < .5) + smooth(.030, .0, np.abs(t - .175))
    return h, dict(piece=.5 + .25 * perlin(u, v, 3, 3, 45) + .10 * (np.random.default_rng(2).random(150)[own] - .5), grain=np.clip(1 - dent, 0, 1) * .5,
                   dark=np.clip(line * .7 + ring * .8, 0, 1), gap=0 * u, age=smooth(.22, .60, fbm(u, v, 4, 401, 5) + line * .35 + ring * .5), blotch=fbm(u, v, 5, 411, 4) * .5 + .5)


def iron(u, v):
    """Forged iron, rusting: scale comes off in flakes."""
    f = fbm(u, v, 4, 421, 5)
    rust = smooth(-.02, .42, f)
    h = fbm(u, v, 7, 431, 4) * .003 + rust * (.0012 + fbm(u, v, 38, 441, 3) * .0022)
    return h, dict(piece=fbm(u, v, 3, 451, 3) * .4 + .5, hue=smooth(.2, .7, f), grain=smooth(.2, .9, fbm(u, v, 30, 461, 2)), dark=0 * u, gap=0 * u,
                   age=rust, blotch=fbm(u, v, 9, 471, 3) * .5 + .5)


def plaster(u, v):
    """Hand-trowelled lime plaster: broad strokes, hairline cracks, rain stains, a few patches where the top coat fell off."""
    w = perlin(u, v, 4, 4, 51) * .04
    trowel = perlin(u + w, v - w, 5, 9, 52) * .6 + perlin(u - w, v + w, 12, 20, 53) * .4
    f = fbm(u, v, 3, 541, 5)
    flake = smooth(.60, .625, f)
    line = np.abs(fbm(u, v, 3, 551, 4))
    crack = smooth(.016, .003, line) * smooth(.05, .4, perlin(u, v, 3, 3, 561)) * (1 - flake)
    h = trowel * .006 + fbm(u, v, 14, 571, 4) * .0022 - flake * (.009 + fbm(u, v, 30, 581, 2) * .002) - crack * .004
    return h, dict(piece=trowel * .4 + .5, grain=np.clip(smooth(.0, .9, -trowel) * .5, 0, 1), dark=crack * .55, gap=0 * u, age=flake,
                   blotch=fbm(u, v, 3, 591, 4, 2) * .5 + .5)


def straw(u, v):
    """Loose straw, combed along u: four layers of round stalks, each cut to its own length, lying over each other."""
    top = np.full_like(u, -1.0); piece = np.zeros_like(u); edge = np.zeros_like(u)
    for i, n in enumerate((30, 26, 34, 28)):
        rng = np.random.default_rng(400 + i)
        w = v * n + perlin(u, v, 2, 5, 410 + i) * 1.3 + perlin(u, v, 4, 9, 420 + i) * .35                    # the stalks wander, and cross the other layers
        row = np.floor(w).astype(int) % n; t = w % 1
        along = u * 2 + rng.random(n)[row]; cut = np.floor(along).astype(int) % 2; end = np.minimum(along % 1, 1 - along % 1) / 2
        round_ = np.sqrt(np.maximum(0, 1 - (2 * t - 1) ** 2)) * smooth(0, .010, end)
        h = rng.random((n, 2))[row, cut] * .016 + round_ * .009 - (round_ < .05) * .02
        on = h > top
        top = np.where(on, h, top); piece = np.where(on, rng.random((n, 2))[row, cut], piece); edge = np.where(on, round_, edge)
    top = np.maximum(top, 0)
    fibre = np.clip(perlin(u, v, 6, 200, 431) * 1.4, 0, 1)
    return top, dict(piece=piece, grain=np.clip(fibre * .5 + smooth(.45, .1, edge) * .5, 0, 1), dark=smooth(.007, .001, top) * .8, gap=smooth(.006, .0, top), blotch=perlin(u, v, 3, 4, 432) * .5 + .5)


def cloth(u, v):
    """Thick woven cloth, over and under, with a few fat threads. Nearly white, so it takes any dye (tools/tailor.py)."""
    n = 40; x, y = u + perlin(u, v, 4, 4, 501) * .003, v + perlin(u, v, 4, 4, 502) * .003
    i, j = np.floor(x * n).astype(int), np.floor(y * n).astype(int); a, b = x * n % 1, y * n % 1
    over = (i + j) % 2 == 0                                         # which thread lies on top here
    rng = np.random.default_rng(503); warp, weft = rng.random(n), rng.random(n)
    along, across = np.where(over, a, b), np.where(over, b, a); fat = np.where(over, weft[j % n], warp[i % n])
    bump = np.sqrt(np.maximum(0, 1 - (2 * across - 1) ** 2)) * (.45 + .55 * np.sin(np.pi * along))
    h = bump * (.0045 + .0020 * fat) + perlin(u, v, 3, 3, 504) * .004
    fibre = np.clip(np.where(over, perlin(u, v, 60, 200, 505), perlin(u, v, 200, 60, 506)), 0, 1)
    return h, dict(piece=fat, grain=fibre * .7, dark=0 * u, gap=smooth(.30, .05, bump) * .6, blotch=perlin(u, v, 3, 3, 507) * .5 + .5)


def bark(u, v):
    """Old tree bark: long corky ridges that split and join again, moss in the deep cracks. v runs up the trunk."""
    rng = np.random.default_rng(601)
    cols, rows = 9, 4
    p = np.array([((i + .5 * (j % 2) + rng.uniform(-.28, .28)) / cols, (j + rng.uniform(-.38, .38) + .37 * (i % 3)) / rows) for j in range(rows) for i in range(cols)]) % 1
    uu, vv = u + fbm(u, v, 5, 611, 4) * .022, v + fbm(u, v, 4, 621, 3) * .03
    squash = 2.9                                                    # cells much longer than wide: ridges
    ring = np.array([(i, j) for j in (-1, 0, 1) for i in (-1, 0, 1)])
    allp = (p[None] + ring[:, None]).reshape(-1, 2) * [1, 1 / squash]
    q = np.stack([uu.ravel() % 1, (vv.ravel() % 1) / squash], 1)
    near = cKDTree(allp).query(q, k=9, workers=-1)[1]
    b = allp[near[:, 1:]] - allp[near[:, :1]]
    length = np.linalg.norm(b, axis=2)
    d = (length / 2 - ((q[:, None] - allp[near[:, :1]]) * b).sum(2) / length).min(1).reshape(u.shape)
    own = (near[:, 0] % len(p)).reshape(u.shape)
    d = d + fbm(u, v, 14, 631, 3, 6) * .006
    body = smooth(.002, .034, d)
    step = smooth(.05, .3, fbm(u, v, 7, 641, 3, 14))                 # cork breaks off in short flakes across the ridge
    fine = fbm(u, v, 34, 651, 3, 7)
    h = body * (.034 + rng.uniform(-.006, .008, len(p))[own] - step * .007) + fine * .0030
    moss = smooth(.15, .7, fbm(u, v, 3, 661, 4)) * smooth(1.0, .3, body)
    return h, dict(piece=rng.random(len(p))[own], hue=rng.random(len(p))[own] ** 2, grain=np.clip(smooth(.05, .9, -fine) * .8 + step * .3, 0, 1), dark=0 * u,
                   gap=(1 - body) * .9, age=moss * .6, blotch=fbm(u, v, 3, 671, 4) * .5 + .5)


def birch(u, v):
    """White birch bark: smooth paper skin, short dark dashes across, a few black scars, edges that peel."""
    rng = np.random.default_rng(701)
    paper = fbm(u, v, 3, 711, 4, 9) * .0020
    dash = smooth(.40, .62, perlin(u, v, 5, 42, 721)) * smooth(-.1, .3, perlin(u, v, 3, 8, 731))
    scar = np.zeros_like(u)
    for _ in range(5):
        x, y = (u - rng.random() + .5) % 1 - .5, (v - rng.random() + .5) % 1 - .5
        x, y = x + fbm(u, v, 9, 741, 2) * .012, y + abs(x) * .35 + fbm(u, v, 9, 751, 2) * .010          # a drooping eyebrow
        scar = np.maximum(scar, smooth(1.0, .7, np.sqrt((x / rng.uniform(.10, .17)) ** 2 + (y / rng.uniform(.022, .036)) ** 2)))
    peel = smooth(.30, .36, fbm(u, v, 3, 761, 4, 7))
    h = paper + peel * .0035 - dash * .003 - scar * .006 + scar * fbm(u, v, 26, 771, 2) * .003
    return h, dict(piece=fbm(u, v, 3, 781, 3) * .4 + .5, hue=peel * .7, grain=0 * u, dark=np.clip(dash * .8 + scar, 0, 1), gap=0 * u, blotch=fbm(u, v, 3, 791, 4) * .5 + .5)


# colours are sRGB hex. low/high: the per-piece range. gap: deepest colour. edge: worn edge. dirt: soft stain
# alt: a second hue some pieces lean to. age: what time adds (moss, soot, bare wood, rust, verdigris), with its own roughness
LOOK = {
    'wood': dict(f=wood, size=2, low='8a5432', high='b87a48', gap='3a2216', grain='6a3c24', edge='dfa870', dirt='7d5a44',
                 rough=(.66, .88), up=0.0),
    'stone': dict(f=stone, size=2, low='77706a', high='b3aa9b', alt='a98d6c', gap='4d4238', grain='6a625a', edge='d9d0bd', dirt='7c7561',
                  age='6b7046', rough=(.80, .96), up=.16),
    'block': dict(f=block, size=1, low='948b80', high='b8ad9c', alt='b09a7c', gap='5a4f45', grain='7a7067', edge='d6ccb8', dirt='857b69',
                  age='767a58', rough=(.80, .96), up=.06, px=512, wear=.45),
    'brick': dict(f=brick, size=1, low='8a4632', high='b0654a', alt='6d4a44', gap='4b4038', grain='74382a', edge='d29678', dirt='6e4a3e',
                  age='4a3c37', rough=(.80, .95), up=.10, px=512, wear=.4),
    'roof': dict(f=roof, size=2, low='9c4530', high='cc6c46', alt='8a5648', gap='3d1c18', grain='7c3527', edge='eaa27a', dirt='7a4c3e',
                 age='8b8558', rough=(.66, .92), up=.10),
    'paint': dict(f=paint, size=2, low='3f6f72', high='558a88', gap='2a2a26', grain='355c60', edge='86b0a8', dirt='4b655f',
                  age='8f623f', rough=(.50, .78), up=0.0, px=512),
    'metal': dict(f=metal, size=1, low='cfc7bd', high='efe8df', gap='5a4a42', grain='b5aba0', edge='ffffff', dirt='a89c90',
                  age='ad8058', age_rough=.8, rough=(.30, .55), up=0.0, metallic=.9, px=512),
    'copper': dict(f=metal, size=1, low='8f4a2c', high='bd6d42', gap='38211a', grain='7c4028', edge='f2b083', dirt='6d4030',
                   age='5f9484', age_rough=.85, rough=(.30, .55), up=0.0, metallic=.9, px=512),
    'softcopper': dict(f=metal, size=1, low='a8603a', high='c67e50', gap='5a3424', grain='98563a', edge='f2b98e', dirt='96583a',
                       age='8d9a80', aged=.28, age_rough=.7, rough=(.32, .52), up=0.0, metallic=.9, px=512),        # homes: looked after, a hint of green
    'iron': dict(f=iron, size=1, low='3d3e42', high='56575b', alt='9a5228', alt_on='age', gap='241d1a', grain='33312f', edge='8d8a86', dirt='4a403a',
                 age='7a4427', age_rough=.95, rough=(.45, .65), up=0.0, metallic=.8, px=512),
    'straw': dict(f=straw, size=1, low='c89a45', high='ecca7c', gap='6b4720', grain='b08238', edge='fbe7ae', dirt='b58f4c', rough=(.78, .94), up=0.0, px=512, wear=.5),      # the farm, tools/farm.py
    'cloth': dict(f=cloth, size=1, low='d9d2c6', high='f1ece2', gap='8f8478', grain='c4bcae', edge='ffffff', dirt='cfc4b2', rough=(.86, .97), up=0.0, px=512, wear=.4),      # the tailor, tools/tailor.py
    'bark': dict(f=bark, size=1, low='7d573d', high='a47a55', alt='8a7360', gap='38241b', grain='654632', edge='d6a878', dirt='6d5844',
                 age='6c7a3a', rough=(.80, .96), up=0.0, px=512, wear=.8),                                         # trees, tools/trees.py
    'birch': dict(f=birch, size=1, low='d8cfbf', high='efe8da', alt='e0bd97', gap='3b322d', grain='b9ad9c', edge='fbf5e8', dirt='b3a892', rough=(.70, .90), up=0.0, px=512, wear=.3),
    'plaster': dict(f=plaster, size=2, low='ddd0b6', high='efe5d0', gap='bfa988', grain='cdbd9e', edge='f9f2e3', dirt='c4ad88',
                    age='b4977a', rough=(.86, .96), up=.04, wear=.35, px=512),
}


def lin(hexa):
    c = np.array([int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return tuple(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)) + (1.0,)


# ------------------------------------------------------------------ Blender: sculpt mesh, layered material, bake
def sculpt(name, spec, n):
    g = (np.arange(n) + .5) / n
    u, v = np.meshgrid(g, g)
    h, masks = spec['f'](u, v)
    for k in ('low', 'age', 'hue'): masks.setdefault(k, 0 * u)
    pad, size = n // 12, spec['size']                               # neighbours, so the bake repeats without a seam
    idx = np.arange(-pad, n + pad)
    wrap = lambda a: a[np.ix_(idx % n, idx % n)].ravel().astype(np.float32)
    m = len(idx)
    c = ((idx + .5) / n).astype(np.float32) * size
    X, Y = np.meshgrid(c, c)
    co = np.stack([X.ravel(), Y.ravel(), wrap(h)], 1)
    q = (np.arange(m - 1)[:, None] * m + np.arange(m - 1)[None]).ravel()
    faces = np.stack([q, q + 1, q + m + 1, q + m], 1).astype(np.int32)
    me = bpy.data.meshes.new(name + '_sculpt')
    me.vertices.add(m * m); me.vertices.foreach_set('co', co.ravel())
    me.loops.add(faces.size); me.loops.foreach_set('vertex_index', faces.ravel())
    me.polygons.add(len(faces)); me.polygons.foreach_set('loop_start', np.arange(len(faces), dtype=np.int32) * 4)
    me.polygons.foreach_set('use_smooth', np.ones(len(faces), bool))
    c = curve(h, spec['size'], .010) + curve(h, spec['size'], .004)
    wear = spec.get('wear', 1)
    masks['worn'] = wear * smooth(.25, 1.0, c / np.percentile(c, 99)) * smooth(-.5, .35, perlin(u, v, 11, 11, 71))
    masks['hollow'] = wear * smooth(.2, 1.0, c / np.percentile(c, 2))
    for k, a in masks.items():
        me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', wrap(a))
    me.update(); me.validate()
    o = bpy.data.objects.new(name + '_sculpt', me)
    bpy.context.collection.objects.link(o)
    return o


class Nodes:
    def __init__(self, mat):
        self.t = mat.node_tree
        self.t.nodes.clear()
        self.L = self.t.links

    def add(self, kind, **kw):
        n = self.t.nodes.new(kind)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def put(self, sock, v):
        if hasattr(v, 'is_output'):
            self.L.new(v, sock)
        else:
            sock.default_value = v

    def attr(self, name):
        return self.add('ShaderNodeAttribute', attribute_name=name).outputs['Fac']

    def math(self, op, a, b=0.0, clamp=False):
        n = self.add('ShaderNodeMath', operation=op, use_clamp=clamp)
        self.put(n.inputs[0], a); self.put(n.inputs[1], b)
        return n.outputs[0]

    def span(self, v, a, b, c=0.0, d=1.0):
        n = self.add('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP')
        for i, x in enumerate((v, a, b, c, d)):
            self.put(n.inputs[i], x)
        return n.outputs[0]

    def mix(self, fac, a, b, blend='MIX'):
        n = self.add('ShaderNodeMix', data_type='RGBA', blend_type=blend)
        self.put(n.inputs['Factor'], fac)
        ins = [s for s in n.inputs if s.type == 'RGBA']
        self.put(ins[0], a); self.put(ins[1], b)
        return [s for s in n.outputs if s.type == 'RGBA'][0]


def painted(name, spec):
    """Colour in layers, each layer masked by the sculpt itself."""
    mat = bpy.data.materials.new(name + '_paint'); mat.use_nodes = True
    n = Nodes(mat)
    ao = n.add('ShaderNodeAmbientOcclusion', samples=12)
    ao.inputs['Distance'].default_value = .09 * spec['size'] / 2
    ao = ao.outputs['AO']
    geo = n.add('ShaderNodeNewGeometry')
    worn, hollow = n.attr('worn'), n.attr('hollow')
    col = n.mix(n.attr('piece'), lin(spec['low']), lin(spec['high']))                       # 1 base, one tone per piece
    age, blot = n.math('MULTIPLY', n.attr('age'), spec.get('aged', 1.0)), n.attr('blotch')
    if 'alt' in spec and 'alt_on' not in spec: col = n.mix(n.math('MULTIPLY', n.attr('hue'), .8), col, lin(spec['alt']))
    col = n.mix(n.math('MULTIPLY', n.span(blot, .5, .95), .45), col, lin(spec['dirt']))     # 2 soft stains
    col = n.mix(n.math('MULTIPLY', n.attr('grain'), .62), col, lin(spec['grain']))          # 3 grain, pits, dents
    col = n.mix(n.math('MULTIPLY', n.attr('low'), .30), col, lin(spec['edge']))             # 4 light on the lower tile lip
    if 'age' in spec:
        old = n.mix(n.attr('hue'), lin(spec['age']), lin(spec['alt'])) if 'alt_on' in spec else n.mix(n.math('MULTIPLY', n.attr('grain'), .5), lin(spec['age']), lin(spec['gap']))
        col = n.mix(n.math('MULTIPLY', age, .92), col, old)
    if spec['up']:                                                                         # 5 painted light from above
        s = n.add('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], geo.outputs['Normal'])
        k = n.span(s.outputs['Y'], -.7, .7, 1 - spec['up'], 1 + spec['up'])
        c = n.add('ShaderNodeCombineColor')
        for i in range(3): n.put(c.inputs[i], k)
        col = n.mix(1.0, col, c.outputs[0], 'MULTIPLY')
    deep = n.math('MAXIMUM', n.span(ao, .99, .38), n.math('MAXIMUM', n.math('MULTIPLY', hollow, .55), n.attr('dark')), True)
    col = n.mix(n.math('MULTIPLY', n.math('MAXIMUM', deep, n.math('MULTIPLY', n.attr('gap'), .75)), .88), col, lin(spec['gap']))
    col = n.mix(n.math('MULTIPLY', worn, .62), col, lin(spec['edge']))                      # 6 worn edges last
    lo, hi = spec['rough']
    r = n.math('ADD', n.span(n.math('ADD', blot, n.math('MULTIPLY', deep, .8)), .2, 1.2, lo, hi), n.math('MULTIPLY', worn, -.12), True)
    met = n.math('MULTIPLY', spec.get('metallic', 0.0), n.math('SUBTRACT', 1.0, n.math('MULTIPLY', deep, .7)), True)
    if 'age_rough' in spec:                                                                # corroded metal is dull
        r = n.math('ADD', n.math('MULTIPLY', r, n.math('SUBTRACT', 1.0, age)), n.math('MULTIPLY', age, spec['age_rough']), True)
        met = n.math('MULTIPLY', met, n.math('SUBTRACT', 1.0, n.math('MULTIPLY', age, .9)), True)
    orm = n.add('ShaderNodeCombineColor')
    n.put(orm.inputs[0], n.math('POWER', ao, 1.3)); n.put(orm.inputs[1], r); n.put(orm.inputs[2], met)
    em = n.add('ShaderNodeEmission'); out = n.add('ShaderNodeOutputMaterial')
    n.L.new(em.outputs[0], out.inputs[0])
    return mat, {'color': col, 'orm': orm.outputs[0]}, em, n


def bake(name, size=1024, grid=1100):
    spec = LOOK[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.view_settings.view_transform = 'Standard'
    hi = sculpt(name, spec, grid)
    mat, outs, em, n = painted(name, spec)
    hi.data.materials.append(mat)
    s = spec['size']
    bpy.ops.mesh.primitive_plane_add(size=s, location=(s / 2, s / 2, 0))
    low = bpy.context.object
    lm = bpy.data.materials.new('bake'); lm.use_nodes = True; low.data.materials.append(lm)
    tex = lm.node_tree.nodes.new('ShaderNodeTexImage'); lm.node_tree.nodes.active = tex
    bpy.ops.object.select_all(action='DESELECT')
    hi.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active = low
    os.makedirs(OUT, exist_ok=True)
    for kind in ('color', 'orm', 'normal'):
        img = bpy.data.images.new(kind, size, size); img.colorspace_settings.name = 'sRGB' if kind == 'color' else 'Non-Color'
        tex.image = img
        if kind != 'normal':
            for l in list(em.inputs[0].links): n.L.remove(l)
            n.L.new(outs[kind], em.inputs[0])
        sc.cycles.samples = 4 if kind == 'normal' else 8
        bpy.ops.object.bake(type='NORMAL' if kind == 'normal' else 'EMIT', use_selected_to_active=True,
                            cage_extrusion=.2, max_ray_distance=.5, margin=0)
        img.filepath_raw = os.path.join(OUT, f'{name}_{kind}.png'); img.file_format = 'PNG'; img.save()
        print('baked', name, kind, flush=True)


def for_game(name):
    from PIL import Image
    to = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(OUT))), 'site', 'assets', 'shops')
    os.makedirs(to, exist_ok=True)
    for kind in ('color', 'normal', 'orm'):
        im = Image.open(os.path.join(OUT, f'{name}_{kind}.png')).convert('RGB')
        if kind == 'orm' or LOOK[name].get('px') == 512: im = im.resize((512, 512), Image.LANCZOS)
        im.save(os.path.join(to, f'{name}_{kind}.webp'), quality=90 if kind == 'normal' else 86, method=6)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--size', type=int, default=1024)
    ap.add_argument('--grid', type=int, default=1100)
    ap.add_argument('--only', default=','.join(LOOK))
    a = ap.parse_args(sys.argv[1:])
    for name in a.only.split(','):
        bake(name, a.size, a.grid)
        for_game(name)
