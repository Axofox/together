"""Box modelling for the villagers (tools/villagers.py): one cube per form, extruded along a path, tapered, bent, then
every edge worn round by the same small amount (Blender's bevel). Few big planes, soft edges: the look of the picture.

Sight gives places: it is the camera of the picture, matched to it, so a pixel and a depth are a point on the villager.
"""
import math
import random
from math import cos, pi, sin

import bpy  # noqa: F401 (first: the others come with it)
import bmesh
from mathutils import Euler, Matrix, Vector

HEAD, LIFT, POSE, YAW, RISE = .93, .03, (-.19, 0, .022), .38, .14       # as in site/islanders.js; RISE: how far the picture looks down
SCALE = 585.6                                                            # pixels of the enlarged picture (3.2 times) in a metre
EDGE = 1.13                                                              # worn edges catch the light


class Sight:
    """The camera of the picture; cx is the pixel of the villager's middle, (hx, hy) how far the head stands from its usual place there."""
    def __init__(self, cx, hx=0, hy=0):
        self.cx = cx; self.off = Vector((hx, hy)); self.body = Matrix.Rotation(YAW, 3, 'Y'); x, y, z = POSE
        self.turn = Matrix.Rotation(x, 3, 'X') @ Matrix.Rotation(y, 3, 'Y') @ Matrix.Rotation(z, 3, 'Z')

    def look(self, v, head):
        v = Vector(v)
        if head: v = HEAD * (self.turn @ (v - Vector((0, .89, 0)))) + Vector((0, .89 + LIFT, 0))
        v = self.body @ v; return Vector((self.cx + SCALE * v.x, 504 - SCALE * ((v.y - .832) * cos(RISE) - v.z * sin(RISE)))) + (self.off if head else Vector((0, 0)))

    def at(self, x, y, z, head=False):
        """The point at this pixel with this depth z (in the villager's own metres, head at rest)."""
        o = self.look((0, 0, z), head); a = self.look((1, 0, z), head) - o; b = self.look((0, 1, z), head) - o; d = Vector((x, y)) - o; k = a.x * b.y - a.y * b.x
        return Vector(((d.x * b.y - d.y * b.x) / k, (a.x * d.y - a.y * d.x) / k, z))

    def head(self, x, y, z): return self.at(x, y, z, True)

    def side(self, x, y, X, head=False):
        """The point at this pixel on the plane x = X: for what lies on the side of the body or the head."""
        o = self.look((X, 0, 0), head); a = self.look((X, 1, 0), head) - o; b = self.look((X, 0, 1), head) - o; d = Vector((x, y)) - o; k = a.x * b.y - a.y * b.x
        return Vector((X, (d.x * b.y - d.y * b.x) / k, (a.x * d.y - a.y * d.x) / k))

    def ear(self, x, y, X): return self.side(x, y, X, True)


def solid(p, vs, fs, col, edge=.012, seg=1, sharp=22, shade=1, glint=EDGE):
    """A closed shape with its edges worn round. shade: a number, or a function of the point."""
    bm = bmesh.new(); V = [bm.verts.new(v) for v in vs]
    for f in fs: bm.faces.new([V[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    worn = set()
    if edge:
        E = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(sharp)]; crest = {e for e in E if e.is_convex}
        r = bmesh.ops.bevel(bm, geom=E, offset=edge, offset_type='OFFSET', segments=seg, profile=.5, affect='EDGES', clamp_overlap=True); worn = set(r['faces'])
    for f in worn: f.material_index = 1
    bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update(); out, faces, ao, seen = [], [], [], {}
    f_s = shade if callable(shade) else (lambda v: shade)
    for f in bm.faces:
        k = f.material_index; t = []
        for v in f.verts:
            key = (v.index, k)
            if key not in seen: seen[key] = len(out); out.append(tuple(v.co)); ao.append(min(1.0, f_s(v.co)) if not k else f_s(v.co) * glint)
            t.append(seen[key])
        faces.append(tuple(t))
    bm.free(); p.add(out, faces, col, ao)


def rows(p, rings, col, closed=True, **k):
    """Rings of the same number of points joined into one body, its two ends closed."""
    n = len(rings[0]); vs = [tuple(v) for r in rings for v in r]; fs = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(rings) - 1) for i in range(n)]
    solid(p, vs, fs + [list(range(n))[::-1], [(len(rings) - 1) * n + i for i in range(n)]], col, **k)


