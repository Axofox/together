"""Things for streets and gardens, built from the shop kit (tools/shops.py): street lights, fences, benches, boxes, name sign and order board.

Run: python3 tools/street.py [--macro --export] [--shots clay|paint] [--only bench,crate]     (same flags as tools/shops.py)
     python3 tools/street.py --sheet /tmp/street.png [clay|paint]                               one picture of all of them
Export: site/assets/shops/<name>.glb and <name>_macro.webp. Their names in the Studio's inventory: STREET in site/world.js.
Front is -y, sizes suit a 1.35 m villager. Lanterns are nodes of their own ('sway...') and swing in the game; 'hook_light...' marks the flame.
"""
import os
import sys
from math import cos, pi, radians, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shops as S
from shops import Kit, T, Vector


def still(k):
    k.moving('shell', (0, 0, 0)); k.pivots['shell'] = Vector()


def bar(k, pts, r, mat='iron', n=6):
    """A bent bar without flanges."""
    for p, q in zip(pts, pts[1:]):
        p, q = Vector(p), Vector(q); M = (q - p).to_track_quat('Z', 'Y').to_matrix().to_4x4(); M.translation = p
        k.cyl(r, (q - p).length + r * .5, M, mat, n)


# ------------------------------------------------------------------ street lights
def light_post(k, h):
    """Stone foot, copper boot, a worn timber post with a copper cap."""
    k.block((.50, .50, .52), T(0, 0, .02))
    k.box((.19, .19, h - .1), T(0, 0, h / 2 + .05), ch=.045)
    k.lathe([(.165, .24), (.165, .50), (.150, .56), (.125, .58)], T(rz=pi / 8), 'softcopper', 8, False)
    k.lathe([(.180, .47), (.186, .50), (.180, .53)], T(rz=pi / 8), 'brass', 8, False)
    k.lathe([(.15, 0), (.165, .03), (.10, .12), (.035, .17), (.05, .21), (.0005, .26)], T(0, 0, h - .03), 'softcopper', 8)


def arm(k, s, h, n, drop=.34):
    """A timber arm with a curved iron brace; the lantern hangs from its end and gets its gas from the pipe on the post."""
    x, z = s * .80, h - .26
    k.box((.98, .115, .13), T(s * .44, 0, z), ch=.03)
    k.lathe([(.075, 0), (.085, .02), (.085, .07), (.03, .10)], T(s * .90, 0, z, ry=s * pi / 2), 'brass', 6)
    bar(k, [(s * .08, 0, z - .62), (s * .13, 0, z - .40), (s * .27, 0, z - .20), (s * .50, 0, z - .06)], .026)
    k.plain((.022, .022, .20), T(x, 0, z - .13), 'iron')
    k.moving('sway' + n, (x, 0, z - .18))
    S.hang_lantern(k, T(x, 0, z - .18) @ S.Matrix.Scale(.80, 4))
    still(k)
    k.hook('light' + n, (x, 0, z - .18 - .52 * .80))


def gas(k, h):
    """The gas comes up a copper pipe on the back, through a little valve wheel and a gauge."""
    y = .155
    k.pipe([(0, y + .10, .12), (0, y, .70), (0, y, h - .26), (0, .04, h - .26)], .034, 'copper', 7)
    k.lathe([(.05, -.05), (.07, 0), (.05, .05)], T(0, y, 1.18), 'brass', 7)
    k.lathe([(.030, 0), (.030, .135)], T(0, y, 1.18, rx=-pi / 2), 'brass', 6)
    k.lathe([(.062, 0), (.095, 0), (.095, .03), (.062, .03), (.062, 0)], T(0, y + .10, 1.18, rx=-pi / 2), 'iron', 10, False)
    k.plain((.15, .02, .022), T(0, y + .115, 1.18), 'iron')
    k.lathe([(.0005, 0), (.085, 0), (.090, .04), (.070, .055), (.0005, .055)], T(0, y + .02, 1.52, rx=-pi / 2), 'brass', 10, False)
    k.lathe([(.066, .046), (.066, .058), (.0005, .060)], T(0, y + .02, 1.52, rx=-pi / 2), 'plaster', 10, False)
    k.plain((.012, .016, .055), T(.012, y + .080, 1.535, ry=.6), 'dark')


def street_light(k):
    light_post(k, 3.0); arm(k, 1, 3.0, ''); gas(k, 3.0)
    k.tuft(-.30, -.16, 0, .30, 6, 'grass'); k.tuft(.22, .32, 0, .26, 5, 'broad')


