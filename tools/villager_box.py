"""Box modelling for the villagers (tools/villagers.py): one cube per form, extruded along a path, tapered, bent, then
every edge worn round by the same small amount (Blender's bevel). Few big planes, soft edges: the look of the picture.

Sight gives places: it is the camera of the picture, matched to it, so a pixel and a depth are a point on the villager.
"""
import math
from math import cos, pi, sin

import bpy  # noqa: F401 (first: the others come with it)
import bmesh
from mathutils import Euler, Matrix, Vector

HEAD, LIFT, POSE, YAW, RISE = .93, .03, (-.19, 0, .022), .38, .14       # as in site/islanders.js; RISE: how far the picture looks down
SCALE = 585.6                                                            # pixels of the enlarged picture (3.2 times) in a metre
EDGE = 1.13                                                              # worn edges catch the light


class Sight:
    """The camera of the picture; cx is the pixel of the villager's middle."""
    def __init__(self, cx):
        self.cx = cx; self.body = Matrix.Rotation(YAW, 3, 'Y'); x, y, z = POSE
        self.turn = Matrix.Rotation(x, 3, 'X') @ Matrix.Rotation(y, 3, 'Y') @ Matrix.Rotation(z, 3, 'Z')

    def look(self, v, head):
        v = Vector(v)
        if head: v = HEAD * (self.turn @ (v - Vector((0, .89, 0)))) + Vector((0, .89 + LIFT, 0))
        v = self.body @ v; return Vector((self.cx + SCALE * v.x, 504 - SCALE * ((v.y - .832) * cos(RISE) - v.z * sin(RISE))))

    def at(self, x, y, z, head=False):
        """The point at this pixel with this depth z (in the villager's own metres, head at rest)."""
        o = self.look((0, 0, z), head); a = self.look((1, 0, z), head) - o; b = self.look((0, 1, z), head) - o; d = Vector((x, y)) - o; k = a.x * b.y - a.y * b.x
        return Vector(((d.x * b.y - d.y * b.x) / k, (a.x * d.y - a.y * d.x) / k, z))

    def head(self, x, y, z): return self.at(x, y, z, True)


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