def cube(p, path, col, across=(1, 0, 0), pull=None, **k):
    """One cube, extruded along a path of (point, half width, half thickness): bent, tapered, soft at the edges. across: which way its width runs.
    pull: split each broad face down its middle and pull that edge (out by so much of the thickness, sideways, and twisted from end to end)."""
    pts = [Vector(q[0]) for q in path]; rings = []; prev = None
    for i, (_, w, h) in enumerate(path):
        d = ((pts[min(i + 1, len(pts) - 1)] - pts[i]).normalized() + (pts[i] - pts[max(i - 1, 0)]).normalized()).normalized() if 0 < i < len(pts) - 1 else (pts[1] - pts[0] if i == 0 else pts[-1] - pts[-2]).normalized()
        u = Vector(across); u = (u - d * u.dot(d)).normalized(); n = u.cross(d); stretch = 1 if i in (0, len(pts) - 1) else 1 / max(.6, d.dot((pts[i] - pts[i - 1]).normalized()))
        o = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        if pull: out, side, twist = pull; m = side + twist * (2 * i / (len(path) - 1) - 1); o = ((-1, -1), (m, -1 - out), (1, -1), (1 + out * .4, 0), (1, 1), (m, 1 + out), (-1, 1), (-1 - out * .4, 0))
        rings.append([pts[i] + u * w * x + n * h * stretch * y for x, y in o])
    rows(p, rings, col, **k)


def hull(p, sections, col, corner=0, **k):
    """A box through level sections (height, half width, half depth, shift x, shift z); corner: how much its upright edges are cut."""
    R = []
    for q in sections:
        y, a, b, x, z = (*q, 0, 0)[:5]; c = min(corner, a * .9, b * .9)
        o = [(a, b), (-a, b), (-a, -b), (a, -b)] if not c else [(a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c), (-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c)]
        R.append([(x + u, y, z + v) for u, v in o])
    rows(p, R, col, **k)


def slab(p, pts, thick, col, **k):
    """A flat piece of any convex outline, given in space, this thick towards its front (the side it runs against the clock on)."""
    P = [Vector(v) for v in pts]; n = sum(((P[i] - P[0]).cross(P[i + 1] - P[0]) for i in range(1, len(P) - 1)), Vector()).normalized()
    rows(p, [[v - n * thick * .3 for v in P], [v + n * thick * .7 for v in P]], col, **k)


def line(p, pts, col='cloth', shade=.62, r=.0035, n=4):
    """A sewn line along these points."""
    p.tube([tuple(v) for v in pts], r, col, n); p.now['ao'][-(n * len(pts) + 2):] = [shade] * (n * len(pts) + 2)


# parts the villagers share; each one is a cube or a few, places in metres at rest
def nugget(p, c, d, w, h, out, col, shade=1, rnd=None, tip=.62, edge=.007):
    """A chunky curl: a cut cube that grows from c along d, big flat faces, its corners pulled a little out of true."""
    c, d = Vector(c), Vector(d).normalized(); u = Vector((0, 1, 0)).cross(d) if abs(d.y) < .9 else Vector((1, 0, 0)); u.normalize(); v = d.cross(u); R = []
    j = (lambda: rnd.uniform(-.12, .12)) if rnd else (lambda: 0); turn = rnd.uniform(-.4, .4) if rnd else 0; u, v = u * cos(turn) + v * sin(turn), v * cos(turn) - u * sin(turn)
    o = [(1.04, .10), (.62, .95), (-.55, .98), (-1.04, -.08), (-.62, -.95), (.55, -.98)]; pull = [(j(), j()) for _ in o]; lean = (j(), j())
    for z, k in ((-.6, .78), (.12, 1), (1, tip)): R.append([c + d * out * z + u * w * (k * (x + a) + lean[0] * z) + v * h * (k * (y + b) + lean[1] * z) for (x, y), (a, b) in zip(o, pull)])
    rows(p, R, col, edge=edge, sharp=14, shade=shade)


def curls(p, S, C, R, spots, cols, rnd, shift=0, size=1, out=.075):
    """Curls where the picture has them, (x, y, half width, half height) in pixels, set on a ball round C (a point) with radii R."""
    for i, (x, y, rx, ry) in enumerate(spots):
        z = C.z
        for _ in range(3): q = S.head(x, y, z); e = Vector(((q.x - C.x) / R[0], (q.y - C.y) / R[1])); z = C.z + R[2] * math.sqrt(max(.0, 1 - e.length_squared))
        q = S.head(x, y, z); n = Vector(((q.x - C.x) / R[0] ** 2, (q.y - C.y) / R[1] ** 2, (q.z - C.z) / R[2] ** 2)).normalized(); d = (n + Vector((-.15, .06, .40))).normalized()
        nugget(p, q - n * .035, d, rx / 480 * size, ry / 480 * size, out, cols[(i + shift) % len(cols)], rnd.uniform(.95, 1.06), rnd)


