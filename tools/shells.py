"""Sea shells for the beach: seventeen shapes. Names, collections and colours: site/shells.json (one shape can wear several colours).

Run: python3 tools/shells.py                           triangles
     python3 tools/shells.py --export                  writes site/assets/shells/<shape>.glb (fine) and far.glb (all shapes, light)
     python3 tools/shells.py --sheet /tmp/shells.png   the whole collection on sand (--only clam,star or --of deepblue; --side: from the other side)
     python3 tools/shells.py --icons                   pictures for the lists: site/assets/shells/<kind>.webp

A shell is a curved skin with a thickness, worked out from a formula. Its points don't hold a colour but how much of each of five colours they
wear (main, warm, stripe, groove, pearl; the first is what is left over), so the game paints every kind from site/shells.json and no kind needs a model of its own.
Front is -y, they lie on height 0. Sizes are for being seen: 25 to 55 cm. A new shape is a function that returns a list of (points, faces, colours).
"""
import json
import os
import sys
from math import cos, exp, pi, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import shops as S
from shops import T

CREAM, PEACH, ROSE, DEEP, PEARL = np.eye(5)                               # shares of the five colours, not colours
SAND = (.60, .43, .25)
FINE = True                                                              # True: the shell seen close up. False: the light one the game draws from far away (<name>_far)
n_ = lambda fine, far: fine if FINE else far
ridge = lambda v, n, h: h * abs(sin(pi * n * v)) ** .7 * min(1, v * 5) if FINE else 0      # thin rings of growth you can see from close by
mix = lambda a, b, t: a + (b - a) * min(1, max(0, t))
bump = lambda x, at, w: exp(-((x - at) / w) ** 2)


