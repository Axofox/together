"""
Seeded island terrain for Together.

Decided (rules.md): no fixed plots or village, players build wherever they like;
no forest zone, trees grow in scattered natural clumps and regrow; nothing
symmetric. Roads and mountains are hand-made by Tina in layout/tina_map.json,
everything else is generated around them.

Writes:
  layout/island_layout.json   (metres, origin = island centre, +x east, +y north)
  renders/island_layout.png   (top-down map)

Run from the repo root:  python3 tools/island_layout.py [seed]
Same seed + same tina_map.json = same island.
"""
import json
import math
import os
import random
import sys

CONFIG = dict(
    land_w=320, land_h=240,   # working size, see rules.md
    beach=10,
    trees=1400,               # target tree count (clumps plus loners)
    walk_speed=3.0,
)

PAL = {
    "sea": "#5d86b0", "sea_light": "#8fb2d6", "sand": "#d8c48e", "grass": "#6a9446",
    "meadow": "#86a851", "pine": "#2f5f33", "leaf": "#7f9a3a", "leaf_dark": "#5f7a30",
    "rock": "#aeadab", "rock_dark": "#82817f", "hill1": "#8f9a62", "hill2": "#9a9378",
    "hill3": "#a9a59a", "hill4": "#c9c6bd", "path": "#c9ad7c", "water": "#8fb2d6",
    "ink": "#2e2a28", "flower": "#e39ab8", "plank": "#b88a5a",
}


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


# ---------------------------------------------------------------------------
# Generation
# ---------------------------------------------------------------------------
def coast(rng, a, b, n=240):
    """Lopsided outline: strong low-frequency lumps, random bays and a cape,
    so the island never looks like an ellipse."""
    waves = [(k, rng.uniform(0, math.tau), amp)
             for k, amp in ((1, rng.uniform(0.06, 0.12)), (2, rng.uniform(0.08, 0.14)),
                            (3, rng.uniform(0.04, 0.09)), (5, rng.uniform(0.02, 0.05)),
                            (8, rng.uniform(0.01, 0.025)), (13, 0.01))]
    bays = [(rng.uniform(0, math.tau), rng.uniform(0.12, 0.25), rng.uniform(0.15, 0.3))
            for _ in range(rng.randint(1, 3))]
    cape = (rng.uniform(0, math.tau), rng.uniform(0.12, 0.2), rng.uniform(0.12, 0.2))
    pts = []
    for i in range(n):
        t = math.tau * i / n
        base = 1 / math.sqrt((math.cos(t) / a) ** 2 + (math.sin(t) / b) ** 2)
        f = 1 + sum(amp * math.sin(k * t + ph) for k, ph, amp in waves)
        for ang, w, depth in bays:
            d = math.atan2(math.sin(t - ang), math.cos(t - ang))
            f -= depth * math.exp(-(d / w) ** 2)
        d = math.atan2(math.sin(t - cape[0]), math.cos(t - cape[0]))
        f += cape[2] * math.exp(-(d / cape[1]) ** 2)
        pts.append((base * f * math.cos(t), base * f * math.sin(t)))
    return pts


def offset(poly, dist):
    """Grow a counter-clockwise polygon outward (beach ring)."""
    n = len(poly)
    out = []
    for i in range(n):
        x0, y0 = poly[i - 1]
        x1, y1 = poly[(i + 1) % n]
        tx, ty = x1 - x0, y1 - y0
        L = math.hypot(tx, ty) + 1e-9
        out.append((poly[i][0] + ty / L * dist, poly[i][1] - tx / L * dist))
    return out


def inside(pt, poly):
    x, y = pt
    res = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi:
            res = not res
        j = i
    return res


def edge_dist(pt, poly):
    best = 1e9
    for i in range(len(poly)):
        ax, ay = poly[i - 1]
        bx, by = poly[i]
        dx, dy = bx - ax, by - ay
        t = max(0, min(1, ((pt[0] - ax) * dx + (pt[1] - ay) * dy) / (dx * dx + dy * dy + 1e-9)))
        best = min(best, math.hypot(pt[0] - ax - t * dx, pt[1] - ay - t * dy))
    return best