def lock(p, path, col, across=(1, 0, 0), k=1, rnd=None, edge=.008):
    """A lock of hair: one cube along (point, half width, half thickness), split down its middle, the middle pulled out."""
    cube(p, path, col, across, edge=edge, shade=k, pull=(rnd.uniform(.18, .34), rnd.uniform(-.25, .25), rnd.uniform(-.12, .12)) if rnd else (.24, 0, 0))


def visage(p, S, SKIN, INK, BROW, LIPS, brows=(), top=1.36, dy=0, cheeks=(), ears=True, wide=.0095, bold=1):
    """The block of the head: a worn cube with ears, tall eyes, brows (pixels: three points each) and a smile."""
    hull(p, [(.930, .240, .205, 0, .125), (top, .243, .205, 0, .125)], SKIN, edge=.034, seg=3); up = -dy / 545
    for s in (-1, 1):
        if ears: hull(p, [(.975, .080, .046, s * .275, .010), (1.128, .084, .050, s * .278, .010)], SKIN, edge=.022, seg=3)
        o = [(.027 * math.copysign(abs(cos(t)) ** (2 / 3), cos(t)), .052 * math.copysign(abs(sin(t)) ** (2 / 3), sin(t))) for t in (2 * pi * i / 14 for i in range(14))]
        p.plate(o, .3365, INK, .003, lambda v, s=s: (v[0] + s * .139, v[1] + 1.133 + up, v[2]), 1, .32)
        for r, c, z in zip((.044, .032, .019), cheeks, (.3308, .3318, .3328)): p.dot((s * .188, 1.040 + up, z), r, r * .80, c); p.soft |= {c}
    for o in brows: cube(p, [(S.head(x, y, .334), w * bold, .012) for (x, y), w in zip(o, (.014, .017, .014))], BROW, (0, 1, 0), edge=.006, shade=.95)
    vs = []
    for i in range(11): a = -pi / 2 + (i / 10 - .5) * 2.2; w = wide if 0 < i < 10 else .004; vs += [(r * cos(a), 1.076 + up + r * .82 * sin(a), z) for r, z in ((.058 - w, .326), (.058, .335), (.058 + w, .326))]
    p.skin(vs, 3, LIPS)


def boots(p, s, BOOT, TOE, SOLE, SEAM='5f3d2e', STITCH='b98246', top=.300, straps=True, turn=.31, flap=True):
    """A long boot, low at the toe, turned out from the ankle. s: -1 right, 1 left; the leg's part is open already."""
    q = lambda x: s * x; ankle = len(p.now['v']); X = q(.182); hull(p, [(.05, .108, .108, X, -.050), (.16, .102, .102, X, -.044), (top, .090, .100, q(.176), -.020)], BOOT, .018, edge=.012)
    hull(p, [(.0, .129, .204, X, .038), (.050, .129, .204, X, .038)], SOLE, .055, edge=.009)
    cap = [(.046, .122, .130, X, .102), (.092, .122, .129, X, .101), (.126, .112, .115, X, .094), (.150, .088, .090, X, .084), (.160, .050, .060, X, .080)]; hull(p, cap, TOE, .050, edge=.012, seg=2, sharp=15)
    hull(p, [(.046, .110, .050, X, -.112), (.112, .105, .046, X, -.108)], BOOT, .02, edge=.010)
    x = X + q(.040); line(p, [(x, y, z + b + .0015) for y, a, b, _, z in cap[:4]] + [(x, .1625, .100), (x, .160, .030)], SEAM, .9, .0035)
    if flap: slab(p, [(X + x, y, .080 - .10 * (y - .17)) for x, y in ((-.062, .140), (.062, .140), (.056, .262), (-.056, .262))], .026, BOOT, edge=.008); line(p, [(X + x, y, .100 - .10 * (y - .17)) for x, y in ((-.056, .15), (-.050, .254), (.050, .254), (.056, .15))], STITCH, .8, .0035)
    if straps:
        for y in (.182, .208): slab(p, [(X + x, y + dy, .098 - .10 * (y - .17)) for x, dy in ((-.044, -.008), (.044, -.008), (.044, .008), (-.044, .008))], .014, TOE, edge=.004)
    t = Matrix.Rotation(q(turn), 3, 'Y'); o = Vector((X - q(.122), 0, -.040))
    for i in range(ankle, len(p.now['v'])): p.now['v'][i] = tuple(t @ (Vector(p.now['v'][i]) - o) + o)