def skin(place, paint, nu, nv, thick, lining, up=1, inner=None):
    """A curved plate: place(u, v) for u, v from 0 to 1, closed with an inner side `thick` below it (up=-1: on the other side; inner: a smoother shape for that side). paint(u, v), lining(u, v): colours."""
    P = np.array([[place(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)], float)
    base = np.array([[inner(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)], float) if inner else P
    n = np.cross(np.gradient(base, axis=0), np.gradient(base, axis=1)); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    Q = base - n * thick * up
    at = lambda i, j, side: side * (nu + 1) * (nv + 1) + i * (nv + 1) + j
    F = []
    for i in range(nu):
        for j in range(nv):
            F += [(at(i, j, 0), at(i + 1, j, 0), at(i + 1, j + 1, 0), at(i, j + 1, 0)), (at(i, j + 1, 1), at(i + 1, j + 1, 1), at(i + 1, j, 1), at(i, j, 1))]
    for j in range(nv): F += [(at(0, j, 1), at(0, j, 0), at(0, j + 1, 0), at(0, j + 1, 1)), (at(nu, j, 0), at(nu, j, 1), at(nu, j + 1, 1), at(nu, j + 1, 0))]
    for i in range(nu): F += [(at(i, 0, 0), at(i, 0, 1), at(i + 1, 0, 1), at(i + 1, 0, 0)), (at(i, nv, 1), at(i, nv, 0), at(i + 1, nv, 0), at(i + 1, nv, 1))]
    C = [f(i / nu, j / nv) for f in (paint, lining) for i in range(nu + 1) for j in range(nv + 1)]
    return np.concatenate([P.reshape(-1, 3), Q.reshape(-1, 3)]), F, C


def ball(r, at, colour, n=14, m=9):
    V = [(r * sin(pi * j / m) * cos(2 * pi * i / n) + at[0], r * sin(pi * j / m) * sin(2 * pi * i / n) + at[1], -r * cos(pi * j / m) + at[2]) for i in range(n) for j in range(m + 1)]
    F = [(i * (m + 1) + j, (i + 1) % n * (m + 1) + j, (i + 1) % n * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)]
    return np.array(V), F, [colour((v[2] - at[2]) / r) for v in V]


def moved(part, M):
    V, F, C = part
    return np.array([tuple(M @ S.Vector(v)) for v in V]), F, C


def fan(ribs=9, spread=2.55, high=.135, ears=True, rings=(3 / 7, 5 / 7)):
    """Common: a scallop with fat ribs, domed side up, two little ears at the hinge."""
    def rib(u): return .5 + .5 * cos(2 * pi * ribs * u - pi)             # 0 in a groove, 1 on a rib
    def place(u, v):
        a = (u - .5) * spread; r = (.004 + .366 * v) * (1 - .10 * abs(2 * u - 1) ** 3) * (1 + .055 * v * (rib(u) - .4))
        dome = high * sin(pi * min(1, .10 + .90 * v)) ** .75 * (1 - .55 * abs(2 * u - 1) ** 2.4)
        return r * sin(a), .17 - r * cos(a), .012 + dome + .024 * v ** .6 * (rib(u) - .3) * (1 - .35 * v) + ridge(v, 14, .0040) + (.0022 * cos(2 * pi * ribs * 3 * u) * v if FINE else 0)
    def paint(u, v):
        c = mix(mix(ROSE, PEACH, v * 4), CREAM, (v - .22) * 3)
        for at in rings: c = mix(c, ROSE, .85 * bump(v, at, .07))
        return mix(c, DEEP, .38 * (1 - rib(u)) ** 2)
    ear = lambda s: moved(skin(lambda u, v: (s * (-.004 + .114 * (u if s > 0 else 1 - u)), .118 + .075 * v - .018 * u * s, .020 + .024 * (1 - v)), lambda u, v: mix(PEACH, ROSE, v), n_(8, 3), n_(5, 2), .020, lambda u, v: ROSE), T())
    return [skin(place, paint, ribs * n_(12 if ribs < 12 else 8, 4 if ribs < 12 else 3), n_(46 if ribs < 12 else 40, 7), .016, lambda u, v: CREAM, -1), *([ear(-1), ear(1)] if ears else [])]


def whelk(turns=4.3):
    """Special: a twisted shell with knobs on its shoulder, lying on its side with the pink mouth to you."""
    grow = 1.92                                                          # how much bigger every turn is
    size = lambda t: grow ** (t - turns)
    def place(u, v):
        t = turns * u; s = size(t); a = 2 * pi * t; w = 2 * pi * v
        lip = max(0, (u - .955) / .045)                                  # the mouth opens like a trumpet
        knob = .050 * s * max(0, cos(2 * pi * 7 * t)) ** 2 * bump(((v - .16 + .5) % 1) - .5, 0, .11) * (1 - lip)
        r = (.082 + .030 * lip) * s + knob + (.0035 * s * cos(2 * pi * 9 * v) + .0030 * s * cos(2 * pi * 14 * t)) * (1 - lip) * n_(1, 0)
        out = .088 * s + r * cos(w); up = -.36 * s + r * (1.42 + .55 * max(0, -sin(w)) * (u ** 6)) * sin(w)
        return max(.0005, out) * cos(a), max(.0005, out) * sin(a), up
    def paint(u, v):
        t = turns * u; c = mix(CREAM, PEACH, .12 + .4 * sin(2 * pi * v + .6)); c = mix(c, ROSE, .75 * bump(((v - .16 + .5) % 1) - .5, 0, .07))
        c = mix(c, ROSE, .60 * max(0, cos(2 * pi * 7 * t)) ** 3)          # a stripe on every knob
        c = mix(c, DEEP, .55 * bump(((v - .42 + .5) % 1) - .5, 0, .07))    # the seam between two turns
        return mix(mix(ROSE, c, u * 3.2), CREAM, (u - .965) * 28)
    body = skin(place, paint, int(turns * n_(49, 14)), n_(36, 10), .010, lambda u, v: mix(DEEP, ROSE, (u - .80) * 6))
    return [body]


def clam(waves=5):
    """Rare: a wavy clam that stands open, with a pearl on its rose lining."""
    wave = lambda u: cos(2 * pi * waves * u - pi)
    def half(up):
        def place(u, v, rough=1):
            a = (u - .5) * 3.2; r = (.004 + .311 * v) * (1 - .06 * abs(2 * u - 1) ** 3) * (1 + .05 * v * wave(u))
            z = .110 * sin(pi * min(1, .90 * v ** .62)) ** .8 * (1 - .5 * abs(2 * u - 1) ** 3) + .026 * v ** 1.6 * wave(u) * up + ridge(v, 13, .0050) * rough
            return r * sin(a) * 1.18, -r * cos(a), z
        def paint(u, v):
            c = mix(PEACH, CREAM, v * 1.2)
            for at in (.34, .58, .80): c = mix(c, PEACH, .75 * bump(v, at, .05))
            return mix(c, ROSE, .5 * bump(v, 1, .07) + .22 * max(0, -wave(u) * up) * v)
        return skin(place, paint, waves * n_(14, 6), n_(42, 7), .018, lambda u, v: mix(mix(ROSE, PEACH, v * .55), PEARL, (v - .60) * 2.4), -1, lambda u, v: place(u, v, 0))
    low = moved(half(-1), T(0, .15, .122) @ S.Matrix.Diagonal((1, 1, -1, 1)))
    low = low[0], [f[::-1] for f in low[1]], low[2]
    top = moved(half(1), T(0, .15, .126, rx=-1.2))
    hinge = moved(ball(.040, (0, 0, 0), lambda z: ROSE, n_(20, 10), n_(12, 6)), T(0, .166, .126) @ S.Matrix.Diagonal((4.0, .7, 1.0, 1)))
    return [low, top, hinge, ball(.068, (0, -.02, .088), lambda z: mix(mix(PEARL, ROSE, .25), PEARL, .55 + .6 * z), n_(32, 14), n_(20, 9))]


def cockle():
    """Common: a plump heart of a shell with many fine ribs."""
    return fan(15, 2.95, .215, False, (.40, .62, .82))


def limpet(ribs=8):
    """Common: a little hat with a wavy brim and a band."""
    def place(u, v):
        a = 2 * pi * u; r = .235 * (v * .94 + .06 * v ** 6) * (1 + .075 * v ** 2 * cos(ribs * a)) + .0005
        z = .190 * (1 - v ** 1.35) * (1 + .03 * cos(ribs * a) * v) + (.0035 * cos(3 * ribs * a) * v if FINE else 0) + ridge(v, 16, .0036)
        return r * cos(a) * 1.10, r * sin(a) + .030 * (1 - v), z + .012
    def paint(u, v):
        c = mix(CREAM, PEACH, .75 * max(0, cos(ribs * 2 * pi * u)) ** 2 * (1 - .5 * v)); c = mix(c, ROSE, bump(v, .66, .085)); c = mix(c, ROSE, 1 - v * 9)
        return mix(c, DEEP, .30 * max(0, -cos(ribs * 2 * pi * u)) ** 2 * v)
    return [skin(place, paint, ribs * n_(16, 4), n_(44, 7), .014, lambda u, v: PEARL, -1)]


def coil(turns, grow, tube, out, down, paint, knob=lambda t, v: 0, tall=1.0, flare=.0, fine=(44, 34), far=(12, 9), lining=None, rough=1.0):
    """A shell that winds round its axis z, growing by `grow` with every turn: tube, its distance from the axis and how far it climbs, all for the last turn."""
    def place(u, v):
        t = turns * u; s = grow ** (t - turns); a = 2 * pi * t; w = 2 * pi * v; lip = max(0, (u - .955) / .045)
        r = (tube + flare * lip) * s * (1 + knob(t, v) * (1 - lip)) + rough * (.0030 * s * cos(2 * pi * 12 * t) + .0025 * s * cos(2 * pi * 8 * v)) * (1 - lip) * n_(1, 0)
        d = max(.0005, out * s + r * cos(w))
        return d * cos(a), d * sin(a), down * s + r * tall * sin(w)
    return [skin(place, lambda u, v: paint(turns * u, v, u), int(turns * n_(fine[0], far[0])), n_(fine[1], far[1]), .009, lining or (lambda u, v: mix(DEEP, ROSE, (u - .80) * 6)))]


round_ = lambda v, at: ((v - at + .5) % 1) - .5                             # how far round the tube, -.5 to .5


def auger():
    """Special: a long twisted candle."""
    def paint(t, v, u):
        c = mix(CREAM, PEACH, .30 + .30 * sin(2 * pi * v)); c = mix(c, ROSE, .9 * bump(round_(v, .06), 0, .075))
        c = mix(c, DEEP, .6 * bump(round_(v, .36), 0, .07)); return mix(mix(ROSE, c, u * 5), PEARL, (u - .97) * 30)
    return coil(8.2, 1.34, .072, .062, -.62, paint, lambda t, v: .10 * cos(2 * pi * 9 * t) * bump(round_(v, .05), 0, .13), 1.15, .022, (30, 26), (9, 7))


def snail():
    """Special: a round snail with a sleepy spiral."""
    def paint(t, v, u):
        c = mix(CREAM, PEACH, .35 + .35 * cos(2 * pi * v)); c = mix(c, ROSE, .95 * bump(round_(v, .13), 0, .055)); c = mix(c, PEARL, .8 * bump(round_(v, .02), 0, .035))
        c = mix(c, ROSE, .30 * max(0, cos(2 * pi * 6 * t)) ** 4); return mix(mix(DEEP, c, u * 3.4), PEARL, (u - .965) * 28)
    return coil(3.6, 2.15, .150, .128, -.115, paint, tall=.98, flare=.018, rough=.6)


def cowrie():
    """Special: a glossy speckled egg, tipped over so that its toothed smile shows."""
    rnd = np.random.RandomState(5); dots = [(rnd.uniform(-.8, .8), rnd.uniform(-1.9, 1.9), rnd.uniform(.05, .13)) for _ in range(34)]
    def place(u, v):
        x = -cos(pi * u); w = 2 * pi * v; r = max(0, 1 - abs(x) ** 2.3) ** .5 * (1 + .10 * x)
        slit = bump(round_(v, 0), 0, .040) * min(1, (1 - abs(x)) * 4)
        teeth = .06 * cos(2 * pi * 15 * u) * bump(abs(round_(v, 0)), .060, .035) * min(1, (1 - abs(x)) * 4) if FINE else 0
        k = 1 - .55 * slit + teeth
        return .215 * x, .140 * r * sin(w) * (1 - .15 * slit), -.118 * r * cos(w) * k * (1 if cos(w) < 0 else .82)
    def paint(u, v):
        x = -cos(pi * u); w = 2 * pi * round_(v, .5); c = mix(CREAM, PEACH, .75 * max(0, cos(w)) + .3 * abs(x) ** 4)
        for a, b, size in dots: c = mix(c, ROSE, .95 * min(1, 1.6 * bump(((x - a) ** 2 + ((w - b) * .62) ** 2) ** .5, 0, size)))
        c = mix(c, PEARL, 1.25 * bump(round_(v, 0), 0, .15)); return mix(c, DEEP, .95 * bump(round_(v, 0), 0, .020) * min(1, (1 - abs(x)) * 5))
    return [skin(place, paint, n_(110, 22), n_(60, 16), .004, lambda u, v: DEEP, -1)]


def nautilus(turns=2.7, grow=2.75):
    """Rare: a big flat spiral standing on its edge, with flames on its back like a painted ship."""
    def paint(t, v, u):
        back = max(0, cos(2 * pi * v)); flame = .5 + .5 * cos(2 * pi * (7 * t + .16 * sin(4 * pi * v)))
        c = mix(CREAM, PEACH, .25 * back); c = mix(c, ROSE, 1.5 * max(0, flame - .45) * (.25 + back) * min(1, (1 - u) * 18)); c = mix(c, PEACH, .7 * bump(flame, .45, .10) * (.3 + back) * min(1, (1 - u) * 18))
        c = mix(c, DEEP, .5 * bump(round_(v, .5), 0, .10)); return mix(mix(ROSE, c, u * 2.4), PEARL, (u - .93) * 14)
    def place(u, v):
        t = turns * u; s = grow ** (t - turns); a = 2 * pi * t; w = 2 * pi * v; lip = max(0, (u - .93) / .07)
        r = .158 * s * (1 + .05 * lip) + (.0035 * s * cos(2 * pi * 16 * t) * max(0, cos(w)) * (1 - lip) if FINE else 0)
        d = max(.0005, .150 * s + r * cos(w)); return d * cos(a), d * sin(a), r * .92 * sin(w)
    return [skin(place, lambda u, v: paint(turns * u, v, u), int(turns * n_(60, 16)), n_(40, 11), .009, lambda u, v: mix(mix(DEEP, ROSE, (u - .55) * 3), PEARL, (u - .86) * 8))]


def urchin(rows=10):
    """Common: a round sea urchin without its spines, with rows of little knobs."""
    def knobs(u, v, k): return max(0, cos(2 * pi * rows * u)) ** k * max(0, cos(2 * pi * 9 * v)) ** k * sin(pi * v) ** .5
    def place(u, v):
        a = 2 * pi * u; w = pi * (.03 + .94 * v); r = .205 * (1 + .035 * cos(5 * a) * sin(w) + .075 * knobs(u, v, 2)) + (.0020 * cos(2 * pi * 40 * v) * sin(w) if FINE else 0)
        return r * sin(w) * cos(a), r * sin(w) * sin(a), .150 / .205 * r * cos(w) + .15
    def paint(u, v):
        c = mix(CREAM, PEACH, max(0, cos(5 * 2 * pi * u)) ** 2 * .9); c = mix(c, DEEP, .45 * max(0, -cos(2 * pi * rows * u)) ** 6)
        return mix(mix(c, ROSE, 1.5 * knobs(u, v, 2)), PEARL, bump(v, 0, .07) + .8 * knobs(u, v, 9))
    return [skin(place, paint, rows * n_(11, 4), n_(70, 12), .008, lambda u, v: DEEP, -1)]


def star():
    """Special: a sea star with five fat arms and a row of beads on each."""
    arm = lambda u: abs(cos(2.5 * 2 * pi * u))
    side = lambda u, v: v * .295 * sin((((u * 5 + .5) % 1) - .5) * 2 * pi / 5)          # metres from the middle line of the arm
    def beads(u, v, k): return bump(side(u, v), 0, .013) * max(0, cos(2 * pi * 8 * v)) ** k * min(1, max(0, v - .07) * 12) * min(1, (1 - v) * 9)
    def place(u, v):
        a = 2 * pi * u; r = v * (.112 + .183 * arm(u) ** 1.7) + .0005; flat = min(1, v * 2.2)
        z = .105 * max(0, 1 - v ** 2.2) ** .62 * (1 - flat * (.42 - .42 * arm(u) ** 2)) + .014 * beads(u, v, 1) + (.0022 * cos(2 * pi * 13 * v) * cos(2 * pi * 30 * u) * min(1, (1 - v) * 6) * flat if FINE else 0)
        return r * cos(a + .31), r * sin(a + .31), z + .012
    def paint(u, v):
        c = mix(CREAM, PEACH, arm(u) ** 6 * .8 * min(1, v * 3)); c = mix(c, DEEP, .5 * (1 - arm(u)) ** 3 * v); c = mix(c, ROSE, 1.1 * max(0, v - .72) * 3 * (1 - v ** 9) + bump(v, 0, .06))
        return mix(c, PEARL, 1.4 * beads(u, v, 1))
    return [skin(place, paint, n_(150, 40), n_(52, 11), .012, lambda u, v: PEARL, -1)]


def dollar():
    """Common: a sand dollar, a flat round coin with a flower of five petals."""
    def petal(u, v): return bump(((u * 5 + .5) % 1) - .5, 0, .30 * max(.02, sin(pi * min(1, max(0, (v - .04) / .60)))) ** .8) * (.05 < v < .66)
    line = lambda u, v: 4 * petal(u, v) * (1 - petal(u, v))              # the outline of a petal
    def place(u, v):
        a = 2 * pi * u + pi / 2; r = .232 * v * (1 + .022 * cos(5 * a + pi / 2) * v) + .0005
        z = .062 * max(0, 1 - v ** 3.2) ** .7 + .009 * petal(u, v) - (.006 * line(u, v) * max(0, cos(2 * pi * 14 * v)) if FINE else 0) + ridge(v, 9, .0016)
        return r * cos(a), r * sin(a), z + .014
    def paint(u, v):
        c = mix(CREAM, PEACH, .55 * v ** 3 + .35 * petal(u, v)); c = mix(c, ROSE, .95 * line(u, v) ** 2); c = mix(c, DEEP, .55 * line(u, v) * max(0, cos(2 * pi * 14 * v)))
        return mix(c, PEARL, bump(v, 0, .05) + .5 * bump(v, .93, .05))
    return [skin(place, paint, n_(130, 40), n_(56, 11), .016, lambda u, v: PEARL, -1)]


def wheel(radius, teeth, thick, M, hole=.30):
    """A gear wheel lying flat, for the clockwork shells: teeth, a rim and a raised hub."""
    square = lambda x: min(1, max(-1, 2.6 * cos(x)))
    steps = ((hole, 1), (hole, 1.35), (hole + .20, 1.35), (hole + .22, .55), (.70, .55), (.73, 1), (.97, 1), (1, .90), (1, -.90), (.97, -1), (hole, -1), (hole, 1))
    n = teeth * n_(12, 4); V, F, C = [], [], []
    for i in range(n):
        for k, (d, z) in enumerate(steps):
            r = radius * d * (1 + (.10 * square(2 * pi * teeth * i / n) if d > .9 else 0)); a = 2 * pi * i / n
            V.append((r * cos(a), r * sin(a), z * thick / 2)); C.append(DEEP if z == .55 else PEARL if d > .9 else PEACH if d < .6 else CREAM)
    m = len(steps)
    for i in range(n):
        for k in range(m - 1): F.append((i * m + k, (i + 1) % n * m + k, (i + 1) % n * m + k + 1, i * m + k + 1))
    return moved((np.array(V), F, C), M)


def pipe(points, r, colour, closed=False):
    """A round bar along a line of points."""
    P = [S.Vector(p) for p in points]; n = len(P); m = n_(14, 6); V, F = [], []
    for i, p in enumerate(P):
        d = (P[(i + 1) % n] - P[i - 1]) if closed else (P[min(n - 1, i + 1)] - P[max(0, i - 1)])
        q = d.normalized().to_track_quat('Z', 'Y' if abs(d.normalized().y) < .9 else 'X')
        V += [tuple(p + q @ S.Vector((r * cos(2 * pi * j / m), r * sin(2 * pi * j / m), 0))) for j in range(m)]
    for i in range(n if closed else n - 1):
        for j in range(m): F.append((i * m + j, i * m + (j + 1) % m, (i + 1) % n * m + (j + 1) % m, (i + 1) % n * m + j))
    if not closed: F += [tuple(range(m))[::-1], tuple((n - 1) * m + j for j in range(m))]
    return np.array(V), F, [colour] * len(V)


def cog(teeth=12):
    """Common, clockwork: a limpet with the teeth of a gear, swirling grooves and a ring of rivets."""
    square = lambda x: min(1, max(-1, 2.4 * cos(x)))
    swirl = lambda u, v: cos(2 * pi * teeth * u + 5 * v)
    def place(u, v):
        a = 2 * pi * u; r = .215 * v * (1 + .085 * square(teeth * a) * min(1, max(0, (v - .80) * 12))) + .0005
        z = .125 * (1 - min(1, v / .80) ** 1.7) + .030 * min(1, max(0, (1 - v) * 14)) + .007 * swirl(u, v) * min(1, v * 4) * min(1, max(0, (.72 - v) * 9)) + ridge(v, 12, .0016)
        return r * cos(a), r * sin(a), z + .014
    def paint(u, v):
        c = mix(CREAM, PEACH, .5 + .5 * swirl(u, v)); c = mix(c, DEEP, .8 * max(0, -swirl(u, v)) ** 3 * min(1, max(0, (.74 - v) * 9)))
        c = mix(c, ROSE, min(1, max(0, (v - .74) * 16))); return mix(c, DEEP, .85 * bump(v, .755, .022))
    rivets = [ball(.0135, (.191 * cos(2 * pi * (i + .5) / 6), .191 * sin(2 * pi * (i + .5) / 6), .046), lambda z: PEARL, n_(16, 6), n_(10, 4)) for i in range(6)]
    return [skin(place, paint, teeth * n_(13, 4), n_(42, 11), .014, lambda u, v: DEEP, -1), *rivets, ball(.034, (0, 0, .170), lambda z: PEARL, n_(24, 8), n_(16, 5))]


def spring():
    """Special, clockwork: a shell wound from one long spring, with a gear for a foot."""
    turns, grow = 6.4, 1.23; at = lambda t: (.150 * grow ** (t - turns), 2 * pi * t, -.52 * grow ** (t - turns)); n = int(turns * n_(60, 14))
    P = [(r * cos(a), r * sin(a), z) for r, a, z in (at(turns * i / n) for i in range(n + 1))]
    V, F, C = pipe(P, .030, CREAM); m = n_(14, 6)
    V = np.array(V); mid = np.repeat(np.array(P), m, axis=0); size = np.repeat([grow ** (turns * i / n - turns) for i in range(n + 1)], m)[:, None]
    V = mid + (V - mid) * (size * .92 + .08)                             # the wire gets thinner towards the tip
    C = [mix(mix(CREAM, PEACH, .5 + .5 * cos(2 * pi * i * 6 * turns / n)), ROSE, bump(((i * 2 * turns / n) % 1) - .5, 0, .10)) for i in range(n + 1) for _ in range(m)]
    tip = (0, 0, -.52 * grow ** -turns + .03)
    return [(V, F, C), ball(.030, tip, lambda z: PEARL, n_(20, 8), n_(12, 5)), wheel(.175, 14, .046, T(0, 0, -.575)), pipe([(0, 0, -.60), (0, 0, tip[2])], .016, DEEP)]


def windup():
    """Special, clockwork: a snail with a key in its side."""
    loop = lambda s: pipe([(s * (.078 + .058 * cos(2 * pi * i / 24)), 0, .235 + .058 * sin(2 * pi * i / 24)) for i in range(24)], .0185, PEARL, True)
    key = [pipe([(0, 0, -.04), (0, 0, .05), (0, 0, .13), (0, 0, .22)], .021, PEARL), ball(.036, (0, 0, .23), lambda z: PEARL, n_(18, 8), n_(12, 5)), loop(-1), loop(1), wheel(.070, 9, .034, T(0, 0, .060))]
    return [*snail(), *(moved(part, T(rz=-2.6)) for part in key)]


def ticker():
    """Rare, clockwork: a clam that keeps a running gear instead of a pearl."""
    low, top, hinge, _ = clam()
    return [low, top, hinge, wheel(.088, 12, .034, T(0, -.02, .125, rx=.95)), ball(.030, (0, -.034, .134), lambda z: ROSE, n_(20, 8), n_(12, 5)), wheel(.050, 9, .028, T(.125, .03, .118, rx=.95)), wheel(.050, 9, .028, T(-.125, .03, .118, rx=.95))]


def engine(turns=2.7, grow=2.75):
    """Rare, clockwork: a nautilus of riveted plates with a flywheel."""
    rivets = []
    for i in range(18):
        t = turns - .10 - i * .066; s = grow ** (t - turns); a = 2 * pi * t
        for w in (.55, -.55): rivets.append(ball(.0125 * s ** .6, ((.150 * s + .160 * s * cos(w)) * cos(a), (.150 * s + .160 * s * cos(w)) * sin(a), .150 * s * sin(w)), lambda z: PEARL, n_(12, 5), n_(8, 3)))
    return [*nautilus(turns, grow), *rivets, wheel(.112, 14, .034, T(0, 0, .118)), wheel(.052, 9, .030, T(.118, -.050, .135)), ball(.032, (0, 0, .130), lambda z: ROSE, n_(20, 8), n_(12, 5)), pipe([(0, 0, 0), (0, 0, .13)], .020, DEEP)]


ALL = (fan, cockle, limpet, whelk, auger, snail, cowrie, clam, nautilus, urchin, star, dollar, cog, spring, windup, ticker, engine)
UP = T(rx=pi / 2)
LIE = {'fan': T(rx=.10), 'cockle': T(rx=.12), 'limpet': T(rx=.10), 'whelk': T(rz=1.0) @ T(rx=pi / 2 - .10) @ T(rz=5.1), 'auger': T(rz=.95) @ T(rx=pi / 2 + .06) @ T(rz=4.6),
       'urchin': T(rx=.34), 'star': T(rx=.10), 'dollar': T(rx=.16), 'cog': T(rx=.14), 'spring': T(rz=.75) @ T(rx=pi / 2 - .12), 'windup': T(rx=.16, ry=.14) @ T(rz=2.6), 'ticker': T(rx=.04),
       'engine': T(rz=.35) @ T(rx=-.16) @ UP @ T(rz=2.3), 'snail': T(rx=.55) @ T(rz=2.6), 'cowrie': T(rz=.25) @ T(rx=1.95) @ T(rx=pi), 'clam': T(rx=.04), 'nautilus': T(rz=.35) @ T(rx=-.16) @ UP @ T(rz=2.3)}      # how each one lies on the beach
SIZE = {'fan': .72, 'cockle': .62, 'limpet': .72, 'whelk': .86, 'auger': .80, 'snail': .80, 'cowrie': .86, 'clam': .78, 'nautilus': .82, 'urchin': .80, 'star': .84, 'dollar': .84, 'cog': .84, 'spring': .72, 'windup': .80, 'ticker': .78, 'engine': .82}
SHELVES = json.load(open(os.path.join(S.ROOT, 'site', 'shells.json'))); BOOK = SHELVES['kinds']


def build(f, mat, fine=True, colors=None):
    """colors: painted for a picture; without, the points keep the shares for the game (warm, stripe, groove, pearl in r, g, b, a)."""
    global FINE
    FINE = fine; name = f.__name__ + ('' if fine else '_far')
    V, F, C = [], [], []
    for v, q, c in f(): F += [tuple(i + len(V) for i in t) for t in q]; V += [tuple(LIE[f.__name__] @ S.Vector(p)) for p in v]; C += list(c)
    low = min(v[2] for v in V); mid = [(min(v[i] for v in V) + max(v[i] for v in V)) / 2 for i in (0, 1)]
    me = bpy.data.meshes.new(name); me.from_pydata([((x - mid[0]) * SIZE[f.__name__], (y - mid[1]) * SIZE[f.__name__], (z - low) * SIZE[f.__name__]) for x, y, z in V], [], F)
    col = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    C = np.clip(np.array(C), 0, 1); C /= C.sum(axis=1, keepdims=True)
    C = np.hstack([C @ np.array(colors), np.ones((len(C), 1))]) if colors else C[:, 1:]
    col.data.foreach_set('color', C.astype(np.float32).ravel())
    me.color_attributes.active_color = col; me.color_attributes.render_color_index = 0
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.00005); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.materials.append(mat); me.shade_smooth()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob


def start(finish=None):
    """finish: how a collection shines, [roughness, metal] from site/shells.json."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m = bpy.data.materials.new('shell'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value, b.inputs['Metallic'].default_value = finish or (.42, 0)
    a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Color'; nt.links.new(a.outputs[0], b.inputs['Base Color'])
    return m


def stage():
    S.stage(False)
    bpy.data.materials['ground'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*SAND, 1)


def export(path):
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE', export_texcoords=False)


if __name__ == '__main__':
    out = os.path.join(S.ROOT, 'site', 'assets', 'shells'); os.makedirs(out, exist_ok=True)
    only = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else list(BOOK) + [f.__name__ for f in ALL]
    if '--of' in sys.argv: only = [k for k, d in BOOK.items() if d['of'] == sys.argv[sys.argv.index('--of') + 1]]
    book = [(k, d) for k, d in BOOK.items() if k in only]; shape = {f.__name__: f for f in ALL}
    m = start(); shine = lambda d: SHELVES['collections'][d['of']].get('finish')
    if '--sheet' in sys.argv:
        cols = min(5, len(book)); rows = -(-len(book) // 5); back = '--side' in sys.argv
        m = start(shine(book[0][1]))
        for i, (k, d) in enumerate(book): build(shape[d['shape']], m, '--far' not in sys.argv, d['colors']).location = ((i % 5 - (cols - 1) / 2) * .58 * (-1 if back else 1), -(i // 5 - (rows - 1) / 2) * .60 * (-1 if back else 1), 0)
        stage(); bpy.context.scene.cycles.samples = 14
        S.shot(sys.argv[sys.argv.index('--sheet') + 1], (0, 0, .10), 180 if back else 0, 42, 1.9 + max(cols * .74, rows * 1.15), (1300, 1000) if rows > 1 else (1300, 520), 62)
    elif '--icons' in sys.argv:
        from PIL import Image
        for k, d in book:
            m = start(shine(d)); o = build(shape[d['shape']], m, True, d['colors']); stage(); bpy.context.scene.cycles.samples = 14
            bpy.context.scene.render.film_transparent = True; bpy.data.objects['Plane'].is_shadow_catcher = True          # see-through, so the page can show a missing one as a silhouette
            S.shot(f'/tmp/icon_{k}.png', (0, 0, o.dimensions.z * .42), -10, 36, .30 + (1.68 if d['shape'] in ('auger', 'urchin', 'spring') else 1.46) * max(o.dimensions.x, o.dimensions.z * 1.2, o.dimensions.y), (240, 240), 60)
            Image.open(f'/tmp/icon_{k}.png').convert('RGBA').resize((144, 144), Image.LANCZOS).save(os.path.join(out, f'{k}.webp'), quality=84, method=6)
    else:
        for f in ALL:
            if f.__name__ not in only: continue
            m = start(); o = build(f, m); print(o.name, 'triangles', sum(len(p.vertices) - 2 for p in o.data.polygons), 'size', [round(d, 2) for d in o.dimensions])
            if '--export' in sys.argv: export(os.path.join(out, f.__name__ + '.glb'))
        m = start()
        for f in ALL: o = build(f, m, False); print(o.name, 'triangles', sum(len(p.vertices) - 2 for p in o.data.polygons))
        if '--export' in sys.argv: export(os.path.join(out, 'far.glb'))