def street_light_double(k):
    light_post(k, 3.25); arm(k, 1, 3.25, ''); arm(k, -1, 3.25, '_b'); gas(k, 3.25)
    k.tuft(-.32, .20, 0, .30, 6, 'grass'); k.tuft(.30, -.20, 0, .26, 5, 'broad')


def path_light(k):
    """Knee high, for garden paths: the lantern stands on a short post."""
    k.block((.42, .42, .34), T(0, 0, .03))
    k.box((.17, .17, .62), T(0, 0, .36), ch=.04)
    k.lathe([(.10, 0), (.15, .03), (.15, .07), (.09, .09)], T(0, 0, .62), 'softcopper', 8)
    S.hang_lantern(k, T(0, 0, 1.27) @ S.Matrix.Scale(.72, 4))
    k.hook('light', (0, 0, 1.27 - .52 * .72))
    k.tuft(-.24, -.12, 0, .24, 6, 'grass')


# ------------------------------------------------------------------ fences: 2 m, set end to end like the rail fence
def posts(k, L, a=1.0):
    for s, w, h in ((-1, .18, a), (1, .155, a - .04)):          # the left post is thicker and swallows the right one of the next piece
        k.box((w, w, h + .30), T(s * L / 2, 0, h / 2 - .15), ch=.035)
        k.lathe([(w * .60, 0), (w * .60, .03), (w * .16, .10), (.0005, .105)], T(s * L / 2, 0, h - .012, rz=pi / 4), 'timber', 8)


def picket(k, M, w, h):
    """One painted board with a round-shouldered point."""
    p = [(-.5, 0), (.5, 0), (.5, h / w - .62), (.36, h / w - .34), (0, h / w), (-.36, h / w - .34), (-.5, h / w - .62)]
    k.prism([(x * w, z * w) for x, z in p], .036, M, 'paint', 'up')


def pickets(k, M, L, n, w=.15):
    r = k.rnd
    for z in (.26, .62): k.box((L, .055, .095), M @ T(0, .012, z), 'timber', .018, .004)
    for i in range(n):
        x = (i - (n - 1) / 2) * L / n
        picket(k, M @ T(x, -.052, .09, ry=r.uniform(-.022, .022)), w * r.uniform(.94, 1.04), .80 + r.uniform(-.025, .025))
        for z in (.26, .62): k.lathe([(.016, 0), (.012, .016), (.0005, .020)], M @ T(x, -.042, z, rx=pi / 2), 'iron', 5, False)


def picket_fence(k):
    posts(k, 2.0); pickets(k, T(), 1.86, 8)


def picket_gate(k):
    L = 1.5
    posts(k, L, 1.22)
    M = T(-L / 2 + .10, -.09, 0, rz=-1.15) @ T((L - .26) / 2, 0, .02)
    pickets(k, M, L - .28, 5, .16)
    w = L - .30
    k.beam(M @ Vector((-w / 2 + .05, .045, .28)), M @ Vector((w / 2 - .05, .045, .60)), .085, .04, 'timber', .012, M.to_3x3() @ Vector((0, 1, 0)))
    for z in (.26, .62):
        k.box((.30, .02, .05), M @ T(-w / 2 + .10, -.066, z + .0), 'iron', .007)
        k.cyl(.026, .12, M @ T(-w / 2 - .035, -.056, z - .06), 'iron', 7)


def wall_body(k):
    """Two metres of field stone, cut flat at both ends: the stones run on into the next piece without a gap."""
    side = [(.16, -.35), (.13, .49), (.11, .54), (.06, .56)]
    ring = [(-y, z) for y, z in side] + [(y, z) for y, z in side[::-1]]
    up = [z / 2 for _, z in side[:3]] + [.31]; up += up[::-1]
    n = len(ring)
    verts = [(x, y, z) for x in (-1, 1) for y, z in ring]
    faces, uvs = [], []
    for i in range(n - 1):
        faces.append((i, n + i, n + i + 1, i + 1))
        v, w = (up[i], up[i + 1]) if i != 3 else (.31, .37)
        uvs.append([(-.5, v), (.5, v), (.5, w), (-.5, w)])
    faces += [tuple(range(n)), tuple(range(n, 2 * n))]
    uvs += [[(y / 2, z / 2) for y, z in ring]] * 2
    k.add('stone', verts, faces, uvs)


