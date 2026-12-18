"""
Seeded island layout for Together: zones, plots, buildings, paths, trees.

Writes:
  layout/island_layout.json   (metres, origin = island centre, +x east, +y north)
  renders/island_layout.png   (top-down map)

Run from the repo root:  python3 tools/island_layout.py [seed]
Change sizes in CONFIG and rebuild. Same seed = same island.
"""
import json
import math
import os
import random
import sys

CONFIG = dict(
    land_w=320, land_h=240,   # land size in metres (working size, see rules.md)
    beach=12,                 # beach ring width
    sea=40,                   # sea margin shown around the island
    plots=10, plot_size=15,
    walk_speed=3.0,           # m/s, for walking-time labels
)

PAL = {
    "sea": "#5d86b0", "sea_light": "#8fb2d6", "sand": "#d8c48e", "grass": "#6a9446",
    "forest": "#3f6a30", "pine": "#2f5f33", "leaf": "#7f9a3a", "hill": "#8f8a70",
    "rock": "#aeadab", "rock_dark": "#82817f", "field_a": "#d8bd6a", "field_b": "#9cb04a",
    "field_c": "#b08a50", "pasture": "#86a851", "path": "#c9ad7c", "plaza": "#bdb6a8",
    "wood": "#a27148", "roof": "#a0503c", "plot": "#f3ead6", "ink": "#2e2a28",
    "water": "#8fb2d6", "castle": "#e2b23c",
}


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


# ---------------------------------------------------------------------------
# Generation
# ---------------------------------------------------------------------------
def coast(rng, a, b, n=180):
    """Noisy ellipse outline: a few random sine waves on the radius."""
    waves = [(k, rng.uniform(0, math.tau), rng.uniform(0.015, 0.05)) for k in (2, 3, 5, 7, 11)]
    pts = []
    for i in range(n):
        t = math.tau * i / n
        base = 1 / math.sqrt((math.cos(t) / a) ** 2 + (math.sin(t) / b) ** 2)
        f = 1 + sum(amp * math.sin(k * t + ph) for k, ph, amp in waves)
        pts.append((base * f * math.cos(t), base * f * math.sin(t)))
    return pts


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


def wobbly(rng, pts, amp=2.0, step=6.0):
    """Turn a polyline into a slightly wandering path."""
    out = [pts[0]]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        d = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(d / step))
        nx, ny = -(y1 - y0) / (d + 1e-9), (x1 - x0) / (d + 1e-9)
        for i in range(1, n + 1):
            t = i / n
            w = rng.uniform(-amp, amp) if i < n else 0
            out.append((x0 + (x1 - x0) * t + nx * w, y0 + (y1 - y0) * t + ny * w))
    return out


def rect(cx, cy, w, h, rot=0.0):
    return dict(x=round(cx, 1), y=round(cy, 1), w=w, h=h, rot=round(rot, 1))


