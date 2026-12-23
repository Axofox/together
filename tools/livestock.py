"""Round toy animals for the farms: a cow, a pig and a goat, each with a winding key, from the shop kit (tools/shops.py).

Run: python3 tools/livestock.py --export                         writes site/assets/shops/livestock.glb for the game
     python3 tools/livestock.py --sheet /tmp/livestock.png      all three on one lawn

They look along -x, so a farm can show them from the side. A villager is 1.35 m tall, the cow reaches to the shoulder.
Hull, loft, patch, leaf and tube at the top are the shapes that tools/farms.py builds its big animals from.
"""
import os
import sys
from math import cos, pi, radians, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shops as S
from farm import plate, smooth
from pigeon import ball
from robotstore import torus, winding_key
from shops import Kit, Matrix, T, Vector

flat = lambda x, y, z: Matrix.Diagonal((x, y, z, 1))


class Hull:
    """A smooth body along local x through rings (x, half width, lowest, highest). a = 0 is the back, + goes to local -y."""

    def __init__(self, rings, M=None, q=.90):
        self.rings, self.M, self.q = rings, M or Matrix(), q
        self.x0, self.x1 = rings[0][0], rings[-1][0]
        w, lo, hi = smooth(rings, (self.x0 + self.x1) / 2); self.mid = self.M @ Vector(((self.x0 + self.x1) / 2, 0, (lo + hi) / 2))

    def at(self, x, a, off=0.0):
        w, lo, hi = smooth(self.rings, x); q = lambda t: abs(t) ** self.q * (1 if t > 0 else -1)
        p = self.M @ Vector((min(max(x, self.x0), self.x1), -w * q(sin(a)), (lo + hi) / 2 + (hi - lo) / 2 * q(cos(a))))
        return p + self.out(x, a) * off if off else p

    def out(self, x, a):
        e = .02; x = min(max(x, self.x0 + e), self.x1 - e)
        n = (self.at(x + e, a) - self.at(x - e, a)).cross(self.at(x, a + e) - self.at(x, a - e)).normalized()
        w, lo, hi = smooth(self.rings, x)
        return n if n.dot(self.at(x, a) - self.M @ Vector((x, 0, (lo + hi) / 2))) > 0 else -n

    def frame(self, x, a, off=0.0, forward=0.0):
        """A place on the skin: local z looks out, local y is up. forward turns the look towards the nose (+x)."""
        n = (self.out(x, a) + (self.M.to_3x3() @ Vector((forward, 0, 0)))).normalized(); r = Vector((0, 0, 1)).cross(n).normalized(); up = n.cross(r)
        E = Matrix((r, up, n)).transposed().to_4x4(); E.translation = self.at(x, a, off)
        return E


def loft(k, mat, h, xs, n=16):
    """The skin of a hull as one closed shell."""
    q = S.metres(mat); v = [h.at(x, 2 * pi * i / n) for x in xs for i in range(n)]; f, u = [], []; s = k.rnd.random()
    R = max(smooth(h.rings, x)[0] for x in xs); reps = max(1, round(2 * pi * R / q)); run = [0]
    for a, b in zip(xs, xs[1:]): run.append(run[-1] + (h.at(b, 0) - h.at(a, 0)).length)
    for i in range(len(xs) - 1):
        for j in range(n):
            c = (j + 1) % n; f.append((i * n + j, i * n + c, i * n + n + c, i * n + n + j))
            u.append([(run[i] / q + s, j / n * reps), (run[i] / q + s, (j + 1) / n * reps), (run[i + 1] / q + s, (j + 1) / n * reps), (run[i + 1] / q + s, j / n * reps)])
    for i in (0, len(xs) - 1):
        r = [i * n + j for j in range(n)]; c = v[r[0]]; f.append(tuple(r)); u.append([((v[t] - c).y / q + .3, (v[t] - c).z / q + .3) for t in r])
    k.add(mat, v, f, u)


def patch(k, mat, h, x, a, rx, ry, off=.035, n=12, rough=.16, studs=0, stud='brass'):
    """A blob of another colour or a riveted plate, bent over the hull. rx along the body, ry across, in metres."""
    r = k.rnd; q = S.metres(mat); s = r.random(); w = max(smooth(h.rings, x)[0], .1)
    R = [1 + r.uniform(-rough, rough) for _ in range(n)]; P = lambda t, i: (x + rx * t * R[i] * cos(2 * pi * i / n), a + ry * t * R[i] * sin(2 * pi * i / n) / w)
    v, uv = [h.at(x, a, off)], [(s, s)]
    for t, o in ((.36, off), (.70, off), (1, off * .85), (1.0, -off * 1.2)):
        for i in range(n): px, pa = P(t, i); v.append(h.at(px, pa, o)); uv.append(((px - x) / q + s, (pa - a) * w / q + s))
    f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + c * n + i, 1 + c * n + n + i, 1 + c * n + n + (i + 1) % n, 1 + c * n + (i + 1) % n) for c in range(3) for i in range(n)] + [tuple(1 + 3 * n + i for i in range(n))]
    k.add(mat, v, f, [[uv[t] for t in g] for g in f])
    for j in range(studs):
        i = j * n / studs; i0 = int(i) % n; px, pa = P(.86, i0); M = h.out(px, pa).to_track_quat('Z', 'Y').to_matrix().to_4x4(); M.translation = h.at(px, pa, off - .03)
        k.lathe([(.044, -.02), (.044, .035), (.0005, .065)], M, stud, 5, False)