def cover_stones(k, widths, x):
    r = k.rnd
    for w in widths:
        k.box((w - .015, .36, .11), T(x + w / 2, 0, .605, rz=r.uniform(-.03, .03), ry=r.uniform(-.015, .015)), 'block', .035, .010); x += w


def pillar(k, x):
    k.block((.46, .46, .56), T(x, 0, .10)); k.block((.42, .42, .46), T(x, 0, .64)); k.block((.42, .42, .20), T(x, 0, .94)); k.box((.54, .54, .12), T(x, 0, 1.065), 'block', .04, .010)


def stone_wall(k):
    """Low field stone wall with flat cover stones. This piece starts a row: its pillar stands on the left."""
    wall_body(k); cover_stones(k, (.44, .52, .40, .44), -.80); pillar(k, -1)
    k.tuft(-.55, -.24, 0, .28, 6, 'grass'); k.tuft(.62, -.25, 0, .30, 6, 'broad'); k.tuft(.15, .26, 0, .28, 6, 'grass')
    k.flower(-.40, -.27, 0, .28, .06)


def stone_wall_middle(k):
    """No pillar: as many as you like between the two ends."""
    wall_body(k); cover_stones(k, (.42, .54, .46, .58), -1)
    k.tuft(-.30, -.25, 0, .27, 6, 'grass'); k.tuft(.45, .26, 0, .30, 6, 'broad')


def stone_wall_right(k):
    """Ends a row: its pillar stands on the right."""
    wall_body(k); cover_stones(k, (.50, .40, .46, .44), -1); pillar(k, 1)
    k.tuft(.52, -.25, 0, .30, 6, 'broad'); k.tuft(-.45, -.24, 0, .26, 6, 'grass'); k.tuft(.10, .26, 0, .28, 6, 'grass')
    k.flower(.36, -.27, 0, .27, .06)


# ------------------------------------------------------------------ benches, seat 42 cm high
def bench(k):
    """Two thick planks on two splayed trestles, held by a wedged stretcher."""
    for y, w in ((-.125, .235), (.125, .225)): k.box((1.90, w, .075), T(0, y, .40, rx=k.rnd.uniform(-.015, .015)), 'boards', .028, .007)
    for s in (-1, 1):
        k.box((.12, .50, .10), T(s * .68, 0, .325), ch=.025)
        for t in (-1, 1): k.beam((s * .68, t * .13, .32), (s * .78, t * .28, -.30), .10, .10, out=(1, 0, 0))
    k.box((1.62, .065, .10), T(0, 0, .205), ch=.02)
    for s in (-1, 1): k.box((.08, .30, .10), T(s * .70, 0, .205), ch=.02)


def park_bench(k):
    """With a back in teal paint. The joke: a warm steam pipe runs under the seat."""
    for i in range(3): k.box((1.84, .145, .06), T(0, -.20 + i * .165, .42 + (.012 if i == 0 else 0)), 'boards', .022, .006)
    lean = .20
    for s in (-1, 1):
        x = s * .80
        k.box((.10, .10, .72), T(x, -.24, .26), ch=.025)                                     # front leg up to the arm rest
        k.beam((x, .19, -.10), (x, .20, .42), .10, .11, out=(0, -1, 0)); k.beam((x, .20, .38), (x, .20 + .62 * sin(lean), .38 + .62 * cos(lean)), .10, .10, out=(0, -1, 0))
        k.box((.085, .46, .09), T(x, -.01, .350), ch=.02)
        k.box((.13, .60, .06), T(x, -.05, .645, rx=.04), 'boards', .022)
        k.lathe([(.06, 0), (.06, .02), (.022, .06), (.034, .09), (.0005, .115)], T(x, .20 + .61 * sin(lean), .37 + .61 * cos(lean), rx=-lean), 'brass', 7, False)
    B = T(0, .20, .40, rx=-lean)
    for z in (.20, .38, .555 - .01): k.box((1.80, .045, .135), B @ T(0, -.072, z), 'paint', .018, .005)
    k.pipe([(-.55, .02, -.10), (-.55, .02, .20), (.55, .02, .20), (.55, .02, -.10)], .045, 'copper', 8)
    for x in (-.55, .55): k.lathe([(.10, 0), (.10, .035), (.05, .055)], T(x, .02, -.005), 'brass', 8, False)
    k.lathe([(.0005, 0), (.075, 0), (.080, .045), (.062, .058), (.0005, .058)], T(0, -.01, .20, rx=pi / 2), 'brass', 10, False)
    k.lathe([(.058, .048), (.058, .061), (.0005, .063)], T(0, -.01, .20, rx=pi / 2), 'plaster', 10, False)
    k.plain((.011, .014, .048), T(-.010, -.074, .212, ry=-.7), 'dark')