def generate(seed):
    rng = random.Random(seed)
    C = CONFIG
    a, b = C["land_w"] / 2, C["land_h"] / 2
    land = coast(rng, a, b)
    shore = coast(random.Random(seed), a + C["beach"], b + C["beach"])

    side = rng.choice((1, -1))  # castle east or west
    castle_c = (side * a * 0.68, rng.uniform(-10, 20))
    forest_c = (-side * a * 0.66, rng.uniform(-15, 15))

    L = dict(seed=seed, config=C, coast=land, shore=shore, zones=[], buildings=[],
             plots=[], paths=[], trees=[], fields=[], rocks=[], stream=None)

    # zones (circles/rects in metres)
    L["zones"] += [
        dict(name="castle hill", kind="hill", x=castle_c[0], y=castle_c[1], r=40),
        dict(name="forest", kind="forest", x=forest_c[0], y=forest_c[1], r=52),
        dict(name="village core", kind="core", x=0, y=0, w=80, h=80),
    ]

    # village core buildings
    plaza = rect(0, 0, 30, 30)
    L["buildings"] += [
        dict(name="tavern square", kind="plaza", **plaza),
        dict(name="tavern", kind="tavern", **rect(0, 24, 16, 11)),
        dict(name="storehouse", kind="store", **rect(-24, 4, 10, 12)),
        dict(name="market", kind="market", **rect(23, -2, 9, 16)),
        dict(name="well", kind="well", **rect(0, 0, 3, 3)),
        dict(name="notice board", kind="board", **rect(6, 15, 3, 1)),
        dict(name="bakery", kind="work", **rect(-26, -24, 10, 8)),
        dict(name="smithy", kind="work", **rect(26, -24, 10, 9)),
        dict(name="carpenter", kind="work", **rect(-26, 26, 10, 9)),
        dict(name="tailor", kind="work", **rect(26, 26, 9, 8)),
    ]

    # main roads: plaza to castle, forest, pier, pasture
    pier_x = rng.uniform(-25, 25)
    south_coast_y = min(y for x, y in land if abs(x - pier_x) < 12)
    north_coast_y = max(y for x, y in land if abs(x) < 12)
    roads = {
        "castle road": [(side * 15, 0), (side * 50, rng.uniform(-6, 6)), (castle_c[0] - side * 30, castle_c[1] - 4), (castle_c[0] - side * 8, castle_c[1])],
        "forest road": [(-side * 15, 0), (-side * 55, rng.uniform(-8, 8)), (forest_c[0] + side * 40, forest_c[1])],
        "pier road": [(0, -15), (pier_x * 0.5, -50), (pier_x, south_coast_y - 4)],
        "north road": [(0, 30), (rng.uniform(-6, 6), 60), (rng.uniform(-15, 15), north_coast_y - 20)],
    }
    for name, pts in roads.items():
        L["paths"].append(dict(name=name, width=4, pts=wobbly(rng, pts, 2.5)))
    # ring lane around the core
    ring = [(52 * math.cos(t), 52 * math.sin(t)) for t in [i * math.tau / 40 for i in range(41)]]
    L["paths"].append(dict(name="ring lane", width=3, pts=wobbly(rng, ring, 1.2, 8)))

    # home plots on the ring, skipping road directions
    # home plots: spread evenly over the four arcs between the main roads
    counts = [3, 2, 3, 2]
    rng.shuffle(counts)
    chosen = []
    for q, n in enumerate(counts):
        lo, hi = q * 90 + 17, q * 90 + 73
        for k in range(n):
            chosen.append(lo + (hi - lo) * (k + 0.5) / n + rng.uniform(-1.5, 1.5))
    for i, ang in enumerate(sorted(chosen)):
        t = math.radians(ang)
        r = 52 + 4 + C["plot_size"] / 2 + rng.uniform(0, 4)
        cx, cy = r * math.cos(t), r * math.sin(t)
        L["plots"].append(dict(id=i + 1, **rect(cx, cy, C["plot_size"], C["plot_size"], ang - 90)))
        L["paths"].append(dict(name=f"plot {i + 1} lane", width=2,
                               pts=[(52 * math.cos(t), 52 * math.sin(t)), (cx - 7 * math.cos(t), cy - 7 * math.sin(t))]))

    # castle site, quarry, woodcutter, mill, pier, pasture
    L["buildings"] += [
        dict(name="castle site", kind="castle", **rect(castle_c[0] + side * 6, castle_c[1] + 6, 34, 30)),
        dict(name="quarry", kind="quarry", **rect(castle_c[0], castle_c[1] - 38, 22, 14)),
        dict(name="woodcutter camp", kind="work", **rect(forest_c[0] + side * 22, forest_c[1] + 30, 10, 8)),
        dict(name="windmill", kind="mill", **rect(pier_x - 40, -88, 7, 7)),
        dict(name="fishing pier", kind="pier", **rect(pier_x, south_coast_y - C["beach"] - 3, 5, 26)),
        dict(name="pig pen", kind="pen", **rect(-28, north_coast_y - 24, 14, 11)),
        dict(name="chicken coop", kind="pen", **rect(26, north_coast_y - 22, 8, 7)),
    ]
    for _ in range(9):
        ang = rng.uniform(math.pi * 0.95, math.pi * 1.6) if side > 0 else rng.uniform(-math.pi * 0.6, -math.pi * 0.05)
        L["rocks"].append((castle_c[0] + math.cos(ang) * rng.uniform(15, 30), castle_c[1] - rng.uniform(25, 44)))

    # farmland: rows of fields south of the core, either side of the pier road
    for row in range(3):
        for col in range(-3, 3):
            fx = col * 21 + 10.5 + rng.uniform(-2, 2)
            if abs(fx - pier_x * 0.7) < 13:
                continue
            fy = -88 - row * 18 + rng.uniform(-2, 2)
            if inside((fx, fy - 12), land):
                L["fields"].append(dict(crop=rng.choice(("wheat", "cabbage", "barley", "fallow")),
                                        **rect(fx, fy, 18, 15, rng.uniform(-4, 4))))
    L["zones"].append(dict(name="pasture", kind="pasture", x=0, y=north_coast_y - 24, w=95, h=26))

    # stream from the castle hill to the north coast
    s0 = (castle_c[0] - side * 18, castle_c[1] + 30)
    s_end_x = castle_c[0] - side * 55
    s_end_y = max(y for x, y in land if abs(x - s_end_x) < 10) + 8
    L["stream"] = wobbly(rng, [s0, ((s0[0] + s_end_x) / 2, (s0[1] + s_end_y) / 2), (s_end_x, s_end_y)], 4, 7)

    # trees: dense forest, groves elsewhere, keep clear of everything built
    def clear(x, y, pad):
        for bld in L["buildings"] + L["plots"] + L["fields"]:
            if abs(x - bld["x"]) < bld["w"] / 2 + pad and abs(y - bld["y"]) < bld["h"] / 2 + pad:
                return False
        if abs(x) < 64 and abs(y) < 64:
            return False
        for p in L["paths"]:
            for (px, py) in p["pts"][::2]:
                if math.hypot(x - px, y - py) < p["width"] + pad:
                    return False
        return inside((x, y), land) and math.hypot(x - castle_c[0], y - castle_c[1]) > 30

    tries = 0
    while len(L["trees"]) < 520 and tries < 30000:
        tries += 1
        if rng.random() < 0.7:
            t, r = rng.uniform(0, math.tau), 52 * math.sqrt(rng.random())
            x, y = forest_c[0] + r * math.cos(t), forest_c[1] + r * math.sin(t) * 1.1
            kind = "pine" if rng.random() < 0.65 else "round"
        else:
            x, y = rng.uniform(-a, a), rng.uniform(-b, b)
            kind = "round" if rng.random() < 0.6 else "pine"
        if clear(x, y, 2) and all(math.hypot(x - tx, y - ty) > 3.2 for tx, ty, _ in L["trees"][-60:]):
            L["trees"].append((round(x, 1), round(y, 1), kind))
    return L