def trousers(p, s, col, hem=.246, cuff=.0, deep=.0, wide=1, seam=.70):
    """One leg of the shorts, wider at the hem; cuff: how high it is turned up."""
    q = lambda x: s * x; p.part('leg_R' if s < 0 else 'leg_L', (q(.122), .42, 0)); w = wide
    hull(p, [(hem, .148 * w, .168 * w, q(.158), .004), (hem + .054, .142 * w, .162 * w, q(.153), .002), (.400, .128, .152, q(.134), 0), (.470, .112, .140, q(.114), 0)], col, .030, edge=.012)
    if cuff: hull(p, [(hem - .004, .158 * w, .178 * w, q(.159), .004), (hem + cuff, .150 * w, .171 * w, q(.154), .003)], col, .032, edge=.010)
    elif seam: line(p, [(q(.1535) + x * w, hem + .054, z * w) for x, z in ((-.1445, .1345), (-.1145, .1645), (.1145, .1645), (.1445, .1345), (.1445, -.1345), (.1145, -.1645), (-.1145, -.1645), (-.1445, -.1345), (-.1445, .1345))], col, seam); line(p, [(q(.155), hem + .054, .1665 * w), (q(.158), hem + .004, .1725 * w)], col, seam)


REST = Vector((-.287, .685, .0)), Vector((-.360, .500, .040))              # elbow and hand of a right arm that hangs


def limb(p, part, s, SLEEVE, CUFF, SKIN, HAND=None, E=None, G=None, rolls=1, cuff=(.080, .120), long=False, fat=1, glove=None, ROLL=None, top=True, big=1):
    """Sleeve, rolled cuff, forearm and a mitten, each one cube. cuff: how long and how wide; long: the sleeve goes down to the wrist; glove: colour of its rim."""
    HAND = HAND or SKIN; E = Vector(E) if E else Vector((-s * REST[0].x, *REST[0][1:])); G = Vector(G) if G else Vector((-s * REST[1].x, *REST[1][1:])); L, W = cuff
    A = Vector((s * .190, .835, 0)); d = (E - A).normalized(); f = (G - E).normalized(); u = (0, 0, 1) if abs(f.z) < .9 else (0, 1, 0); p.part(part, (s * .36, .816, 0)); k = fat
    if top: cube(p, [(A - d * .02, .078, .060), (A + d * .06, .086 * k, .076 * k), (E - d * .035, .096 * k, .090 * k)], SLEEVE, u, edge=.020)
    if long:
        cube(p, [(E - d * .06, .094 * k, .088 * k), (E + f * .02, .096 * k, .092 * k), (G - f * .085, .098 * k, .094 * k)], SLEEVE, u, edge=.018)
        if CUFF: cube(p, [(G - f * (.075 + L), W * .90, W * .88), (G - f * .070, W * .92, W * .90)], CUFF, u, edge=.012)
    else:
        if rolls > 1: cube(p, [(E - d * .070, W * .90, W * .87), (E - d * .010, W * .92, W * .88)], ROLL or SLEEVE, u, edge=.012)
        if CUFF: cube(p, [(E - d * L * .3, W, W * .97), (E + d * L * .7, W * .975, W * .94)], CUFF, u, edge=.014)
        cube(p, [(E, .066, .066), (G - f * .04, .068, .066)], SKIN, u, edge=.018)
    if glove: cube(p, [(G - f * .095, .080, .078), (G - f * .055, .082, .080)], glove, u, edge=.010)
    m = big; cube(p, [(G - f * .072 * m, .084 * m, .078 * m), (G + f * .010, .092 * m, .086 * m), (G + f * .088 * m, .076 * m, .072 * m)], HAND, u, edge=.026, seg=3)
    t = G + Vector((-s * .055, .012, .070)) * m; cube(p, [(t - f * .035, .030 * m, .032 * m), (t + f * .035, .034 * m, .034 * m), (t + f * .066, .026 * m, .026 * m)], HAND, (1, 0, 0), edge=.012)


def trunk(p, SHIRT, SKIN, SEAT=None, neck=True, wide=1):
    """Chest, neck and the seat of the shorts."""
    p.part('body', (0, .42, 0)); w = wide
    hull(p, [(.500, .205 * w, .140), (.640, .198 * w, .138), (.780, .192 * w, .128), (.850, .150, .105), (.878, .090, .078)], SHIRT, .045, edge=.016)
    if SEAT: hull(p, [(.400, .228, .146), (.470, .226, .150), (.570, .206, .143)], SEAT, .035, edge=.012)
    if neck: hull(p, [(.840, .066, .062, 0, .004), (.985, .066, .062, 0, .004)], SKIN, .022, edge=.010)


def girdle(p, col, low=.542, high=.614, out=0): hull(p, [(low, .218 + out, .154 + out), (high, .214 + out, .151 + out)], col, .040, edge=.009)