def log_bench(k):
    """Half a trunk, flat side up, on two field stones."""
    R, L, n = .235, 1.75, 7
    arc = [(-R * cos(pi * i / n), -R * .92 * sin(pi * i / n)) for i in range(n + 1)]
    k.prism([(x, z) for x, z in arc][::-1], L, T(-L / 2, 0, .42, rz=-pi / 2), 'timber')
    k.box((L - .03, R * 2 - .035, .05), T(0, 0, .425), 'boards', .02, .008)
    for s in (-1, 1):
        v = [(s * (L / 2 + .012), y * .86, .415 + z * .86) for y, z in arc]
        k.add('endgrain', v, [tuple(range(n + 1))], [[(0, 0)] * (n + 1)])
        k.block((.30, .44, .36), T(s * .52, 0, .10))
    k.tuft(-.80, -.22, 0, .26, 6, 'grass'); k.tuft(.74, .24, 0, .28, 6, 'broad')


# ------------------------------------------------------------------ boxes
def box_frame(k, M, w, d, h, brace=True):
    """A shipping crate: board sides, a frame of battens, one brace per side, a lid."""
    k.box((w - .07, d - .07, h - .06), M @ T(0, 0, h / 2), 'boards', .012, .003)
    t = .085
    for W, L in ((T(0, -d / 2), w), (T(w / 2, 0, rz=pi / 2), d), (T(0, d / 2, rz=pi), w), (T(-w / 2, 0, rz=-pi / 2), d)):
        X = M @ W
        for z in (.055, h - .055): k.box((L - .004, .06, t + .02), X @ T(0, .014, z), 'timber', .016, .004)
        k.box((t, .055, h - .10), X @ T(-L / 2 + .035, .018, h / 2), 'timber', .014, .003)
        if brace:
            a, b = X @ Vector((-L / 2 + .09, .018, .12)), X @ Vector((L / 2 - .06, .018, h - .12))
            k.beam(a, b, .075, .035, 'timber', .010, X.to_3x3() @ Vector((0, -1, 0)))
    n = 4
    for i in range(n): k.box((w - .02, d / n - .012, .04), M @ T(0, (i - (n - 1) / 2) * d / n, h + .008), 'boards', .012, .004)


def sunk(k, M, w, d):
    """A foot under the ground: it closes the gap on a slope."""
    k.plain((w - .06, d - .06, .36), M @ T(0, 0, -.14), 'timber')


def crate(k):
    box_frame(k, T(), .84, .84, .78); sunk(k, T(), .84, .84)
    for x in (-.30, .30):
        for y in (-.31, .31): k.lathe([(.018, 0), (.014, .018), (.0005, .022)], T(x, y, .796), 'iron', 5, False)


def apple_crate(k):
    w, d, h = .84, .56, .36
    k.box((w - .04, d - .04, .04), T(0, 0, .05), 'boards', .01); sunk(k, T(), w, d)
    k.box((w - .07, d - .07, .16), T(0, 0, .13), 'dark', .01)
    for z in (.095, .235, .35):
        for s in (-1, 1):
            k.box((w, .032, .105), T(0, s * d / 2, z), 'boards', .010, .004); k.box((.032, d - .04, .105), T(s * w / 2 - s * .014, 0, z), 'boards', .010, .004)
    for sx in (-1, 1):
        for sy in (-1, 1): k.box((.06, .06, h + .04), T(sx * (w / 2 - .036), sy * (d / 2 - .036), h / 2 + .04), 'timber', .012)
    r = k.rnd
    spots = [(x * .128 + (y % 2) * .06 - .35, y * .125 - .19, .275) for y in range(4) for x in range(6) if x in (0, 5) or y in (0, 3)] + [(x * .135 - .20, y * .13 - .13, .365) for y in range(3) for x in range(4)] + [(-.06, .0, .44), (.09, .03, .435)]
    for x, y, z in spots:
        a = r.uniform(.072, .082); M = T(x + r.uniform(-.012, .012), y + r.uniform(-.012, .012), z + r.uniform(-.012, .012), rx=r.uniform(-.6, .6), ry=r.uniform(-.6, .6))
        k.lathe([(.0005, -a * .85), (a * .85, -a * .45), (a * .95, a * .35), (.0005, a * .72)], M, 'apple', 8, False)
        if z > .3 and r.random() < .6: k.plain((.010, .010, .05), M @ T(0, 0, a * .80), 'timber')
    for x, y, z in ((-.14, -.09, .455), (.17, .08, .45)): k.tuft(x, y, z, .11, 2, 'broad')


