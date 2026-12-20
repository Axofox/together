"""Together water kit (v5, 2026-12-20): river and lake tiles on the 4 m road grid, plus fish and lily pads.

Pure Python (no Blender needed). One source for the game and for Blender:
  python3 tools/water_kit.py            -> site/assets/water/water_kit.json
In Blender: exec this file, then blender_build(build_piece(kind, variant), name, location, rotation).

Every tile is a full 4 x 4 m patch of ground with the water dug into it (real banks and a bed),
a flat water surface and decoration. Heights are relative to the terrain: the game drapes the tile
over the terrain and hides the terrain under water tiles. Dry ground in a tile takes the terrain's
own colour (weight `gb`), so the tile edge disappears.

River pieces (rotation 0, connectors N E S W, like the road kit):
  straight N S   end S (a spring pool)   tee N E S   cross N E S W   curve_s S W   curve_l (2 x 2)
  mouth          river from N into a lake on the S half
Lake pieces: the lake lives on grid CORNERS (dual grid). Each tile looks at its 4 corners:
  one (SW wet)  edge (SW SE)  diag (SW NE)  three (all but NE)  full
Rules that make joins seamless (same as the road kit):
- a river end meets the middle of a tile edge; a lake shore crosses a tile edge at its middle
- every edge has one of four cross-sections: dry, river, lake (wet to dry), full water
- all wobble and noise fade to nothing on every grid line; no decoration within 0.45 m of an edge
Rules: style/STYLE.md, section Water.
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from road_kit import lin, mix, ss, rock_tris, tuft_tris  # noqa: E402  (same rocks and tufts as the roads)

TILE = 4.0
G = 1 / 3          # surface grid (m)
RW = 1.0           # river: half width of the water (m)
B = 0.6            # bank width, from the grass down to the waterline (m)
WL = -0.32         # water surface, relative to the terrain (m)
FADE = 0.9
VARIANTS = 3
MARGIN = 0.45      # no decoration this close to a tile edge
LK = 1.33          # lake field to metres (slope 1 at the shore on tile edges)

COL = dict(earth='#8b6c47', mud='#6f5537', sand_wet='#a8916a', bed='#97875f', bed_deep='#56624c',
           reed='#86a548', reed_dark='#5f7c36', cattail='#6e4426', weed='#4f8a4a', weed_dark='#3c6d3e',
           pad='#6fa53f', pad_dark='#4f8a35', pink='#f0a7c3', white='#f4f1e6', yolk='#f3c64a')


def border_fade(u, v):
    fu = ss(min(u % TILE, TILE - u % TILE) / FADE)
    fv = ss(min(v % TILE, TILE - v % TILE) / FADE)
    return fu * fv


def smin(a, b, k=0.3):
    h = max(k - abs(a - b), 0) / k
    return min(a, b) - h * h * k * 0.25


def smax(a, b, k=0.3):
    return -smin(-a, -b, k)


def seg(u, v, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((u - ax) * vx + (v - ay) * vy) / (vx * vx + vy * vy)))
    return math.hypot(u - ax - vx * t, v - ay - vy * t)


# ---- river: distance to the centre line (like the road kit)
RIVER = {
    'straight': (lambda u, v: abs(u - 2), 1),
    'end': (lambda u, v: min(seg(u, v, 2, 0, 2, 1.9), max(0, math.hypot(u - 2, v - 1.95) - 0.2)), 1),
    'tee': (lambda u, v: smin(abs(u - 2), seg(u, v, 2, 2, 4, 2)), 1),
    'cross': (lambda u, v: smin(abs(u - 2), abs(v - 2)), 1),
    'curve_s': (lambda u, v: abs(math.hypot(u, v) - 2), 1),
    'curve_l': (lambda u, v: abs(math.hypot(u, v) - 6), 2),
}
CONNECT = {'straight': 'NS', 'end': 'S', 'tee': 'NES', 'cross': 'NESW', 'curve_s': 'SW', 'mouth': 'N'}
# corners SW SE NE NW as bits 1 2 4 8
LAKE = {'one': 0b0001, 'edge': 0b0011, 'diag': 0b0101, 'three': 0b1011, 'full': 0b1111}
MOUTH_MASK = 0b0011
KINDS = list(RIVER) + ['mouth'] + list(LAKE)


def lake_f(u, v, mask, diag):
    """-1 dry, +1 wet; smooth-step blend of the 4 corners, so edges only depend on their own 2 corners."""
    c = [1 if mask >> i & 1 else -1 for i in range(4)]
    a, b = ss(u / TILE), ss(v / TILE)
    f = (c[0] * (1 - a) + c[1] * a) * (1 - b) + (c[3] * (1 - a) + c[2] * a) * b
    if diag:                                         # two separate water corners, dry in the middle
        f -= 0.7 * (math.sin(math.pi * u / TILE) * math.sin(math.pi * v / TILE)) ** 2
    return f


def wobble(u, v, ph):
    return (.28 * math.sin(.6 * v + .7 * math.sin(.33 * u + ph) + 1.3 + ph) + .12 * math.sin(1.4 * v + .4 * u + 2.1 + ph),
            .28 * math.sin(.6 * u + .7 * math.sin(.27 * v + ph) + .4 + ph) + .12 * math.sin(1.3 * u + .5 * v + .9 + ph))


def noise(u, v, ph):
    return .5 * (math.sin(1.7 * u + .3 + ph) * math.cos(1.3 * v + 1.1 + ph) + .6 * math.sin(3.1 * u + 2.0 * v + ph))


def water_s(kind, u, v, ph):
    """Signed distance into the water (m): > 0 water, 0 the waterline, < 0 land."""
    F = border_fade(u, v)
    du, dv = wobble(u, v, ph)
    uu, vv = u + du * F, v + dv * F
    breathe = (.12 * math.sin(.8 * u + 1.9 + ph) * math.cos(.7 * v + .6 + ph) + .05 * math.sin(2.1 * u - 1.7 * v + ph)) * F
    if kind in RIVER:
        return RW - RIVER[kind][0](uu, vv) + breathe
    if kind == 'mouth':
        lake = lake_f(uu, vv, MOUTH_MASK, False) * LK
        river = RW - seg(uu, vv, 2, 4, 2, 1.2)
        return smax(lake, river, .45) + breathe
    return lake_f(uu, vv, LAKE[kind], kind == 'diag') * LK + breathe * 1.5


def depth(s):
    return 0.5 * (1 - math.exp(-s / 0.5)) + 0.15 * ss((s - 1.0) / 1.2)


def ground_z(s):
    if s <= -B:
        return 0.0
    if s <= 0:
        t = (s + B) / B
        return WL * t * t                            # flat into the grass, steeper at the waterline
    return WL - depth(s)


def ground_colour(s, n):
    """(colour, terrain weight 0..1)"""
    if s <= -B:
        return lin('#000000'), 1.0
    if s <= 0:
        t = (s + B) / B
        c = mix(lin(COL['earth']), lin(COL['sand_wet']), ss((t - .45) / .55))
        c = mix(c, lin(COL['mud']), .25 * (.5 + .5 * n))
        return c, 1 - ss(t / .55)
    c = mix(lin(COL['sand_wet']), lin(COL['bed']), ss(s / .3))
    return mix(c, lin(COL['bed_deep']), ss((depth(s) - .15) / .35)), 0.0


# flow direction in the piece (canonical sign, the game flips it so water runs downhill)
def flow(kind, u, v):
    if kind in ('straight', 'cross'):
        return 0.0, 1.0
    if kind in ('curve_s', 'curve_l'):
        th = math.atan2(v, u)
        return -math.sin(th), math.cos(th)
    if kind == 'end':                                 # out of the spring pool, south
        return 0.0, -1.0
    if kind == 'tee':                                 # main channel S to N, the branch flows in from E
        w = ss((u - 2.3) / 1.0) * ss((1.6 - abs(v - 2)) / 0.8)
        return -w, 1 - w
    if kind == 'mouth':                               # from the river into the lake, fading out in the lake
        return 0.0, -ss((v - 1.0) / 2.0)
    return 0.0, 0.0


# ---- decoration meshes; every vertex gets a sway weight (0 rooted, 1 moves with the wind or current)
def blade(rnd, x, y, z, h, w, lean, col):
    a = rnd.uniform(0, 6.28)
    ca, sa = math.cos(a), math.sin(a)
    tip = (x + lean[0], y + lean[1], z + h)
    mid = (x + lean[0] * .35 + ca * w * .35, y + lean[1] * .35 + sa * w * .35, z + h * .55)
    b0, b1 = (x - ca * w, y - sa * w, z - .02), (x + ca * w, y + sa * w, z - .02)
    dark = mix(col, lin(COL['reed_dark']), .5)
    return [([b0, b1, mid], [dark, dark, col], [0, 0, .5]), ([b1, tip, mid], [dark, col, col], [0, 1, .5]),
            ([b0, mid, tip], [dark, col, col], [0, .5, 1])]


def reed_tris(rnd, x, y, z):
    out = []
    for _ in range(rnd.randint(6, 10)):
        bx, by = x + rnd.uniform(-.12, .12), y + rnd.uniform(-.12, .12)
        h = rnd.uniform(.45, .9)
        out += blade(rnd, bx, by, z, h, .025, (rnd.uniform(-.12, .12), rnd.uniform(-.12, .12)),
                     mix(lin(COL['reed_dark']), lin(COL['reed']), rnd.random()))
    for _ in range(rnd.randint(1, 3)):                # cattails: a stalk with a brown head
        bx, by = x + rnd.uniform(-.08, .08), y + rnd.uniform(-.08, .08)
        h = rnd.uniform(.75, 1.05)
        lx, ly = rnd.uniform(-.05, .05), rnd.uniform(-.05, .05)
        out += blade(rnd, bx, by, z, h, .012, (lx, ly), lin(COL['reed']))
        cx, cy, cz = bx + lx * .9, by + ly * .9, z + h * .82
        hc = lin(COL['cattail'])
        ring = [(cx + .03 * math.cos(k * 2.09), cy + .03 * math.sin(k * 2.09)) for k in range(3)]
        for k in range(3):
            p, q = ring[k], ring[(k + 1) % 3]
            lo, hi = (cx, cy, cz - .05), (cx, cy, cz + .14)
            out.append(([lo, (*p, cz), (*q, cz)], hc, [.8, .85, .85]))
            out.append(([(*p, cz), (*q, cz), hi], hc, [.85, .85, .95]))
            out.append(([(*q, cz + .07), (*p, cz + .07), hi], mix(hc, lin('#000000'), .2), [.9, .9, .95]))
    return out


def weed_tris(rnd, x, y, zb, zs):
    """Water weed: a few wavy strands from the bed to just under the surface."""
    out = []
    top = zs - .04
    for _ in range(rnd.randint(3, 5)):
        bx, by = x + rnd.uniform(-.1, .1), y + rnd.uniform(-.1, .1)
        h = (top - zb) * rnd.uniform(.6, 1.0)
        out += blade(rnd, bx, by, zb, h, .04, (rnd.uniform(-.15, .15), rnd.uniform(-.15, .15)),
                     mix(lin(COL['weed_dark']), lin(COL['weed']), rnd.random()))
    return [(t, c, [w * 1.6 for w in sw]) for t, c, sw in out]


def tufts(rnd, x, y, z):
    return [(t, c, [0, 0, 1]) for t, c in tuft_tris(rnd, x, y, z)]


def rocks(rnd, x, y, z, r, **kw):
    return [(t, c, [0, 0, 0]) for t, c in rock_tris(rnd, x, y, z, r, **kw)]


# ---- one piece
def build_piece(kind, variant):
    size = RIVER[kind][1] if kind in RIVER else 1
    ext = TILE * size
    ph = 1.7 * variant + 0.3 + KINDS.index(kind) * 0.37
    n = int(round(ext / G))

    def s_at(u, v):
        return water_s(kind, u, v, ph)

    verts = {}

    def vert(i, j):
        if (i, j) not in verts:
            u, v = i * G, j * G
            s = s_at(u, v)
            F = border_fade(u, v)
            nz = noise(u, v, ph) * F
            z = ground_z(s) + (.03 * nz * ss((s + B) / B) if s > -B else 0)
            col, tb = ground_colour(s, noise(u * 1.9, v * 1.9, ph + 2) * F)
            col = [min(1, ch * (1 + .06 * nz)) for ch in col]
            fu, fv = flow(kind, u, v)
            verts[(i, j)] = dict(p=(u, v, z), c=col, tb=tb, s=s, d=max(0.0, WL - ground_z(s)), f=(fu, fv))
        return verts[(i, j)]

    ground, water = [], []
    for i in range(n):
        for j in range(n):
            q = [vert(a, b) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            # split along the diagonal that follows the bank better
            tris = [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if abs(q[0]['s'] - q[2]['s']) < abs(q[1]['s'] - q[3]['s']) \
                else [(q[0], q[1], q[3]), (q[1], q[2], q[3])]
            ground += tris
            if any(x['s'] > -.18 for x in q):
                water += tris

    # decoration
    rnd = random.Random(sum(map(ord, kind)) * 131 + variant)
    deco, blockers, pads, deep = [], [], [], []
    want = {'full': 6, 'diag': 12, 'one': 9}.get(kind, 13) * size * size
    tries = placed = 0
    while tries < 80 * size * size and placed < want:
        tries += 1
        u, v = rnd.uniform(MARGIN, ext - MARGIN), rnd.uniform(MARGIN, ext - MARGIN)
        s = s_at(u, v)
        z = ground_z(s)
        if -.58 < s < -.32 and rnd.random() < .4:                    # upper bank: tufts, a boulder now and then
            if rnd.random() < .3:
                r = rnd.uniform(.16, .28)
                deco += rocks(rnd, u, v, z + r * .1, r)
                blockers.append((u, v, r * 1.05))
                for _ in range(rnd.randint(1, 2)):
                    a, rr = rnd.uniform(0, 6.28), rnd.uniform(.06, .12)
                    deco += rocks(rnd, u + math.cos(a) * (r + rr) * .9, v + math.sin(a) * (r + rr) * .9, z, rr, sub=0)
            else:
                deco += tufts(rnd, u, v, z)
            placed += 1
        elif -.22 < s < .22 and rnd.random() < .55:                 # the waterline: reeds and cattails, pebbles
            if rnd.random() < .62:
                deco += reed_tris(rnd, u, v, z)
            else:
                for _ in range(rnd.randint(2, 4)):
                    deco += rocks(rnd, u + rnd.uniform(-.15, .15), v + rnd.uniform(-.15, .15), z + .005, rnd.uniform(.04, .09), sub=0)
            placed += 1
        elif s > .4 and rnd.random() < .35:
            if rnd.random() < .5 and (s > .5 if kind in LAKE or kind == 'mouth' else .5 < s < .8):
                pads.append((u, v, rnd.uniform(.16, .3), rnd.uniform(0, 6.28), 1 if rnd.random() < .3 else 0))
            elif rnd.random() < .6:
                deco += weed_tris(rnd, u, v, z, WL)
            else:
                deco += rocks(rnd, u, v, z - .01, rnd.uniform(.1, .17), flat=.45, sub=0)
            placed += 1
    # lily pads come in little groups
    for (u, v, r, a, fl) in list(pads):
        for _ in range(rnd.randint(0, 2)):
            pu, pv = u + rnd.uniform(-.5, .5), v + rnd.uniform(-.5, .5)
            if MARGIN < pu < ext - MARGIN and MARGIN < pv < ext - MARGIN and s_at(pu, pv) > .45:
                pads.append((pu, pv, r * rnd.uniform(.6, .9), rnd.uniform(0, 6.28), 0))
    # places fish like: deep water (anywhere in the tile, fish cross tile edges)
    k = .8
    for i in range(int(ext / k)):
        for j in range(int(ext / k)):
            u, v = (i + .5) * k, (j + .5) * k
            if s_at(u, v) > .45:
                deep.append((u, v))

    c0 = ext / 2

    def mm(x, y, z):
        return [round((x - c0) * 1000), round((y - c0) * 1000), round(z * 1000)]

    out = dict(size=size, g=[], gc=[], gb=[], w=[], wd=[], we=[], wf=[], d=[], dc=[], ds=[])
    for tri in ground:
        for x in tri:
            out['g'] += mm(*x['p'])
            out['gc'] += [round(ch * 255) for ch in x['c']]
            out['gb'].append(round(x['tb'] * 255))
    for tri in water:
        for x in tri:
            out['w'] += mm(x['p'][0], x['p'][1], WL)
            out['wd'].append(min(255, round(x['d'] * 255)))                        # depth, 0..1 m
            out['we'].append(round((1 - ss(x['s'] / .35)) * 255))                # 1 at the shore (foam)
            out['wf'] += [round(x['f'][0] * 127), round(x['f'][1] * 127)]
    for tri, c, sw in deco:
        cs = c if isinstance(c[0], list) else [c, c, c]
        for p, cc, w in zip(tri, cs, sw):
            out['d'] += mm(*p)
            out['dc'] += [round(min(1, ch) * 255) for ch in cc]
            out['ds'].append(round(min(1, w) * 255))
    out['rocks'] = [[round(x - c0, 3), round(y - c0, 3), round(r, 3)] for x, y, r in blockers]
    out['pads'] = [[round(x - c0, 3), round(y - c0, 3), round(r, 3), round(a, 2), fl] for x, y, r, a, fl in pads]
    out['deep'] = [[round(x - c0, 2), round(y - c0, 2)] for x, y in deep]
    out['tris'] = (len(out['g']) + len(out['w']) + len(out['d'])) // 9
    return out


# ---- fish and lily pads (models: x forward / east, y left / north, z up, metres)
FISH_COL = [('#e9883a', '#f7e3c6'), ('#f1ede3', '#f7f3ea'), ('#7d93a4', '#e1e8ec'), ('#6f7d4f', '#ddd4a8')]


def build_fish(variant):
    rnd = random.Random(40 + variant)
    back, belly = lin(FISH_COL[variant][0]), lin(FISH_COL[variant][1])
    rings = [(.03, .034, .045, -.034), (-.07, .02, .03, -.022)]
    nose, root = (.15, 0, .002), (-.11, 0, .002)
    R = [[(x, 0, top), (x, w, 0), (x, 0, bot), (x, -w, 0)] for x, w, top, bot in rings]
    tris = []
    for k in range(4):
        tris.append((nose, R[0][k], R[0][(k + 1) % 4]))
        tris.append((R[0][k], R[1][k], R[1][(k + 1) % 4]))
        tris.append((R[0][k], R[1][(k + 1) % 4], R[0][(k + 1) % 4]))
        tris.append((R[1][k], root, R[1][(k + 1) % 4]))
    tris.append(((.02, 0, .044), (-.06, 0, .029), (-.035, 0, .075)))         # dorsal fin
    patch = variant == 1                                                     # white koi gets orange patches

    def col(p):
        c = mix(belly, back, ss((p[2] + .01) / .04))
        if patch and math.sin(p[0] * 60 + p[1] * 40) > .2:
            c = lin('#e5642f')
        return [round(ch * 255) for ch in c]
    body, bc = [], []
    for t in tris:
        for p in t:
            body += [round(v * 1000) for v in p]
            bc += col(p)
    tail_t = [((0, 0, 0), (-.09, 0, .06), (-.06, 0, 0)), ((0, 0, 0), (-.06, 0, 0), (-.09, 0, -.05))]
    tail, tc = [], []
    tcol = [round(ch * 255) for ch in mix(back, belly, .3 if not patch else .1)]
    for t in tail_t:
        for p in t:
            tail += [round(v * 1000) for v in p]
            tc += tcol
    return dict(body=body, bc=bc, tail=tail, tc=tc, pivot=round(root[0] * 1000))


def build_pad():
    pos, col = [], []
    seg_n, a0, a1 = 10, .35, 2 * math.pi - .1
    for k in range(seg_n):
        p0, p1 = a0 + (a1 - a0) * k / seg_n, a0 + (a1 - a0) * (k + 1) / seg_n
        c = mix(lin(COL['pad_dark']), lin(COL['pad']), .5 + .5 * math.sin(k * 1.7))
        for p in ((0, 0, .012), (math.cos(p0), math.sin(p0), 0), (math.cos(p1), math.sin(p1), 0)):
            pos += [round(p[0] * 1000), round(p[1] * 1000), round(p[2] * 1000)]
            col += [round(ch * 255) for ch in c]
    flower = []
    fcol = []
    for k in range(5):                                # a small water lily: five petals round a yellow middle
        a = k * 1.2566
        tip = (.12 * math.cos(a), .12 * math.sin(a), .07)
        l, r = (.04 * math.cos(a - .7), .04 * math.sin(a - .7), .025), (.04 * math.cos(a + .7), .04 * math.sin(a + .7), .025)
        for p in ((0, 0, .02), l, tip, (0, 0, .02), tip, r):
            flower += [round(v * 1000) for v in p]
        fcol += [-1] * 6                              # petal colour comes from the pad's flower colour in the game
    for p in ((-.02, -.02, .045), (.02, -.02, .045), (0, .025, .045)):
        flower += [round(v * 1000) for v in p]
    fcol += [-2] * 3
    return dict(pad=pos, pc=col, flower=flower, fc=fcol)


def build_kit():
    kit = dict(version=1, units='pos mm, colour linear 0-255, gb/wd/we/ds 0-255, wf -127..127', tile=TILE,
               waterLevel=WL, riverHalfWidth=RW, bank=B, connect=CONNECT, lake=LAKE, mouthMask=MOUTH_MASK,
               colours=dict(shallow=[round(c * 255) for c in lin('#8fe6d6')], deep=[round(c * 255) for c in lin('#2f98a6')],
                            foam=[round(c * 255) for c in lin('#effaf6')], pink=[round(c * 255) for c in lin(COL['pink'])],
                            white=[round(c * 255) for c in lin(COL['white'])], yolk=[round(c * 255) for c in lin(COL['yolk'])]),
               pieces={}, fish=[build_fish(v) for v in range(len(FISH_COL))], lily=build_pad())
    for kind in KINDS:
        kit['pieces'][kind] = [build_piece(kind, v) for v in range(VARIANTS)]
    return kit


# ---- seam check: every tile edge must have one of the four standard cross-sections
def edge_samples(piece, rot):
    """Heights (mm) at the grid points along each edge after an anticlockwise rotation, keyed N E S W."""
    pts = {}
    a = rot * math.pi / 2
    ca, sa = round(math.cos(a)), round(math.sin(a))
    h = piece['size'] * TILE / 2 * 1000
    g = piece['g']
    for i in range(0, len(g), 3):
        x, y, z = g[i], g[i + 1], g[i + 2]
        x, y = x * ca - y * sa, x * sa + y * ca
        pts[(x, y)] = z
    out = {}
    for d, test, along in (('N', lambda x, y: y == h, lambda x, y: x), ('S', lambda x, y: y == -h, lambda x, y: x),
                           ('E', lambda x, y: x == h, lambda x, y: y), ('W', lambda x, y: x == -h, lambda x, y: y)):
        out[d] = [z for (x, y), z in sorted(pts.items(), key=lambda kv: along(*kv[0])) if test(x, y)]
    return out


def seam_check(kit):
    """Pairs every piece edge with every other edge of the same cross-section type; returns the worst gap (mm)."""
    profiles = {}
    worst = 0
    for kind, vs in kit['pieces'].items():
        if vs[0]['size'] != 1:
            continue
        for v, p in enumerate(vs):
            for d, zs in edge_samples(p, 0).items():
                key = tuple(1 if z < -100 else 0 for z in zs)          # where the edge is wet
                if key in profiles:
                    worst = max(worst, max(abs(a - b) for a, b in zip(profiles[key][1], zs)))
                else:
                    profiles[key] = ((kind, v, d), zs)
    return worst, len(profiles)


def blender_build(piece, name, location=(0, 0, 0), rotation=0.0, collection=None):
    """Make one piece in Blender (ground, water and decoration as one mesh with vertex colours)."""
    import bpy
    pos = piece['g'] + piece['w'] + piece['d']
    water_c = [143, 230, 214]
    col = piece['gc'] + water_c * (len(piece['w']) // 3) + piece['dc']
    vs = [tuple(c / 1000 for c in pos[i:i + 3]) for i in range(0, len(pos), 3)]
    fs = [(i, i + 1, i + 2) for i in range(0, len(vs), 3)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.update()
    attr = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    for k in range(len(vs)):
        attr.data[k].color = (*[c / 255 for c in col[k * 3:k * 3 + 3]], 1)
    o = bpy.data.objects.new(name, me)
    o.location = location
    o.rotation_euler = (0, 0, rotation)
    (collection or bpy.context.scene.collection).objects.link(o)
    return o


if __name__ == '__main__':
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    kit = build_kit()
    out = os.path.join(root, 'site', 'assets', 'water', 'water_kit.json')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w') as fh:
        json.dump(kit, fh, separators=(',', ':'))
    for k, vs in kit['pieces'].items():
        print(f"{k:9}", [p['tris'] for p in vs], 'tris', [len(p['pads']) for p in vs], 'pads', [len(p['deep']) for p in vs], 'fish spots')
    worst, n = seam_check(kit)
    print('seams: worst gap', worst, 'mm over', n, 'edge types')
    print('wrote', out, round(os.path.getsize(out) / 1024), 'KB')