def cut(p, S, outline, z, thick, col, head=False, tilt=0, edge=.005, **k):
    """A flat piece cut out along these pixels of the picture, at depth z (tilt: deeper by so much a metre to the side)."""
    P = [S.at(x, y, z, head) for x, y in outline]; m = sum(P, Vector()) / len(P)
    if tilt: P = [S.at(x, y, z + tilt * (v.x - m.x), head) for (x, y), v in zip(outline, P)]
    n = sum((a.cross(b) for a, b in zip(P, P[1:] + P[:1])), Vector())
    slab(p, P if n.z > 0 else P[::-1], thick, col, edge=edge, **k)


def purse(p, S, corners, deep, col, rim=1.22, belly=.016, folds=True, flip=1):
    """A soft bag seen from the front: corners TL, TR, BR, BL as (x, y, z). Gives back t(u, v, z), the points on its bulging front."""
    TL, TR, BR, BL = (S.at(*c) for c in corners); out = (TR - TL).cross(TL - BL).normalized(); out = out if out.z > 0 else -out
    def t(u, v, z=0):
        k, m = (u + 1) / 2, (v + 1) / 2; full = max(0, 1 - u * u) * max(0, 1 - abs(v) ** 3)
        o = BL.lerp(BR, k).lerp(TL.lerp(TR, k), m); o += (TR - TL) * .045 * u * (1 - v * v) - Vector((0, .013 * (1 - u * u) * (1 if v < 0 else -.55) * abs(v) ** 3, 0))
        return o + out * (belly * full * (1 - .35 * v) + z)
    way = [(-1, -.93), (-.92, -1), (-.45, -1), (0, -1), (.45, -1), (.92, -1), (1, -.93), (1, -.45), (1, 0), (1, .45), (1, .95), (.94, 1), (.4, 1), (0, 1), (-.4, 1), (-.94, 1), (-1, .95), (-1, .45), (-1, 0), (-1, -.45)]
    side = [[t(u * k, v * k, z) for u, v in way] for k, z in ((.93, -deep), (1.0, -deep + .010), (1.03, -deep * .5), (1.0, -.010), (.95, 0))]
    n = len(way); vs = [v for q in side for v in q]; quad = lambda j: [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for i in range(n)]; fs = [f for j in range(4) for f in quad(j)]
    for k in (.62, .30): vs += [t(u * k, v * k) for u, v in way]
    fs += quad(4) + quad(5); vs.append(t(0, 0)); fs += [[6 * n + i, 6 * n + (i + 1) % n, 7 * n] for i in range(n)] + [list(range(n))[::-1]]
    solid(p, vs, fs, col, edge=0, shade=lambda v: .90 + .10 * min(1, max(0, (v - TL).dot(out) / .03 + 1)))
    line(p, [t(u * .985, v * .985, -.004) for u, v in way + way[:1]], col, rim, .0042, 5)
    if folds:
        for u0, v0, u1, v1 in ((-.10, .93, -.42, .62), (.22, .93, .50, .66)): line(p, [t(u0, v0, .0005), t((u0 + u1) / 2 + .03, (v0 + v1) / 2, .0008), t(u1, v1, .0002)], col, .72, .0026)
    return t


def ankles(p, s, SKIN, BOOT, TOE, SOLE, COLLAR=None, high=.40, STITCH='b98246', sock=None):
    """A bare leg (or a stocking) in a low boot with a collar."""
    p.painted.add(SKIN); q = lambda x: s * x; hull(p, [(.12, .076, .078, q(.178), -.036), (high, .080, .084, q(.150), -.006)], SKIN, .018, edge=.014)
    boots(p, s, BOOT, TOE, SOLE, STITCH=STITCH, top=.175, straps=False, flap=False)
    if COLLAR: hull(p, [(.158, .100, .102, q(.182), -.034), (.215, .098, .100, q(.180), -.030)], COLLAR, .022, edge=.009)


def dome(p, S, col, F, T, w=.33, deep=.31, z=.02, low=.95, corner=.12, back=True, nape=.86, shade=1):
    """Hair that fits the head like a cap: from the hairline F up to T, and down to the neck behind the ears."""
    Q = lambda k: F + (T - F) * k
    if back: hull(p, [(low, w * nape * .92, .150, 0, -.130), (low + .13, w * nape, .195, 0, -.125), (1.26, w * .97, .235, 0, -.100), (F - .02, w, .275, 0, -.060)], col, corner * .8, edge=.022, seg=2, shade=shade)
    hull(p, [(F - .03, w, deep, 0, z), (Q(.35), w * .985, deep * .98, 0, z - .005), (Q(.72), w * .85, deep * .84, 0, z - .015), (T, w * .5, deep * .5, 0, z - .03)], col, corner, edge=.024, seg=2, shade=shade)


def drop(p, col, spots, rnd, edge=.008):
    """Locks from pixels: ((points as (vector, half width, half thickness)), slant of the width towards the front, shade)."""
    for o, a, k in spots: lock(p, o, col, (1, 0, a), k, rnd, edge)