def leaf(k, mat, root, d, across, L, W, th=.04, droop=.0, cup=.12, tip=.12, n=6, root_w=.45):
    """An ear: from the root along d, bent down by droop, hollow by cup, widest in the middle."""
    root, d, across = Vector(root), Vector(d).normalized(), Vector(across).normalized(); up = across.cross(d).normalized(); rows = []
    for i in range(n + 1):
        t = i / n; w = W / 2 * max(tip, (root_w + (1 - root_w) * sin(pi * min(1, t * 1.05 + .08))) * (1 - max(0, t - .55) ** 2 * 3.4))
        c = root + d * L * t + Vector((0, 0, -droop * t * t * L)); rows.append([c + across * w * s - up * cup * W * (1 - s * s) for s in (-1, -.5, 0, .5, 1)])
    plate(k, mat, rows, th, rows[n // 2][2] - up * 9)


def tube(k, pts, radii, mat, n=8):
    """A tapering round bar through many points: horns, curly tails."""
    pts = [Vector(p) for p in pts]; c = len(pts); v = []; u0 = None; q = S.metres(mat); run = 0; runs = []
    for i, p in enumerate(pts):
        d = (pts[min(c - 1, i + 1)] - pts[max(0, i - 1)]).normalized(); u = u0 if u0 is not None else d.orthogonal(); u = (u - d * u.dot(d)).normalized(); u0 = u; w = d.cross(u)
        if i: run += (p - pts[i - 1]).length
        runs.append(run); v += [p + (u * cos(2 * pi * j / n) + w * sin(2 * pi * j / n)) * radii[i] for j in range(n)]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(c - 1) for j in range(n)]; s = k.rnd.random()
    W = lambda j: abs(j - n / 2) / n * .5 / q + s
    uv = [[(runs[i] / q + s, W(j)), (runs[i] / q + s, W(j + 1)), (runs[i + 1] / q + s, W(j + 1)), (runs[i + 1] / q + s, W(j))] for i in range(c - 1) for j in range(n)]
    f += [tuple(range(n)), tuple(range((c - 1) * n, c * n))]; uv += [[(.3 + .1 * cos(j), .3 + .1 * sin(j)) for j in range(n)]] * 2
    k.add(mat, v, f, uv)


# ------------------------------------------------------------------ the toys
def eye(k, E, r):
    k.lathe([(r, -.02), (r * .95, r * .35), (.0005, r * .55)], E, 'dark', 9, False); k.lathe([(r * .30, r * .40), (.0005, r * .66)], E @ T(-r * .3, r * .35, 0), 'fleece', 5, False)


def leg(k, x, y, top, r, mat, hoof='dark', boot=.10):
    k.moving('leg_' + 'abcd'[(x > 0) * 2 + (y > 0)], (x, y, top * .85))
    k.lathe([(r * .92, boot * .8), (r * .95, top * .6), (r * 1.15, top)], T(x, y, 0), mat, 8, False)
    k.lathe([(r * 1.16, -.005), (r * 1.04, boot), (.0005, boot + .01)], T(x, y, 0), hoof, 8, False)


def toy_key(k, h, x, s):
    """Every one of them is wound up in the morning."""
    k.moving('key', h.at(x, 0))
    winding_key(k, Matrix.Translation(h.at(x, 0) - Vector((0, 0, .02))), s)


def cow(k, coat='fleece', spots='tan'):
    k.moving('body', (0, 0, .5))
    B = Hull([(-.58, .20, .52, .92), (-.45, .32, .40, 1.00), (-.1, .37, .34, .98), (.3, .37, .34, .98), (.52, .28, .42, .98), (.62, .16, .55, .90)])
    loft(k, coat, B, [-.58, -.52, -.40, -.2, .05, .3, .45, .56, .62], 14)
    for x, a, rx, ry in ((-.18, .9, .19, .20), (.34, .55, .20, .22), (.10, -1.0, .24, .20), (-.36, -.5, .13, .14)): patch(k, spots, B, x, a, rx, ry, .012, 10)
    for x in (-.36, .38):
        for y in (-.20, .20): leg(k, x, y, .50, .098, coat)
    k.moving('body', (0, 0, .5))
    k.lathe([(.0005, .26), (.10, .29), (.15, .36), (.16, .42)], T(.16, 0, 0), 'pink', 10, False)
    for a in (.8, 2.4, 3.9, 5.5): k.lathe([(.0005, .20), (.026, .21), (.030, .31)], T(.16 + .075 * cos(a), .075 * sin(a), 0), 'pink', 6, False)
    k.moving('head', (-.50, 0, .92))
    H = Hull([(-.18, .16, -.17, .18), (0, .235, -.21, .24), (.17, .22, -.19, .21), (.32, .17, -.17, .08), (.36, .15, -.16, .05)], T(-.68, 0, 1.02, rz=pi - .30, ry=.10))
    loft(k, coat, H, [-.18, -.12, 0, .1, .2, .3, .36], 14); patch(k, spots, H, .02, -.9, .15, .15, .010, 10)
    N = Hull([(.25, .16, -.20, .07), (.32, .21, -.22, .10), (.44, .20, -.21, .08), (.50, .13, -.15, .03)], H.M); loft(k, 'pink', N, [.25, .29, .34, .42, .47, .50], 12)
    for s in (-1, 1):
        k.lathe([(.032, 0), (.028, .012), (.0005, .013)], N.frame(.475, s * 1.05, .0, 2.4) @ flat(.8, 1.2, 1), 'dark', 7, False)
        eye(k, H.frame(.17, s * .95, -.005, .4), .045); q = H.M.to_3x3()
        leaf(k, coat, H.at(-.02, s * .95), q @ Vector((-.15, -s, .10)), q @ Vector((s, 0, 0)), .23, .15, .025, .35)
        p = H.at(-.02, s * .45); tube(k, [p, p + q @ Vector((0, -s * .10, .05)), p + q @ Vector((.02, -s * .15, .13)), p + q @ Vector((.04, -s * .13, .20))], [.038, .034, .024, .008], 'horn', 7)
    k.moving('tail', (.60, 0, .88))
    tube(k, [(.60, 0, .88), (.70, 0, .86), (.74, .02, .70), (.74, .03, .50)], [.028, .024, .020, .018], coat, 6); k.lathe([(.0005, -.14), (.045, -.05), (.03, .02), (.0005, .05)], T(.74, .03, .49), spots, 7, False)
    k.moving('head', (-.50, 0, .92))
    k.lathe([(.075, 0), (.066, .02), (.050, .09), (.0005, .115)], T(-.66, 0, .70), 'brass', 9, False); torus(k, .205, .022, T(-.55, 0, .86, ry=.9), 'leather', 14, 5)
    toy_key(k, B, .18, .34)


def pig(k):
    k.moving('body', (0, 0, .4))
    B = Hull([(-.42, .20, .28, .66), (-.30, .29, .19, .72), (0, .34, .13, .76), (.25, .31, .16, .74), (.42, .18, .30, .64)], q=.95)
    loft(k, 'pink', B, [-.42, -.36, -.22, 0, .18, .32, .42], 14)
    for x in (-.22, .22):
        for y in (-.17, .17): leg(k, x, y, .30, .080, 'pink', 'dark', .07)
    k.moving('head', (-.32, 0, .48))
    H = Hull([(-.15, .17, -.18, .18), (0, .235, -.22, .23), (.15, .20, -.19, .17), (.24, .13, -.15, .08)], T(-.46, 0, .55, rz=pi - .30)); loft(k, 'pink', H, [-.15, -.08, 0, .1, .18, .24], 14)
    X = H.M @ T(.20, 0, -.045, ry=pi / 2); k.lathe([(.10, 0), (.105, .10), (.118, .115), (.115, .14), (.0005, .143)], X, 'pink', 12, False)
    for s in (-1, 1):
        k.lathe([(.024, .135), (.020, .148), (.0005, .149)], X @ T(0, s * .042, 0) @ flat(1.5, 1, 1), 'dark', 7, False)
        eye(k, H.frame(.15, s * .72, -.005, .5), .036); q = H.M.to_3x3()
        leaf(k, 'pink', H.at(-.02, s * .62), q @ Vector((.55, -s * .5, .75)), q @ Vector((s * .75, s * .3, 0)), .20, .18, .025, .45, .12, .10)
    k.moving('tail', (.42, 0, .56))
    tube(k, [(.42 + .11 * t, .05 * cos(t * 7), .56 + .05 * sin(t * 7)) for t in [i / 12 * 1.7 for i in range(13)]], [.022 - .001 * i for i in range(13)], 'pink', 6)
    k.moving('body', (0, 0, .4))
    patch(k, 'mud', B, .14, 1.35, .17, .13, .010, 10); patch(k, 'mud', B, -.20, -1.5, .12, .12, .010, 9)
    toy_key(k, B, .06, .30)


def goat(k, wool='fleece'):
    k.moving('body', (0, 0, .5))
    B = Hull([(-.38, .15, .42, .76), (-.28, .22, .33, .80), (0, .26, .28, .78), (.24, .24, .30, .78), (.38, .13, .44, .74)])
    loft(k, wool, B, [-.38, -.32, -.18, 0, .16, .30, .38], 12)
    for s in (-1, 1):                                                          # a coat that hangs in locks
        for r, (a, z) in enumerate(((1.62, .004), (1.05, .012))):
            for i in range(5): x = -.26 + .13 * i + .05 * r; leaf(k, wool, B.at(x, s * (a - .45), z), B.at(x, s * (a + .25), z + .02) - B.at(x, s * (a - .45), z), (1, 0, 0) if s < 0 else (-1, 0, 0), .23, .17, .022, .02, .10, .20, 4, .8)
    for x in (-.22, .22):
        for y in (-.13, .13): leg(k, x, y, .40, .056, wool, 'dark', .07)
    k.moving('head', (-.26, 0, .66))
    tube(k, [(-.28, 0, .66), (-.42, 0, .84), (-.50, 0, .98)], [.17, .13, .11], wool, 10)
    H = Hull([(-.14, .10, -.10, .13), (0, .14, -.14, .16), (.14, .115, -.13, .10), (.28, .078, -.11, .02), (.32, .055, -.09, 0)], T(-.54, 0, 1.03, rz=pi - .30, ry=.25)); loft(k, wool, H, [-.14, -.08, 0, .1, .2, .28, .32], 12); q = H.M.to_3x3()
    k.lathe([(.0005, -.17), (.030, -.06), (.040, .02)], T(*(H.M @ Vector((.18, 0, -.14)))), 'horn', 6, False)
    for s in (-1, 1):
        eye(k, H.frame(.10, s * .95, -.004, .3), .028)
        leaf(k, wool, H.at(-.04, s * 1.1), q @ Vector((-.1, -s, .05)), q @ Vector((s, 0, 0)), .19, .09, .022, .5)
        c = H.M @ Vector((-.12, -s * .06, .13)); tube(k, [c + q @ Vector((-.13 * cos(t) + .13, -s * .05 * t, .15 * sin(t))) for t in [i * .33 for i in range(9)]], [.036 - .0035 * i for i in range(9)], 'horn', 7)
        k.lathe([(.012, 0), (.0005, .004)], H.frame(.31, s * .9, 0, 1.2), 'dark', 5, False)
    k.moving('tail', (.36, 0, .72))
    leaf(k, wool, (.36, 0, .72), (.6, 0, .8), (0, 1, 0), .15, .10, .025, 0, .1, .15, 4)
    toy_key(k, B, .06, .26)


def export():
    """One file with all three: nodes cow_body, cow_head, cow_leg_a and so on, each turning round its own joint (site/livestock.js)."""
    all_ = Kit(31)
    for f in (cow, pig, goat):
        k = made(f); n = f.__name__ + '_'
        all_.parts += [(n + node, m, v, fs) for node, m, v, fs in k.parts if node != 'shell']; all_.pivots |= {n + a: b for a, b in k.pivots.items() if a != 'shell'}
        print(f.__name__, 'triangles', sum(len(q) - 2 for *_, fs in k.parts for q, _ in fs))
    root = S.to_blender(all_, 'livestock', S.materials('plain'))
    for o in list(root.children):
        if o.type == 'MESH' and not o.data.polygons: S.bpy.data.objects.remove(o)
    S.bpy.ops.export_scene.gltf(filepath=os.path.join(S.ROOT, 'site', 'assets', 'shops', 'livestock.glb'), export_format='GLB', export_yup=True, export_image_format='NONE', export_apply=True)


def made(f, *a):
    k = Kit(31); k.light = True; f(k, *a); return k


if __name__ == '__main__':
    S.bpy.ops.wm.read_factory_settings(use_empty=True)
    if '--export' in sys.argv: export(); sys.exit()
    from robotstore import put
    k = Kit(7); put(k, made(cow), T(-1.3, 0, 0)); put(k, made(pig), T(.25, -.1, 0)); put(k, made(goat), T(1.6, 0, 0))
    root = S.to_blender(k, 'livestock', S.materials('library' if '--grey' not in sys.argv else 'clay')); print('triangles', S.tris(root)); S.stage(False)
    S.shot(sys.argv[sys.argv.index('--sheet') + 1], (.1, 0, .55), -25, 14, 5.6, (1100, 560), 50)