def smooth_road(pts, step=3.0):
    """Catmull-Rom through Tina's points, so roads curve instead of zig-zag."""
    P = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        n = max(2, int(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / step))
        for k in range(n):
            t = k / n
            out.append(tuple(round(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t +
                                          (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t +
                                          (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3), 2)
                             for j in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


def mountain_h(m, x, y):
    """Height of a hand-placed mountain at (x, y): rounded dome, 0 outside."""
    c, s = math.cos(math.radians(m["rot"])), math.sin(math.radians(m["rot"]))
    dx, dy = x - m["x"], y - m["y"]
    u, v = (dx * c + dy * s) / m["rx"], (-dx * s + dy * c) / m["ry"]
    r = math.hypot(u, v)
    return m["height"] * max(0.0, 1 - r * r) ** 1.5


def generate(seed, tina):
    rng = random.Random(seed)
    C = CONFIG
    land = coast(rng, C["land_w"] / 2, C["land_h"] / 2)
    shore = offset(land, C["beach"])
    roads = [dict(name=r["name"], width=r.get("width", 4), pts=smooth_road([tuple(p) for p in r["pts"]]))
             for r in tina.get("roads", [])]
    mountains = tina.get("mountains", [])

    def height(x, y):
        return max([mountain_h(m, x, y) for m in mountains] + [0.0])

    def on_road(x, y, pad):
        return any(math.hypot(x - px, y - py) < r["width"] / 2 + pad
                   for r in roads for px, py in r["pts"][::2])

    L = dict(seed=seed, config=C, coast=land, shore=shore, roads=roads, mountains=mountains,
             trees=[], rocks=[], meadows=[], streams=[], islets=[])

    # tree clumps: random centres and sizes, nothing evenly spaced
    clumps = []
    for _ in range(rng.randint(14, 22)):
        for _try in range(50):
            x, y = rng.uniform(-170, 170), rng.uniform(-130, 130)
            if inside((x, y), land) and edge_dist((x, y), land) > 8:
                clumps.append((x, y, rng.uniform(8, 30), rng.uniform(0.3, 1.0)))
                break
    L["clumps"] = clumps

    def tree_ok(x, y):
        return (inside((x, y), land) and edge_dist((x, y), land) >= 3
                and not on_road(x, y, 2.5) and height(x, y) <= 26)

    tries = 0
    while len(L["trees"]) < C["trees"] and tries < 60000:
        tries += 1
        if rng.random() < 0.85:  # inside a clump, denser towards its centre
            cx, cy, cr, dens = rng.choice(clumps)
            if rng.random() > dens:
                continue
            ang, r = rng.uniform(0, math.tau), cr * rng.random() ** 0.8
            x, y = cx + math.cos(ang) * r, cy + math.sin(ang) * r * rng.uniform(0.6, 1.2)
        else:  # loners
            x, y = rng.uniform(-170, 170), rng.uniform(-130, 130)
        if not tree_ok(x, y):
            continue
        if any(abs(x - tx) < 2.6 and abs(y - ty) < 2.6 for tx, ty, _ in L["trees"][-150:]):
            continue
        h = height(x, y)
        pine_chance = 0.35 + 0.5 * min(1, h / 15) + 0.15 * math.sin(x * 0.02 + seed)  # pines climb slopes
        L["trees"].append((round(x, 1), round(y, 1), "pine" if rng.random() < pine_chance else "round"))

    # rocks: on mountain flanks plus a few strays
    for m in mountains:
        for _ in range(int(m["rx"] * 0.5)):
            ang = rng.uniform(0, math.tau)
            rr = rng.uniform(0.55, 1.05)
            x, y = m["x"] + math.cos(ang) * m["rx"] * rr, m["y"] + math.sin(ang) * m["ry"] * rr
            if inside((x, y), land):
                L["rocks"].append((round(x, 1), round(y, 1), round(rng.uniform(0.6, 2.2), 1)))
    for _ in range(rng.randint(15, 30)):
        x, y = rng.uniform(-160, 160), rng.uniform(-120, 120)
        if inside((x, y), land) and not on_road(x, y, 2):
            L["rocks"].append((round(x, 1), round(y, 1), round(rng.uniform(0.4, 1.2), 1)))

    # flower meadows
    for _ in range(rng.randint(4, 7)):
        x, y = rng.uniform(-140, 140), rng.uniform(-100, 100)
        if inside((x, y), land) and height(x, y) < 3:
            L["meadows"].append((round(x, 1), round(y, 1), round(rng.uniform(10, 22), 1), rng.uniform(0, 180)))

    # streams: from the highest mountain, wandering out to the coast
    if mountains:
        m = max(mountains, key=lambda mm: mm["height"])
        first = rng.uniform(0, math.tau)
        for n_s in range(rng.randint(1, 2)):
            ang = first + n_s * rng.uniform(2.2, 4.0)  # second stream leaves another side
            x, y = m["x"] + math.cos(ang) * m["rx"] * 0.35, m["y"] + math.sin(ang) * m["ry"] * 0.35
            pts = [(round(x, 1), round(y, 1))]
            dx, dy = math.cos(ang), math.sin(ang)
            for _step in range(200):
                if not inside((x, y), land):
                    break
                turn = rng.uniform(-0.35, 0.35)
                dx, dy = dx * math.cos(turn) - dy * math.sin(turn), dx * math.sin(turn) + dy * math.cos(turn)
                x, y = x + dx * 4, y + dy * 4
                pts.append((round(x, 1), round(y, 1)))
            pts.append((round(x + dx * C["beach"], 1), round(y + dy * C["beach"], 1)))
            L["streams"].append(pts)

    # --- special spots ---------------------------------------------------
    spots = L["spots"] = []
    road_pts = [pt for rd in roads for pt in rd["pts"]]

    def road_dist(x, y):
        return min([math.hypot(x - px, y - py) for px, py in road_pts] + [1e9])

    # bridge where a stream crosses a road (else mid-stream), fishing spot beside it
    for st in L["streams"]:
        cross = None
        for i in range(1, len(st) - 1):
            for rd in roads:
                if any(math.hypot(st[i][0] - px, st[i][1] - py) < rd["width"] / 2 + 1.5 for px, py in rd["pts"]):
                    cross = i
                    break
            if cross:
                break
        i = cross or len(st) // 2
        (x0, y0), (x1, y1) = st[i - 1], st[i + 1]
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        spots.append(dict(kind="bridge", x=st[i][0], y=st[i][1], rot=ang + 90, clear=7))
        j = min(len(st) - 2, i + 4)  # a few metres downstream, on the bank
        (fx, fy), (gx, gy) = st[j], st[j + 1]
        nx, ny = -(gy - fy), gx - fx
        n = math.hypot(nx, ny) + 1e-9
        spots.append(dict(kind="fishing spot", x=round(fx + nx / n * 4, 1), y=round(fy + ny / n * 4, 1),
                          rot=math.degrees(math.atan2(-ny, -nx)), clear=6))
        break  # one bridge for now

    # hidden cave on the big mountain's flank, facing away from roads, wrapped in trees
    if mountains:
        m = max(mountains, key=lambda mm: mm["height"])
        best = None
        for k in range(36):
            a = k * math.tau / 36
            c, sn = math.cos(math.radians(m["rot"])), math.sin(math.radians(m["rot"]))
            u, v = math.cos(a) * m["rx"] * 0.8, math.sin(a) * m["ry"] * 0.8
            x, y = m["x"] + u * c - v * sn, m["y"] + u * sn + v * c
            if inside((x, y), land) and edge_dist((x, y), land) > 12:
                score = road_dist(x, y) + rng.uniform(0, 10)
                if not best or score > best[0]:
                    best = (score, x, y, math.degrees(math.atan2(y - m["y"], x - m["x"])))
        if best:
            _, x, y, face = best
            spots.append(dict(kind="cave", x=round(x, 1), y=round(y, 1), rot=face, clear=4, hidden=True))
            for _ in range(40):  # screen of trees in front of the entrance
                a = math.radians(face) + rng.uniform(-0.9, 0.9)
                d = rng.uniform(7, 16)
                tx, ty = x + math.cos(a) * d, y + math.sin(a) * d
                if inside((tx, ty), land):
                    L["trees"].append((round(tx, 1), round(ty, 1), rng.choice(("pine", "pine", "round"))))

    # lookout rock: a coastal point far from roads and from the cave
    cave = next((sp for sp in spots if sp["kind"] == "cave"), None)
    best = None
    for i in range(0, len(land), 3):
        x, y = land[i]
        d = math.hypot(x, y)
        x, y = x * (d - 7) / d, y * (d - 7) / d
        score = road_dist(x, y) + (math.hypot(x - cave["x"], y - cave["y"]) * 0.5 if cave else 0) + rng.uniform(0, 15)
        if not best or score > best[0]:
            best = (score, x, y)
    if best:
        _, x, y = best
        spots.append(dict(kind="lookout rock", x=round(x, 1), y=round(y, 1), rot=math.degrees(math.atan2(y, x)), clear=6))
        L["rocks"].append((round(x, 1), round(y, 1), 3.2))

    def open_ground(x, y):
        return all(math.hypot(x - sp["x"], y - sp["y"]) > sp["clear"] for sp in spots)
    L["trees"] = [t for t in L["trees"] if open_ground(t[0], t[1])]
    L["rocks"] = [rk for rk in L["rocks"] if rk[2] >= 3.2 or open_ground(rk[0], rk[1])]

    # keep trees and rocks out of the streams
    wet = [pt for st in L["streams"] for pt in st]
    def dry(x, y):
        return all(abs(x - sx) > 3.5 or abs(y - sy) > 3.5 for sx, sy in wet)
    L["trees"] = [t for t in L["trees"] if dry(t[0], t[1])]
    L["rocks"] = [r for r in L["rocks"] if dry(r[0], r[1])]

    # tiny islets offshore
    for _ in range(rng.randint(1, 3)):
        x, y = land[rng.randrange(len(land))]
        d = math.hypot(x, y)
        k = (d + C["beach"] + rng.uniform(18, 30)) / d
        L["islets"].append((round(x * k, 1), round(y * k, 1), round(rng.uniform(5, 11), 1)))
    return L


# ---------------------------------------------------------------------------
# Map drawing (cairo)
# ---------------------------------------------------------------------------
def draw(L, path, px_per_m=3.2):
    import cairocffi as cairo
    C = L["config"]
    xs = [p[0] for p in L["shore"]] + [i[0] + i[2] for i in L["islets"]] + [i[0] - i[2] for i in L["islets"]]
    ys = [p[1] for p in L["shore"]] + [i[1] + i[2] for i in L["islets"]] + [i[1] - i[2] for i in L["islets"]]
    pad, S, top = 25, px_per_m, 110
    W = int((max(xs) - min(xs) + 2 * pad) * S)
    H = int((max(ys) - min(ys) + 2 * pad) * S) + top
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    cx = cairo.Context(surf)
    ox, oy = (-min(xs) + pad) * S, top + (max(ys) + pad) * S

    def P(x, y):
        return ox + x * S, oy - y * S

    def fill(col, alpha=1.0):
        cx.set_source_rgba(*hexrgb(PAL[col]), alpha)

    def poly(pts):
        cx.move_to(*P(*pts[0]))
        for p in pts[1:]:
            cx.line_to(*P(*p))
        cx.close_path()

    def line(pts, col, width_m):
        cx.set_line_cap(cairo.LINE_CAP_ROUND)
        cx.set_line_join(cairo.LINE_JOIN_ROUND)
        cx.move_to(*P(*pts[0]))
        for p in pts[1:]:
            cx.line_to(*P(*p))
        fill(col)
        cx.set_line_width(width_m * S)
        cx.stroke()

    def label(text, x, y, size=24):
        cx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        cx.set_font_size(size)
        e = cx.text_extents(text)
        X, Y = P(x, y)
        X -= e[2] / 2
        Y += e[3] / 2
        cx.move_to(X, Y)
        cx.text_path(text)
        cx.set_source_rgba(1, 0.97, 0.9, 0.85)
        cx.set_line_width(6)
        cx.stroke()
        cx.move_to(X, Y)
        fill("ink")
        cx.show_text(text)

    fill("sea")
    cx.paint()
    for x, y, r in L["islets"]:
        cx.arc(*P(x, y), (r + 4) * S, 0, math.tau)
        fill("sand")
        cx.fill()
        cx.arc(*P(x, y), r * S, 0, math.tau)
        fill("grass")
        cx.fill()
    cx.set_line_width(12)
    poly(L["shore"])
    fill("sea_light")
    cx.stroke()
    poly(L["shore"])
    fill("sand")
    cx.fill()
    poly(L["coast"])
    fill("grass")
    cx.fill()

    for x, y, r, rot in L["meadows"]:
        cx.save()
        cx.translate(*P(x, y))
        cx.rotate(math.radians(rot))
        cx.scale(1, 0.65)
        cx.arc(0, 0, r * S, 0, math.tau)
        cx.restore()
        fill("meadow", 0.7)
        cx.fill()
        rr = random.Random(int(x * 10 + y))
        for _ in range(int(r)):
            a, d = rr.uniform(0, math.tau), r * 0.7 * rr.random()
            cx.arc(*P(x + math.cos(a) * d, y + math.sin(a) * d * 0.65), 0.8 * S, 0, math.tau)
            fill("flower")
            cx.fill()

    for m in L["mountains"]:  # stepped contour rings (low poly terraces)
        for lvl, col in ((0.0, "hill1"), (0.3, "hill2"), (0.55, "hill3"), (0.8, "hill4")):
            if lvl > 0 and m["height"] * (1 - lvl) < 2:
                continue
            k = math.sqrt(max(0, 1 - lvl ** (1 / 1.5)))
            cx.save()
            cx.translate(*P(m["x"], m["y"]))
            cx.rotate(-math.radians(m["rot"]))
            cx.scale(m["rx"] * k * S, m["ry"] * k * S)
            cx.arc(0, 0, 1, 0, math.tau)
            cx.restore()
            fill(col)
            cx.fill_preserve()
            cx.set_source_rgba(0, 0, 0, 0.12)
            cx.set_line_width(2)
            cx.stroke()

    for s in L["streams"]:
        line(s, "water", 3.5)
    for r in L["roads"]:
        line(r["pts"], "path", r["width"])

    for sp in L.get("spots", []):  # ground under special spots
        if sp["kind"] == "fishing spot":
            cx.save()
            cx.translate(*P(sp["x"], sp["y"]))
            cx.rotate(-math.radians(sp["rot"]))
            cx.rectangle(-1 * S, -1.6 * S, 5 * S, 3.2 * S)
            fill("plank")
            cx.fill_preserve()
            fill("ink")
            cx.set_line_width(1.5)
            cx.stroke()
            cx.restore()
        if sp["kind"] == "bridge":
            cx.save()
            cx.translate(*P(sp["x"], sp["y"]))
            cx.rotate(-math.radians(sp["rot"]))
            cx.rectangle(-5 * S, -2.2 * S, 10 * S, 4.4 * S)
            fill("plank")
            cx.fill_preserve()
            fill("ink")
            cx.set_line_width(2)
            cx.stroke()
            cx.restore()

    for x, y, sz in L["rocks"]:
        cx.arc(*P(x, y), (1 + sz) * S, 0, math.tau)
        fill("rock_dark" if sz > 1.4 else "rock")
        cx.fill()

    rr = random.Random(L["seed"])
    for x, y, kind in L["trees"]:
        X, Y = P(x, y)
        s = rr.uniform(0.8, 1.25)
        if kind == "pine":
            cx.move_to(X, Y - 2.5 * S * s)
            cx.line_to(X + 1.9 * S * s, Y + 1.7 * S * s)
            cx.line_to(X - 1.9 * S * s, Y + 1.7 * S * s)
            cx.close_path()
            fill("pine")
        else:
            cx.arc(X, Y, 1.9 * S * s, 0, math.tau)
            fill(rr.choice(("leaf", "leaf", "leaf_dark")))
        cx.fill()

    for sp in L.get("spots", []):
        if sp["kind"] == "cave":
            X, Y = P(sp["x"], sp["y"])
            a = -math.radians(sp["rot"])
            cx.arc(X, Y, 3.2 * S, a - math.pi / 2, a + math.pi / 2)
            cx.close_path()
            fill("ink")
            cx.fill()
    labels = {"bridge": "bridge", "fishing spot": "fishing spot", "cave": "hidden cave", "lookout rock": "lookout rock"}
    for sp in L.get("spots", []):
        dy = -7 if sp["kind"] == "fishing spot" else 7
        label(labels[sp["kind"]], sp["x"], sp["y"] + dy, 18)
    for m in L["mountains"]:
        label(m["name"], m["x"], m["y"], 26 if m["height"] > 20 else 20)
    for r in L["roads"]:
        mid = r["pts"][len(r["pts"]) // 2]
        label(r["name"], mid[0], mid[1] + 6, 18)

    cx.rectangle(0, 0, W, top)
    fill("ink")
    cx.fill()
    cx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cx.set_font_size(36)
    cx.set_source_rgb(1, 0.96, 0.88)
    cx.move_to(26, 50)
    cx.show_text(f"Together island  ·  seed {L['seed']}")
    cx.set_font_size(21)
    cx.move_to(26, 86)
    cx.show_text(f"about {C['land_w']} x {C['land_h']} m  ·  build anywhere  ·  {len(L['trees'])} trees")
    bx, by = W - 26 - 50 * S, 70
    cx.set_line_width(6)
    cx.move_to(bx, by)
    cx.line_to(bx + 50 * S, by)
    cx.stroke()
    cx.move_to(bx + 50 * S / 2 - 22, by - 14)
    cx.show_text("50 m")
    surf.write_to_png(path)


if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    with open("layout/tina_map.json") as f:
        tina = json.load(f)
    L = generate(seed, tina)
    os.makedirs("renders", exist_ok=True)
    with open("layout/island_layout.json", "w") as f:
        json.dump(L, f, indent=1)
    os.makedirs("site", exist_ok=True)
    with open("site/island_layout.json", "w") as f:  # the web preview reads this copy
        json.dump(L, f, separators=(",", ":"))
    draw(L, "renders/island_layout.png")
    print("trees", len(L["trees"]), "rocks", len(L["rocks"]), "clumps", len(L["clumps"]))