def tufts(p, S, col, spots, rnd, z=(.27, .383, .355), e=(.050, .042, .032), a=0):
    """Chunky locks of a fringe, each (x, y, half width) three times: under the cap, at the crease, at the tip, in pixels and metres."""
    for i, o in enumerate(spots):
        side = o[9] if len(o) > 9 else a; back = .10 * abs(side)
        lock(p, [(S.head(o[3 * j], o[3 * j + 1], z[j] - back), o[3 * j + 2], e[j]) for j in range(3)], col, (1, 0, side), rnd.uniform(.94, 1.05), rnd)


def mop(p, S, C, R, spots, cols, rnd, n=22, size=.105, out=.085, low=-.55, front=-.05, scale=1):
    """A head full of chunky curls: where the picture has them, and n more round the back of the same ball."""
    curls(p, S, C, R, spots, cols, rnd, size=scale, out=out); k = 0
    for i in range(n * 3):
        y = 1 - 2 * (i + .5) / (n * 3); a = i * 2.39996; e = Vector((math.sqrt(1 - y * y) * cos(a), y, math.sqrt(1 - y * y) * sin(a)))
        if e.z > front or y < low: continue
        k += 1; o = Vector((C.x + e.x * R[0], C.y + e.y * R[1], C.z + e.z * R[2])); d = Vector((e.x / R[0], e.y / R[1], e.z / R[2])).normalized()
        nugget(p, o - d * .045, d, size * rnd.uniform(.9, 1.15), size * rnd.uniform(.9, 1.15), out, cols[k % len(cols)], rnd.uniform(.93, 1.06), rnd)


def coil(p, y, a, b, h, t, col, z=0, dip=0, n=12, rnd=None, shade=1):
    """A roll of cloth round the neck: ellipse a by b, half height h, half thickness t, dip: lower at the front."""
    R = []
    for i in range(n + 1):
        w = 2 * pi * i / n - pi / 2; j = rnd.uniform(.92, 1.08) if rnd and 0 < i < n else 1; R.append((Vector((a * cos(w), y - dip * sin(w), z + b * sin(w))), h * j, t * j))
    cube(p, R, col, (0, 1, 0), edge=.010, pull=(.35, .1, 0), shade=shade)


def goggle(p, c, d, brass, lens, pad, r=1, shine=('a9cdc6', '5f9d92'), n=16):
    """One half of a pair of goggles, looking along d."""
    from villager_kit import lying, oval, unit
    t = lying(tuple(c), unit(d)); ring = lambda prof: [t((q * r * cos(2 * pi * i / n), q * r * sin(2 * pi * i / n), z)) for q, z in prof for i in range(n)]
    if pad: p.skin(ring([(.118, -.105), (.136, -.052), (.132, -.030), (.112, -.022)]), n, pad)
    vs = []
    for i in range(n): vs += [t((q * r * cos(2 * pi * i / n), q * r * sin(2 * pi * i / n), z)) for q, z in ((.082, -.06), (.084, .024), (.108, .028), (.119, .016), (.116, -.06))]
    p.skin(vs, 5, brass, closed=True); p.plate(oval(.086 * r, .086 * r, n), .004, lens, .010, t, 1, -.04)
    for q, col in zip(([(.012, .030), (.050, .012), (.058, .036), (.026, .056)], [(-.045, -.052), (.012, -.060), (-.012, -.018)]), shine): p.plate([(x * r, y * r) for x, y in q], .0065, col, .001, t, 1, .002)


def patch(p, S, x, y, head=False, up=(0, 1, 0), tree=None):
    """What the picture shows at this pixel, found on the villager so far: a plane to draw on, (x, y) along the surface, z off it."""
    from villager_kit import lying
    a, b = S.at(x, y, 1.3, head), S.at(x, y, -1.3, head); d = (b - a).normalized(); hit, n, *_ = (tree or p.surface()).ray_cast(a, d)
    if hit is None: raise ValueError(f'{p.name}: nothing at {x}, {y}')
    return lying(tuple(hit), tuple(-n if n.dot(d) > 0 else n), up)


def stitch(p, S, way, col, r=.0062, dash=15, gap=9, head=False, off=.003, shade=1):
    """A dashed trim along these pixels, laid onto what is there."""
    tree = p.surface(); run = 0
    for (x0, y0), (x1, y1) in zip(way, way[1:]):
        L = math.dist((x0, y0), (x1, y1)); n = max(1, round(L / (dash + gap)))
        for i in range(n):
            o = []
            for k in ((i + .02) / n, (i + .02 + dash / (dash + gap)) / n):
                try: o.append(patch(p, S, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, head, tree=tree)((0, 0, off)))
                except ValueError: pass
            if len(o) == 2: line(p, o, col, shade, r)