# ---------------------------------------------------------------------------
# Map drawing (cairo)
# ---------------------------------------------------------------------------
def draw(L, path, px_per_m=3.2):
    import cairocffi as cairo
    C = L["config"]
    W = (C["land_w"] + 2 * (C["beach"] + C["sea"])) * px_per_m
    H = (C["land_h"] + 2 * (C["beach"] + C["sea"])) * px_per_m + 110
    W, H = int(W), int(H)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    cx = cairo.Context(surf)
    S = px_per_m
    ox, oy = W / 2, (H - 110) / 2 + 110

    def P(x, y):
        return ox + x * S, oy - y * S

    def fill(col, alpha=1.0):
        cx.set_source_rgba(*hexrgb(PAL[col]), alpha)

    def poly(pts):
        cx.move_to(*P(*pts[0]))
        for p in pts[1:]:
            cx.line_to(*P(*p))
        cx.close_path()

    def box(o, col, outline=None, dash=False, lw=2):
        cx.save()
        cx.translate(*P(o["x"], o["y"]))
        cx.rotate(-math.radians(o.get("rot", 0)))
        cx.rectangle(-o["w"] * S / 2, -o["h"] * S / 2, o["w"] * S, o["h"] * S)
        fill(col)
        cx.fill_preserve()
        if outline:
            fill(outline)
            cx.set_line_width(lw)
            cx.set_dash([8, 6] if dash else [])
            cx.stroke()
        else:
            cx.new_path()
        cx.restore()

    def label(text, x, y, size=26, col="ink", halo=True, dy=0):
        cx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        cx.set_font_size(size)
        ext = cx.text_extents(text)
        X, Y = P(x, y)
        X -= ext[2] / 2
        Y += ext[3] / 2 + dy
        if halo:
            cx.move_to(X, Y)
            cx.text_path(text)
            cx.set_source_rgba(1, 0.97, 0.9, 0.85)
            cx.set_line_width(6)
            cx.stroke()
        cx.move_to(X, Y)
        fill(col)
        cx.show_text(text)

    # sea, shore, land
    fill("sea")
    cx.paint()
    cx.set_line_width(14)
    poly(L["shore"])
    fill("sea_light")
    cx.stroke()
    poly(L["shore"])
    fill("sand")
    cx.fill()
    poly(L["coast"])
    fill("grass")
    cx.fill()

    for z in L["zones"]:
        if z["kind"] == "pasture":
            box(dict(x=z["x"], y=z["y"], w=z["w"], h=z["h"]), "pasture", "wood", dash=True)
        if z["kind"] == "forest":
            cx.arc(*P(z["x"], z["y"]), z["r"] * S * 1.08, 0, math.tau)
            fill("forest", 0.55)
            cx.fill()
        if z["kind"] == "hill":
            for i, (rr, col) in enumerate(((1.0, "hill"), (0.75, "rock_dark"), (0.5, "rock"))):
                cx.arc(*P(z["x"], z["y"]), z["r"] * rr * S, 0, math.tau)
                fill(col, 0.85)
                cx.fill()

    for f in L["fields"]:
        box(f, {"wheat": "field_a", "barley": "field_a", "cabbage": "field_b", "fallow": "field_c"}[f["crop"]], "wood", lw=1.5)
        cx.save()  # furrows
        cx.translate(*P(f["x"], f["y"]))
        cx.rotate(-math.radians(f["rot"]))
        cx.set_source_rgba(0, 0, 0, 0.12)
        cx.set_line_width(1.5)
        for k in range(-7, 8, 2):
            cx.move_to(-f["w"] * S / 2 + 3, k * S)
            cx.line_to(f["w"] * S / 2 - 3, k * S)
        cx.stroke()
        cx.restore()

    if L["stream"]:
        cx.set_line_cap(cairo.LINE_CAP_ROUND)
        cx.set_line_join(cairo.LINE_JOIN_ROUND)
        cx.move_to(*P(*L["stream"][0]))
        for p in L["stream"][1:]:
            cx.line_to(*P(*p))
        fill("water")
        cx.set_line_width(4 * S)
        cx.stroke()

    cx.set_line_cap(cairo.LINE_CAP_ROUND)
    cx.set_line_join(cairo.LINE_JOIN_ROUND)
    for p in L["paths"]:
        cx.move_to(*P(*p["pts"][0]))
        for q in p["pts"][1:]:
            cx.line_to(*P(*q))
        fill("path")
        cx.set_line_width(p["width"] * S)
        cx.stroke()

    for (x, y) in L["rocks"]:
        cx.arc(*P(x, y), 2.4 * S, 0, math.tau)
        fill("rock")
        cx.fill()

    for x, y, kind in L["trees"]:
        X, Y = P(x, y)
        if kind == "pine":
            cx.move_to(X, Y - 2.6 * S)
            cx.line_to(X + 2.1 * S, Y + 1.8 * S)
            cx.line_to(X - 2.1 * S, Y + 1.8 * S)
            cx.close_path()
            fill("pine")
        else:
            cx.arc(X, Y, 2.0 * S, 0, math.tau)
            fill("leaf")
        cx.fill()

    for pl in L["plots"]:
        box(pl, "plot", "wood", dash=True, lw=2.5)
        label(str(pl["id"]), pl["x"], pl["y"], 24, halo=False)

    style = {"plaza": ("plaza", "rock_dark"), "tavern": ("roof", "ink"), "store": ("wood", "ink"),
             "market": ("field_a", "ink"), "well": ("water", "ink"), "board": ("wood", None),
             "work": ("wood", "ink"), "castle": ("castle", "ink"), "quarry": ("rock_dark", "ink"),
             "mill": ("plot", "ink"), "pier": ("wood", "ink"), "pen": ("field_c", "wood")}
    for bld in L["buildings"]:
        col, out = style[bld["kind"]]
        box(bld, col, out, dash=bld["kind"] == "castle", lw=2)

    # labels
    names = {b["name"]: b for b in L["buildings"]}
    for n, dy, size in (("tavern", -26, 19), ("storehouse", 0, 16), ("market", 0, 16), ("bakery", 0, 16),
                        ("smithy", 0, 16), ("carpenter", 0, 16), ("tailor", 0, 16), ("quarry", 0, 20),
                        ("windmill", 28, 18), ("pig pen", 0, 18), ("chicken coop", 0, 18),
                        ("woodcutter camp", 28, 18)):
        b = names[n]
        label(n, b["x"], b["y"], size, dy=dy)
    b = names["castle site"]
    label("CASTLE SITE", b["x"], b["y"], 26)
    b = names["fishing pier"]
    label("pier", b["x"] + 16, b["y"], 22)
    for z in L["zones"]:
        if z["kind"] == "forest":
            label("FOREST", z["x"], z["y"] - 12, 34)
        if z["kind"] == "pasture":
            label("pasture", z["x"] + 22, z["y"] - 10, 20)
    if L["fields"]:
        fx = sum(f["x"] for f in L["fields"]) / len(L["fields"])
        fy = max(f["y"] for f in L["fields"])
        label("FARMLAND", fx, fy + 14, 26)
    label("tavern sq.", 0, -9, 18)

    # header: title, scale bar, compass
    cx.rectangle(0, 0, W, 110)
    fill("ink")
    cx.fill()
    cx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cx.set_font_size(38)
    cx.set_source_rgb(1, 0.96, 0.88)
    cx.move_to(28, 52)
    cx.show_text(f"Together island  ·  seed {L['seed']}")
    cx.set_font_size(22)
    across = C["land_w"] / C["walk_speed"]
    cx.move_to(28, 88)
    cx.show_text(f"{C['land_w']} x {C['land_h']} m land  ·  walk across ~{across / 60:.0f} min  ·  plots 1 to {C['plots']} = homes")
    bx, by = W - 28 - 50 * S, 70
    cx.set_line_width(6)
    cx.move_to(bx, by)
    cx.line_to(bx + 50 * S, by)
    cx.stroke()
    cx.move_to(bx + 50 * S / 2 - 22, by - 14)
    cx.show_text("50 m")
    surf.write_to_png(path)


if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    L = generate(seed)
    os.makedirs("layout", exist_ok=True)
    os.makedirs("renders", exist_ok=True)
    with open("layout/island_layout.json", "w") as f:
        json.dump(L, f, indent=1)
    draw(L, "renders/island_layout.png")
    print("trees", len(L["trees"]), "fields", len(L["fields"]), "plots", len(L["plots"]))