def crate_stack(k):
    box_frame(k, T(-.44, 0, 0, rz=.05), .82, .80, .74); sunk(k, T(-.44, 0, 0, rz=.05), .82, .80)
    box_frame(k, T(.46, .04, 0, rz=-.09), .78, .78, .66); sunk(k, T(.46, .04, 0, rz=-.09), .78, .78)
    box_frame(k, T(-.36, .02, .762, rz=.30), .62, .60, .52)
    M = T(.46, -.02, .682, rz=.25)                                                             # a coil of rope on the low one
    for i, (r, z) in enumerate(((.20, .03), (.205, .085), (.19, .14))): k.lathe([(r - .035, z - .028), (r + .02, z - .034), (r + .035, z), (r + .02, z + .034), (r - .035, z + .028)], M, 'rope', 12, False)


def chest(k):
    """A traveller's chest: round lid, iron straps, copper corners and a brass lock with a pressure gauge."""
    w, d, h, R = 1.0, .60, .42, .30
    for s in (-1, 1):
        for t in (-1, 1): k.box((.12, .12, .42), T(s * (w / 2 - .07), t * (d / 2 - .07), -.12), 'timber', .02)
    k.box((w, d, h - .06), T(0, 0, .06 + (h - .06) / 2), 'boards', .02, .004)
    k.box((w + .035, d + .035, .07), T(0, 0, .105), 'timber', .016, .004); k.box((w + .035, d + .035, .06), T(0, 0, h - .015), 'timber', .016, .004)
    n = 8
    lid = lambda r, a=.70: [(-r * cos(pi * i / n), h + .02 + r * a * sin(pi * i / n)) for i in range(n + 1)]
    k.prism(lid(R)[::-1], w, T(-w / 2, 0, 0, rz=-pi / 2), 'boards')
    for x in (-.33, .33):                                                                       # straps go round lid and body
        o, i = lid(R + .022, .72), lid(R - .02, .70)
        k.prism((o + i[::-1])[::-1], .075, T(x - .0375, 0, 0, rz=-pi / 2), 'iron')
        for s in (-1, 1): k.box((.075, .02, h - .02), T(x, s * (d / 2 + .018), h / 2 + .03), 'iron', .006)
    for s in (-1, 1):
        o = lid(R + .012, .71); i = lid(R - .07, .60)
        k.prism((o + i[::-1])[::-1], .05, T(s * (w / 2 + .004) - .025, 0, 0, rz=-pi / 2), 'timber')
        for t in (-1, 1): k.box((.12, .12, .13), T(s * (w / 2 - .040), t * (d / 2 - .040), .145), 'softcopper', .02)
        bar(k, [(s * (w / 2 + .01), -.11, .30), (s * (w / 2 + .06), -.09, .27), (s * (w / 2 + .06), .09, .27), (s * (w / 2 + .01), .11, .30)], .016)
    k.box((.19, .035, .21), T(0, -d / 2 - .018, h - .02), 'brass', .012)
    k.lathe([(.0005, 0), (.070, 0), (.074, .036), (.057, .048), (.0005, .048)], T(0, -d / 2 - .024, h + .005, rx=pi / 2), 'copper', 10, False)
    k.lathe([(.053, .038), (.053, .051), (.0005, .053)], T(0, -d / 2 - .024, h + .005, rx=pi / 2), 'plaster', 10, False)
    k.plain((.010, .014, .045), T(.008, -d / 2 - .078, h + .016, ry=.6), 'dark')
    k.lathe([(.018, 0), (.018, .012), (.0005, .013)], T(0, -d / 2 - .028, h - .092, rx=pi / 2), 'dark', 6, False)