def twine(p, pts, r, col):
    """Rope through these points, laid from short turns."""
    from villager_kit import rod
    L = [Vector(v) for v in pts]; way = []
    for i in range(len(L) - 1):
        a, b, c, d = L[max(0, i - 1)], L[i], L[i + 1], L[min(i + 2, len(L) - 1)]; way += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in (k / 8 for k in range(8))]
    way.append(L[-1]); run = [0]
    for a, b in zip(way, way[1:]): run.append(run[-1] + (b - a).length)
    n = round(run[-1] / (r * 1.55)); at = lambda u: next(way[k].lerp(way[k + 1], (u - run[k]) / max(1e-6, run[k + 1] - run[k])) for k in range(len(way) - 1) if u <= run[k + 1] + 1e-6)
    for i in range(n):
        a, b = at(run[-1] * i / n), at(run[-1] * (i + 1) / n); f = (b - a).normalized(); rod(p, tuple(a - f * r * .10), tuple(b + f * r * .10), ((0, r * .84), (.16, r * 1.0), (.80, r * 1.06), (1, r * .84)), col, 8, .97 + .05 * (i % 2))


def strand(p, pts, r, cols, rnd, flat=.9, head=True, S=None):
    """A thick strand of blocks from point to point (dreadlocks, plaits), each block a little out of true. pts: points, or pixels with a depth."""
    L = [S.at(*q, head) if S else Vector(q) for q in pts]; cols = [cols] if isinstance(cols, str) else cols
    for i, (a, b) in enumerate(zip(L, L[1:])):
        d = (b - a).normalized(); u = Vector((0, 0, 1)) if abs(d.z) < .8 else Vector((1, 0, 0)); w = r * rnd.uniform(.94, 1.06)
        cube(p, [(a - d * r * .12, w * .86, w * .86 * flat), (a.lerp(b, .5) + Vector((0, r * .06, 0)), w, w * flat), (b + d * r * .12, w * .88, w * .88 * flat)], cols[i % len(cols)], d.cross(u), edge=r * .26, shade=rnd.uniform(.95, 1.05))


def flow(p, curves, n, col, thick=.016, shade=1, wave=.0, hem=0, rnd=None):
    """Hanging cloth through curves of the same number of points, from one edge round to the other; wave: how deep it folds towards the hem."""
    C = [[Vector(v) for v in c] for c in curves]; m = len(C[0]); wob = [rnd.uniform(-1, 1) if rnd else 0 for _ in range(n + 1)]
    def at(k, t):
        u = t * (len(C) - 1); i = min(int(u), len(C) - 2); f = u - i; a, b, c, d = (C[min(max(j, 0), len(C) - 1)][k] for j in (i - 1, i, i + 1, i + 2))
        v = .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3); q = round(t * n); o = Vector((v.x, 0, v.z)).normalized()
        if 0 < q < n: v += o * wave * k / (m - 1) * (1 if q % 2 else -1)
        if k == m - 1: v.y += hem * wob[q]
        return tuple(v)
    p.drape((m, n), at, col, thick, shade)


def brimmed(S, x, y, z, tilt, roll=0):
    """Where a hat sits: (x, y) the pixel of the middle of its brim at depth z, tilted back and to the side. Gives t(v) for points of the hat."""
    o = S.head(x, y, z); turn = Matrix.Rotation(roll, 3, 'Z') @ Matrix.Rotation(-tilt, 3, 'X'); return lambda v: turn @ Vector(v) + o


def stripes(p, part, s, E, cols, k=1):
    """A sleeve of bands from the shoulder to the elbow."""
    p.part(part, (s * .36, .816, 0)); A = Vector((s * .190, .835, 0)); d = (E - A).normalized(); L = (E - A).length - .02; n = len(cols); R = lambda u: ((.080 + .018 * min(1, u * 2)) * k, (.066 + .026 * min(1, u * 2)) * k)
    for i, c in enumerate(cols): cube(p, [(A + d * L * i / n, *R(i / n)), (A + d * L * (i + 1) / n, *R((i + 1) / n))], c, (0, 0, 1), edge=.006)


def sheet(p, way, C, thick, col, k=1, edge=.010):
    """A broad sheet of hair bent over the head: outlines from the crown to the hairline, one after the other along its fall; its inside lies towards C."""
    rows(p, [[*r, *(v + (C - v).normalized() * thick for v in reversed(r))] for r in way], col, edge=edge, sharp=50, shade=k)