# ------------------------------------------------------------------ name sign, in front of every home and garden
def name_sign(k):
    """Teal planks between two posts under a small board roof, a brass gear on the ridge. The game writes the owner's name on
    both sides (site/namesign.js): keep the planks at 1.20 x .51 around z .90 and .035 in front of and behind the middle."""
    for s in (-1, 1):
        k.block((.30, .30, .26), T(s * .68, 0, .02))
        k.box((.13, .13, 1.30), T(s * .68, 0, .60), ch=.035)
        k.beam((s * .68, 0, 1.02), (s * .46, 0, 1.235), .07, .07, out=(0, -1, 0))
        for t in (-1, 1): k.lathe([(.034, 0), (.034, .012), (.016, .026), (.0005, .028)], T(s * .68, t * .054, .90, rx=-t * pi / 2), 'brass', 6, False)
    for i in range(3): k.box((1.27, .07, .165), T(0, 0, .90 + (i - 1) * .172, rz=pi * (i % 2)), 'paint', .014, .002)
    k.box((1.50, .11, .14), T(0, 0, 1.272), ch=.022)
    for t in (-1, 1): k.box((1.72, .27, .045), T(0, t * .105, 1.315, rx=-t * .52), 'boards', .014, .006)
    k.cyl(.034, 1.76, T(-.88, 0, 1.385, ry=pi / 2), 'softcopper', 7)
    for s in (-1, 1): k.lathe([(.034, 0), (.055, .015), (.055, .045), (.02, .07), (.0005, .075)], T(s * .87, 0, 1.385, ry=s * pi / 2), 'brass', 7)
    k.moving('gear', (0, 0, 1.47))
    k.gear(.155, 8, .06, T(0, -.03, 1.47), 'brass')
    k.cyl(.045, .10, T(0, .05, 1.47, rx=pi / 2), 'softcopper', 7)
    still(k)
    k.tuft(-.86, -.14, 0, .28, 6, 'grass'); k.tuft(.56, -.20, 0, .26, 6, 'broad'); k.tuft(.86, .16, 0, .24, 5, 'grass'); k.flower(-.52, -.18, 0, .24, .06)


# ------------------------------------------------------------------ the stand for special finds, in front of a home
def find_stand(k):
    """Two steps of old boards between carved cheeks, for the six special things (tools/treasures.py).
    The game puts them down (site/finds.js): keep the steps' tops at z .44 (y -.19) and z .80 (y .15)."""
    for s in (-1, 1):
        k.block((.24, .72, .16), T(s * .84, -.02, .03))
        k.box((.10, .30, .74), T(s * .84, .15, .43), ch=.03)
        k.box((.10, .34, .38), T(s * .84, -.18, .25), ch=.03)
        ball = [(.0005, 0), (.045, .012), (.055, .05), (.035, .085), (.0005, .095)]
        k.lathe(ball, T(s * .84, .15, .785), 'brass', 9, False)
    k.box((1.74, .36, .055), T(0, -.19, .4125), 'boards', .016, .003)
    k.box((1.74, .34, .055), T(0, .15, .7725), 'boards', .016, .003)
    k.box((1.60, .05, .26), T(0, -.33, .255), 'paint', .014, .002)                          # teal fronts under the steps
    k.box((1.60, .05, .27), T(0, .015, .61), 'paint', .014, .002)
    for x in (-.55, .55): k.lathe([(.034, 0), (.034, .012), (.016, .026), (.0005, .028)], T(x, -.355, .255, rx=pi / 2), 'brass', 6, False)
    k.moving('gear', (0, -.36, .255))
    k.gear(.115, 8, .045, T(0, -.395, .255), 'brass')
    still(k)
    k.tuft(-.98, -.22, 0, .26, 6, 'grass'); k.tuft(.96, .10, 0, .26, 6, 'broad'); k.flower(-.94, .16, 0, .22, .055)


# ------------------------------------------------------------------ mailbox, left of the path in front of every home
def mailbox(k):
    """A small copper boiler on a crooked post, its round door is the letter box. The flag is a node of its own ('flag') and goes up when
    a letter waits (site/letters.js). Keep its foot at the middle and nothing further out than .40: people walk past it."""
    k.block((.30, .30, .26), T(0, 0, .02))
    k.box((.13, .13, .82), T(0, 0, .42), ch=.035)
    k.beam((0, -.04, .50), (0, -.23, .77), .06, .06, out=(1, 0, 0))                          # carries the shelf
    k.box((.42, .60, .055), T(0, -.03, .815), 'boards', .016, .003)
    for y in (-.20, .14): k.box((.30, .07, .07), T(0, y, .865), 'timber', .014)               # two saddles for the kettle
    k.lathe([(.0005, 0), (.10, .012), (.165, .05), (.178, .09), (.178, .44), (.165, .48), (.10, .515), (.0005, .53)], T(0, .245, 1.045, rx=pi / 2), 'softcopper', 14)
    for y in (.13, -.17): k.lathe([(.176, 0), (.190, .006), (.190, .034), (.176, .04)], T(0, y + .02, 1.045, rx=pi / 2), 'brass', 14, False)
    k.lathe([(.0005, 0), (.128, 0), (.132, .022), (.116, .034), (.0005, .038)], T(0, -.262, 1.045, rx=pi / 2), 'paint', 14, False)      # the teal door
    k.box((.150, .022, .030), T(0, -.300, 1.085), 'brass', .006)                             # the slot and a round knob
    k.lathe([(.012, 0), (.012, .018), (.026, .026), (.022, .046), (.0005, .052)], T(0, -.294, .990, rx=pi / 2), 'brass', 8, False)
    k.lathe([(.040, 0), (.040, .13), (.058, .15), (.058, .165), (.030, .19), (.0005, .195)], T(0, .12, 1.195), 'softcopper', 9)          # a chimney no bigger than a cup
    k.moving('flag', (.198, .03, 1.045))
    k.lathe([(.030, 0), (.030, .046), (.0005, .052)], T(.160, .03, 1.045, ry=pi / 2), 'brass', 8, False)
    k.box((.020, .030, .34), T(.206, .03, 1.195), 'brass', .005)
    k.box((.022, .19, .115), T(.206, -.055, 1.315), 'berry', .008)
    still(k)
    k.tuft(-.24, -.10, 0, .24, 6, 'grass'); k.tuft(.22, .14, 0, .22, 5, 'broad')


# ------------------------------------------------------------------ watering can, in the hand of whoever helps in a friend's garden
def watering_can(k):
    """Copper, a hand high. It hangs from the zero point (the grip), the spout looks to -y."""
    k.lathe([(.0005, -.235), (.098, -.235), (.104, -.225), (.090, -.09), (.082, -.075), (.0005, -.070)], T(), 'softcopper', 12)
    k.lathe([(.100, -.215), (.110, -.21), (.106, -.19), (.098, -.185)], T(), 'brass', 12, False)
    bar(k, [(0, .075, -.10), (0, .055, -.02), (0, 0, 0), (0, -.050, -.03), (0, -.070, -.085)], .011, 'brass')
    bar(k, [(0, -.090, -.19), (0, -.170, -.135), (0, -.235, -.055)], .017, 'softcopper', 7)
    k.lathe([(.017, 0), (.045, .040), (.045, .050), (.0005, .056)], T(0, -.225, -.066, rx=radians(52)), 'brass', 10, False)


# ------------------------------------------------------------------ order board, on the arrival square
def order_board(k):
    """A notice board with today's three orders: oak frame, boards, a small tiled-over roof, and a brass bell that a cog rings.
    The game draws the three notes (site/orders.js): keep the boards' front at y -.045 and the pins at x -.62, 0, .62."""
    for s in (-1, 1):
        k.block((.36, .36, .30), T(s * 1.12, 0, .06))
        k.box((.17, .17, 1.98), T(s * 1.12, 0, 1.12), ch=.04)
        k.beam((s * 1.12, 0, 1.70), (s * .78, 0, 2.02), .09, .09, out=(0, -1, 0))
        k.beam((s * 1.12, -.05, .34), (s * 1.12, -.36, .62), .07, .07, out=(1, 0, 0))          # carries the ledge
    for i in range(6): k.box((2.06, .06, .186), T(0, -.015, .74 + i * .182, rz=pi * (i % 2)), 'boards', .014, .003)
    for z in (.615, 1.745): k.box((2.10, .13, .11), T(0, -.02, z), ch=.026)
    k.box((2.34, .34, .06), T(0, -.24, .64), 'boards', .016, .006)                            # the ledge for what you bring
    for x in (-.62, 0, .62): k.lathe([(.012, 0), (.012, .035), (.036, .045), (.030, .066), (.0005, .074)], T(x, -.036, 1.575, rx=pi / 2), 'brass', 8, False)
    k.box((2.62, .15, .14), T(0, 0, 2.06), ch=.028)                                           # beam, roof, ridge pipe
    for t in (-1, 1):
        for i in range(2): k.box((2.86, .235, .05), T(0, t * (.105 + i * .185), 2.245 - i * .105, rx=-t * .50), 'boards', .015, .007)
    for s in (-1, 1): k.prism([(-.34, 2.09), (.34, 2.09), (0, 2.278)], .08, T(s * 1.12 - .04, 0, 0, rz=pi / 2), 'timber')
    k.cyl(.042, 2.90, T(-1.45, 0, 2.285, ry=pi / 2), 'softcopper', 8)
    for s in (-1, 1): k.lathe([(.042, 0), (.068, .018), (.068, .055), (.025, .085), (.0005, .092)], T(s * 1.44, 0, 2.285, ry=s * pi / 2), 'brass', 8)
    # the bell hangs from an iron arm on the right post, a cog on the ridge pulls it
    bar(k, [(1.18, 0, 1.94), (1.42, 0, 1.97), (1.60, 0, 1.90)], .024)
    bar(k, [(1.19, 0, 1.68), (1.38, 0, 1.80), (1.46, 0, 1.96)], .018)
    k.moving('bell', (1.585, 0, 1.885))
    k.lathe([(.0005, 1.89), (.030, 1.885), (.034, 1.83), (.085, 1.79), (.105, 1.70), (.118, 1.62), (.158, 1.565), (.150, 1.545), (.105, 1.60), (.0005, 1.62)][::-1], T(1.585, 0, 0), 'brass', 14, False)
    k.lathe([(.0005, 1.49), (.034, 1.505), (.040, 1.53), (.020, 1.56), (.014, 1.635), (.0005, 1.64)], T(1.585, 0, 0), 'iron', 7, False)
    still(k)
    k.moving('gear', (.74, 0, 2.43))
    k.gear(.20, 9, .07, T(.74, -.035, 2.43), 'brass')
    k.cyl(.05, .13, T(.74, .065, 2.43, rx=pi / 2), 'softcopper', 8)
    still(k)