def temples(p, col, F, sides=(1,), seed=7, low=1.17, z=.0, k=1, x=0, n=2):
    """Hair on the side of the head the picture does not show: from the hairline F down to the ear, between the locks at the face and the hair at the back."""
    rnd = random.Random(seed)
    for s in sides:
        for c, d, w in ((-.055, 0, .100), (.115, .035, .095), (.225, .060, .078))[:n]: lock(p, [((s * (.245 + x), F - .02, c + z), w * .96, .055), ((s * (.285 + x), low + .11 + d, c + z), w, .046), ((s * (.272 + x), low + d, c + z), w * .74, .034)], col, (0, 0, 1), k * rnd.uniform(.93, 1.02), rnd)


def tuck(p, first, t, r0, low=-.014, slope=.075, high=.36, room=.27, into=True):
    """Hair under a hat (t from brimmed): from point `first` on, whatever would come through the brim goes under it, whatever would come through the crown into it.
    Call it before the hat is made, or the hat is tucked as well. into=False: all of it stays under the brim, for a flat wide brim that can be seen from above (an edge from the crown to the brim would come through)."""
    o = Vector(t((0, 0, 0))); back = Matrix([Vector(t(e)) - o for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]); py = Vector(p.now['pivot'])
    for i in range(first, len(p.now['v'])):
        v = back @ (Vector(p.now['v'][i]) + py - o); r = math.hypot(v.x, v.z); top = low - slope * max(0, r - r0)
        if v.y <= top: continue
        if not into or r > room - .02 or v.y < .02: v.y = top
        else: k = min(1, room / max(r, 1e-6)); v = Vector((v.x * k, min(v.y, high), v.z * k))
        p.now['v'][i] = tuple(Vector(t(v)) - py)


def flatcap(p, S, x, y, col, rnd, first, tilt=.50, roll=.13, big=1, slouch=-.045, peak=.600, z=-.05):
    """A flat cap that sits at this pixel: soft panels that slouch to one side, a stiff peak. first: where the hair starts that goes under it."""
    t = brimmed(S, x, y, z, tilt, roll); tuck(p, first, t, .37, -.016, 0, .26, .33); m = 12
    w = lambda r, y, dx=0, dz=0, j=0: [t(((r + rnd.uniform(-j, j)) * cos(a) + dx, y + rnd.uniform(-j, j), (r + rnd.uniform(-j, j)) * sin(a) + dz)) for a in (2 * pi * (i + .5) / m for i in range(m))]
    P = [w(.35, -.012), w(.395, -.018), w(.440 * big, .055, slouch * .4, -.02, .008), w(.475 * big, .140, slouch, -.05, .014), w(.415 * big, .225, slouch * 1.1, -.05, .014), w(.27 * big, .282, slouch, -.03, .010), w(.08, .300, slouch * .9, -.02)]; rows(p, P, col, edge=.012, sharp=9)
    for i in range(m): line(p, [r[i] + (r[i] - Vector(t((0, .1, 0)))).normalized() * -.003 for r in P[2:6]], col, .72, .003)
    k = [(a, 1 - .10 * abs(cos(a)) ** 3) for a in (.10 + (pi - .20) * i / 10 for i in range(11))]; o = [Vector(t((.455 * cos(a) * q, .040 - .055 * sin(a), peak * sin(a) * q))) for a, q in k]; inner = [Vector(t((.38 * cos(a), .055, .36 * sin(a)))) for a, _ in k]; U = Vector(t((0, 1, 0))) - Vector(t((0, 0, 0)))
    rows(p, [[a + (e - a) * u + U * h for u, h in ((0, -.028), (.55, -.018), (1, -.016), (1, .016), (.55, .022), (0, .018))] for a, e in zip(inner, o)], col, edge=.008, sharp=25); line(p, [e.lerp(a, .10) + U * .018 for a, e in zip(inner, o)], col, .7, .003)


def bun(p, C, f, r, col, rnd, n=6):
    """A bun wound in fat strands round the direction f, like the slices of a melon, with grooves between them."""
    C, f = Vector(C), Vector(f).normalized(); u = Vector((0, 1, 0)).cross(f).normalized(); v = f.cross(u)
    for i in range(n):
        a = 2 * pi * (i + .5) / n; e = u * cos(a) + v * sin(a); q = f.cross(e); k = rnd.uniform(.95, 1.07); w = math.tan(pi / n) * .90
        way = [(C + f * r * g + e * r * (h * k - .26), r * w * h, r * .26) for g, h in ((-.95, .50), (-.55, .92), (.05, 1.05), (.60, .86), (.98, .42))]
        cube(p, way, col, q, edge=.012, pull=(.42, rnd.uniform(-.3, .3), 0), sharp=26, glint=1.03, shade=rnd.uniform(.90, 1.08))
    p.ball(tuple(C + f * r * .15), r * .66, col, 0)