THINGS = {'streetlight': street_light, 'streetlight2': street_light_double, 'pathlight': path_light,
          'picket': picket_fence, 'picketgate': picket_gate, 'stonewall': stone_wall,
          'bench': bench, 'parkbench': park_bench, 'logbench': log_bench,
          'crate': crate, 'applecrate': apple_crate, 'cratestack': crate_stack, 'chest': chest,
          'stonewallmid': stone_wall_middle, 'stonewallright': stone_wall_right, 'namesign': name_sign, 'orderboard': order_board, 'findstand': find_stand, 'mailbox': mailbox, 'wateringcan': watering_can}
BUILD = {name: S.solo(200 + i, make) for i, (name, make) in enumerate(THINGS.items())}
TALL = ('streetlight', 'streetlight2')
HALF = ('orderboard',)
VIEWS = {'hero': (-30, 16, 4.4), 'back': (150, 18, 4.4), 'side': (80, 12, 4.4), 'top': (-25, 58, 4.4)}


def sheet(path, mode, turn=0, size=(1600, 900)):
    """Everything on one lawn, from the front (turn 0) or from behind (turn 180)."""
    bpy = S.bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    order = (('stonewall', -5.2, 3.0), ('picket', -2.6, 3.0), ('picketgate', -.75, 3.0), ('streetlight', 1.3, 2.4), ('streetlight2', 4.3, 2.4),
             ('bench', -4.6, .5), ('parkbench', -2.0, .5), ('logbench', .5, .5), ('pathlight', 2.3, .4),
             ('crate', -4.9, -1.7), ('applecrate', -3.4, -1.8), ('chest', -1.5, -1.8), ('cratestack', 3.6, -.9))
    for name, x, y in order:
        k = BUILD[name](); S.settle(k)
        root = S.to_blender(k, name, S.materials('clay' if mode == 'clay' else 'library')); root.location = (x, y, 0); root.rotation_euler.z = radians(turn)
    S.stage(mode == 'clay', [((2.1, 2.3, 2.0), 20), ((5.1, 2.3, 2.2), 20), ((3.5, 2.3, 2.2), 20)])
    S.shot(path, (-.5, .9, .8), -12, 22, 15.4, size, 46)


if __name__ == '__main__':
    if '--sheet' in sys.argv:
        i = sys.argv.index('--sheet'); rest = sys.argv[i + 2:]
        sheet(sys.argv[i + 1], 'clay' if 'clay' in rest else 'paint', turn=180 if 'back' in rest else 0)
    else:
        S.main(BUILD, ','.join(BUILD), {}, VIEWS, {**{n: (0, 0, .5) for n in BUILD}, **{n: (0, 0, 1.6) for n in TALL}, **{n: (0, 0, 1.25) for n in HALF}}, small=tuple(BUILD))
