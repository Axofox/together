"""
Together low-poly toolkit for Blender (bpy 4.2+ / 5.x).

Style: faceted, flat-shaded low poly, colour lives in a per-face vertex colour
attribute "Col" (no image textures, no UVs), one shared material for the whole
game. Characters are chunky blocky people built from separate parts so the game
can animate them by rotating parts (no rig needed).

Usage (headless):  python3 my_scene.py   (after: pip install bpy)
    import sys; sys.path.insert(0, "tools")
    import lowpoly as lp
    lp.reset()
    lp.pine((0, 0, 0), height=2.4, seed=3)
    lp.studio(); lp.iso_camera((0, 0, 1), dist=8)
    lp.render("renders/test.png")

Units: 1 Blender unit = 1 metre. Z is up. Characters face -Y (front view).
"""
import math
import random

import bpy  # must come first: it loads bmesh and mathutils
import bmesh
from mathutils import Euler, Matrix, Vector

# ---------------------------------------------------------------------------
# Palette (sRGB hex). Add colours here, never type hex codes into scenes.
# ---------------------------------------------------------------------------
PALETTE = {
    # nature
    "grass": "#5b8540", "grass_light": "#7fae4a", "moss": "#3f6a30",
    "pine": "#3f7a3c", "pine_dark": "#2f5f33",
    "leaf": "#a3bb3a", "leaf_olive": "#6e8f3a", "leaf_autumn": "#d08a3a",
    "earth": "#6b4a32", "earth_dark": "#4e3524", "sand": "#d8c48e",
    "trunk": "#6a4a33",
    "rock": "#aeadab", "rock_dark": "#82817f", "stone": "#bdb6a8",
    "water": "#8fb2d6", "water_light": "#c6dcef", "water_deep": "#5d86b0",
    "mushroom_red": "#c0443a", "flower_pink": "#e39ab8", "crystal": "#c9a8e8",
    # people
    "skin_light": "#f1c7a4", "skin_tan": "#d99a74", "skin_deep": "#8a5a3c",
    "hair_black": "#2e2a28", "hair_brown": "#5a3a24", "hair_ginger": "#c8692e",
    "hair_blond": "#d9b45a", "hair_grey": "#bdbab3",
    "eye": "#2a2422",
    # cloth (muted, warm)
    "mustard": "#d9a63a", "terracotta": "#d0715a", "cloth_grey": "#6f7072",
    "cloth_brown": "#8a5d3b", "cream": "#e6dcc4", "cloth_blue": "#4f6f8f",
    "cloth_red": "#a8453a", "cloth_green": "#5f7a45", "purple": "#6a4f7a",
    "leather": "#5a3a28", "boot": "#4a3426",
    # building
    "wood": "#a27148", "wood_dark": "#6e4a30", "plank": "#b88a5a",
    "straw": "#d8bd6a", "plaster": "#e8dcc2", "roof_red": "#a0503c",
    "roof_slate": "#5d6470", "metal": "#8d9196", "iron": "#55595e",
    "gold": "#e2b23c", "cloth_awning": "#c45a4a",
    "flame": "#ffb347", "window_glow": "#ffc46b", "ember": "#ff7a2e",
    "wattle": "#9c7a52", "daub": "#e9d3b0", "thatch": "#c9a558", "stone_dark": "#8f877a",
    "roof_board": "#d77a3e", "roof_board_dark": "#b9612f", "timber": "#7c5032", "log_end": "#dcb47c",
    "ivy": "#4c7a34", "ivy_light": "#6c9c44", "flower_red": "#d65a4f", "shutter": "#5f7f8f",
    "flower_pink": "#e39ab8", "flower_yellow": "#e8c94a", "flower_white": "#efe8da",
    "cottage_wall": "#efdcbc", "terracotta": "#c46a4a", "terracotta_dark": "#a9553b", "smoke": "#e9e2ea",
    "leaf_sage": "#8fae6f", "leaf_gold": "#c2b25a", "door_wood": "#8a5536",
    # scene
    "backdrop": "#7a7378",
}


def color(c):
    """Palette key or '#rrggbb' -> linear RGBA tuple (vertex colours are linear)."""
    h = PALETTE.get(c, c).lstrip("#")
    out = []
    for i in (0, 2, 4):
        s = int(h[i:i + 2], 16) / 255.0
        out.append(s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


# ---------------------------------------------------------------------------
# Scene helpers
# ---------------------------------------------------------------------------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    PARTS.clear()


def _link(obj, parent=None):
    bpy.context.scene.collection.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def _node(nt, kind, **props):
    n = nt.nodes.new(kind)
    for k, v in props.items():
        setattr(n, k, v)
    return n


def _map(nt, src, a, b, lo, hi):
    """Map Range float node: src in [a, b] -> [lo, hi], clamped."""
    m = _node(nt, "ShaderNodeMapRange", clamp=True)
    nt.links.new(src, m.inputs["Value"])
    m.inputs["From Min"].default_value, m.inputs["From Max"].default_value = a, b
    m.inputs["To Min"].default_value, m.inputs["To Max"].default_value = lo, hi
    return m.outputs["Result"]


def _mul(nt, col_socket, fac_socket):
    """Colour x greyscale factor."""
    m = _node(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    m.inputs["Factor"].default_value = 1.0
    rgba = [i for i in m.inputs if i.type == "RGBA"]
    nt.links.new(col_socket, rgba[0])
    nt.links.new(fac_socket, rgba[1])
    return [o for o in m.outputs if o.type == "RGBA"][0]


def flat_material():
    """The one shared material. Colour comes from the vertex colour 'Col'; the
    shader adds the hand-made surface on top (renders only, see STYLE.md):
      - soft paint unevenness (large noise, +-8 %)
      - lighter worn edges (pointiness) and darker creases (ambient occlusion)
      - a faint bump so flat faces catch light like painted plaster or wood
    No image textures, no UVs."""
    m = bpy.data.materials.get("TogetherFlat")
    if m:
        return m
    m = bpy.data.materials.new("TogetherFlat")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    col = _node(nt, "ShaderNodeVertexColor", layer_name="Col").outputs["Color"]
    tc = _node(nt, "ShaderNodeTexCoord")
    blot = _node(nt, "ShaderNodeTexNoise")
    blot.inputs["Scale"].default_value = 3.5
    blot.inputs["Detail"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], blot.inputs["Vector"])
    col = _mul(nt, col, _map(nt, blot.outputs["Fac"], 0.3, 0.7, 0.89, 1.1))
    geo = _node(nt, "ShaderNodeNewGeometry")
    col = _mul(nt, col, _map(nt, geo.outputs["Pointiness"], 0.47, 0.56, 0.9, 1.12))
    ao = _node(nt, "ShaderNodeAmbientOcclusion", samples=8)
    ao.inputs["Distance"].default_value = 0.35
    col = _mul(nt, col, _map(nt, ao.outputs["AO"], 0.0, 1.0, 0.72, 1.0))
    nt.links.new(col, bsdf.inputs["Base Color"])
    grain = _node(nt, "ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 38.0
    grain.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], grain.inputs["Vector"])
    bump = _node(nt, "ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.2
    bump.inputs["Distance"].default_value = 0.02
    nt.links.new(grain.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.82
    for name in ("Specular IOR Level", "Specular"):
        if name in bsdf.inputs:
            bsdf.inputs[name].default_value = 0.25
            break
    return m


def glow_material():
    """Second slot: parts that give light (windows, lanterns, candle flames, embers).
    Same vertex colour, glowing. In the game this is an emissive material."""
    m = bpy.data.materials.get("TogetherGlow")
    if m:
        return m
    m = bpy.data.materials.new("TogetherGlow")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    col = _node(nt, "ShaderNodeVertexColor", layer_name="Col").outputs["Color"]
    nt.links.new(col, bsdf.inputs["Base Color"])
    nt.links.new(col, bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 6.0
    return m


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    e.empty_display_size = 0.3
    return _link(e, parent)


# ---------------------------------------------------------------------------
# Prop builder: add coloured parts, then build() one flat-shaded object
# ---------------------------------------------------------------------------
PARTS = {}   # prop name -> [(min xyz, max xyz, colour, glow)], filled as parts are added


def check_build(names, ground=0.0, gap=0.03):
    """Real-life check: every part must rest on the ground or touch another part.
    Returns the floating parts as (prop, colour, centre, size). Boxes are axis-aligned,
    so this catches floating and detached parts, not every overlap."""
    parts = [(n, *p) for n in names for p in PARTS.get(n, [])]
    bad = []
    for i, (n, lo, hi, col, glow) in enumerate(parts):
        if lo[2] <= ground + gap:
            continue
        touching = any(j != i and all(lo[k] <= h2[k] + gap and l2[k] <= hi[k] + gap for k in range(3))
                       for j, (_, l2, h2, _, _) in enumerate(parts))
        if not touching:
            c = tuple(round((lo[k] + hi[k]) / 2, 2) for k in range(3))
            s = tuple(round(hi[k] - lo[k], 2) for k in range(3))
            bad.append((n, col, c, s))
    return bad


class Prop:
    """Collects parts into one mesh. Every part gets its colour painted per face.

    jitter: random brightness per face (0.03 to 0.06 gives the hand-made facet look)
    top:    optional second colour for upward faces (grass on rocks, snow, moss)
    """

    def __init__(self, name, seed=0):
        self.name = name
        self.rng = random.Random(seed)
        self.bm = bmesh.new()
        PARTS.setdefault(name, [])                     # every part's box, for check_build()

    # -- internals ---------------------------------------------------------
    def _finish(self, bm, col, jitter, top, top_min, wobble, glow=False):
        if wobble:
            for v in bm.verts:
                v.co += Vector((self.rng.uniform(-wobble, wobble) for _ in range(3)))
        lay = bm.loops.layers.float_color.new("Col")
        base, topc = color(col), (color(top) if top else None)
        bm.normal_update()
        for f in bm.faces:
            c = topc if (topc and f.normal.z >= top_min) else base
            k = 1.0 + self.rng.uniform(-jitter, jitter)
            rgba = (c[0] * k, c[1] * k, c[2] * k, 1.0)
            for loop in f.loops:
                loop[lay] = rgba
            f.material_index = 1 if glow else 0
        xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]; zs = [v.co.z for v in bm.verts]
        PARTS.setdefault(self.name, []).append(((min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs)), col, glow))
        me = bpy.data.meshes.new("_part")
        bm.to_mesh(me)
        bm.free()
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        return self

    @staticmethod
    def _xform(bm, loc, rot):
        m = Matrix.Translation(Vector(loc)) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
        bmesh.ops.transform(bm, matrix=m, verts=bm.verts)

    @staticmethod
    def _bevel(bm, amount):
        if amount > 0:
            bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=amount,
                            segments=1, profile=0.5, affect="EDGES", clamp_overlap=True)

    # -- primitives ----------------------------------------------------------
    def box(self, size, loc=(0, 0, 0), rot=(0, 0, 0), col="wood", bevel=0.0,
            taper=1.0, jitter=0.04, top=None, top_min=0.7, wobble=0.0, glow=False):
        """Box centred on loc. taper < 1 shrinks the top face (trunks, roofs, legs).
        glow=True makes it a light source (window, lantern glass, flame)."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            f = taper if v.co.z > 0 else 1.0
            v.co = Vector((v.co.x * size[0] * f, v.co.y * size[1] * f, v.co.z * size[2]))
        self._bevel(bm, bevel)
        self._xform(bm, loc, rot)
        return self._finish(bm, col, jitter, top, top_min, wobble, glow)

    def cyl(self, r, depth, loc=(0, 0, 0), rot=(0, 0, 0), col="wood", r2=None,
            segments=7, bevel=0.0, jitter=0.04, top=None, top_min=0.7, wobble=0.0, glow=False):
        """Low-segment cylinder (5 to 8 sides). r2=0 makes a cone."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments,
                              radius1=r, radius2=r if r2 is None else r2, depth=depth)
        self._bevel(bm, bevel)
        self._xform(bm, loc, rot)
        return self._finish(bm, col, jitter, top, top_min, wobble, glow)

    def cone(self, r, depth, loc=(0, 0, 0), rot=(0, 0, 0), col="pine", segments=7, **kw):
        return self.cyl(r, depth, loc, rot, col, r2=0.0, segments=segments, **kw)

    def blob(self, r, loc=(0, 0, 0), col="leaf", scale=(1, 1, 1), subdiv=1,
             wobble=0.12, rot=(0, 0, 0), jitter=0.05, top=None, top_min=0.7, flat_bottom=False, glow=False):
        """Faceted ball (icosphere, subdiv 1 or 2) for canopies, bushes, boulders."""
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
        for v in bm.verts:
            v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))
            v.co += Vector((self.rng.uniform(-1, 1) for _ in range(3))) * (wobble * r)
            if flat_bottom and v.co.z < -0.35 * r * scale[2]:
                v.co.z = -0.35 * r * scale[2]
        self._xform(bm, loc, rot)
        return self._finish(bm, col, jitter, top, top_min, 0.0, glow)

    def extrude(self, pts_xz, depth, loc=(0, 0, 0), rot=(0, 0, 0), col="plaster", jitter=0.04, glow=False):
        """Flat polygon drawn in the XZ plane (x across, z up), extruded along Y by depth.
        Use for gable triangles and other non-box shapes."""
        bm = bmesh.new()
        vs = [bm.verts.new((x, -depth / 2, z)) for x, z in pts_xz]
        f = bm.faces.new(vs)
        ext = bmesh.ops.extrude_face_region(bm, geom=[f])
        moved = [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, vec=(0, depth, 0), verts=moved)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self._xform(bm, loc, rot)
        return self._finish(bm, col, jitter, None, 0.7, 0.0, glow)

    # -- output ----------------------------------------------------------------
    def build(self, loc=(0, 0, 0), pivot=None, parent=None, rot_z=0.0, ground_shade=0.22):
        """Make the object. pivot: world point that becomes the origin (joints).
        Default origin is the bottom centre, so props sit on the ground at loc.
        ground_shade darkens the bottom 0.6 m a little (contact shadow baked into
        the vertex colours, so the game gets it too). Ignored for jointed parts."""
        bm = self.bm
        shade = ground_shade if (pivot is None or self.name == "shell") else 0.0   # building walls get grime near the ground too
        if pivot is None:
            zs = [v.co.z for v in bm.verts]
            xs = [v.co.x for v in bm.verts]
            ys = [v.co.y for v in bm.verts]
            pivot = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs)))
            offset = Vector(loc)
        else:
            pivot = Vector(pivot)
            offset = pivot + Vector(loc)
        bmesh.ops.translate(bm, vec=-pivot, verts=bm.verts)
        if shade > 0:
            lay = bm.loops.layers.float_color.get("Col")
            for f in bm.faces:
                if f.material_index == 1:
                    continue
                for loop in f.loops:
                    k = 1.0 - shade * max(0.0, 1.0 - loop.vert.co.z / 0.9)   # rain splash and dirt, fading up to 0.9 m
                    c = loop[lay]
                    loop[lay] = (c[0] * k, c[1] * k, c[2] * k, 1.0)
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = False
        me.materials.append(flat_material())
        if any(p.material_index == 1 for p in me.polygons):
            me.materials.append(glow_material())
        obj = bpy.data.objects.new(self.name, me)
        obj.location = offset
        obj.rotation_euler.z = math.radians(rot_z)
        return _link(obj, parent)


def tris(obj):
    """Triangle count (budget check)."""
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


# ---------------------------------------------------------------------------
# Nature props
# ---------------------------------------------------------------------------
def ground_tile(loc=(0, 0, 0), w=4.0, d=4.0, h=0.8, grass="grass", sides="moss", seed=0):
    """Diorama slab like the reference: green top, darker green sides.
    Use sides='earth' for a cut-dirt look (paths, fields, cross sections)."""
    p = Prop("ground_tile", seed)
    p.box((w, d, h), (0, 0, h / 2), col=sides, top=grass, top_min=0.9, jitter=0.025)
    return p.build(loc, ground_shade=0.0)


def pine(loc=(0, 0, 0), height=9.0, tiers=4, seed=0, col="pine", rot_z=None):
    """Tall faceted conifer: a slim trunk and stacked cones, each a little twisted.
    Trees are tall next to people and houses (8 to 12 m)."""
    p = Prop("pine", seed)
    r = p.rng
    trunk_h = height * 0.22
    p.cyl(height * 0.028, trunk_h, (0, 0, trunk_h / 2), col="trunk", segments=6, r2=height * 0.02)
    z = trunk_h * 0.7
    tier_h = (height - z) / (tiers * 0.68)
    for i in range(tiers):
        k = 1.0 - i / (tiers + 0.8)
        p.cone(height * 0.15 * k, tier_h * k, (0, 0, z + tier_h * k / 2),
               rot=(r.uniform(-3, 3), r.uniform(-3, 3), r.uniform(0, 60)),
               col=col if i else "pine_dark", segments=r.choice((6, 7)), jitter=0.06)
        z += tier_h * k * 0.6
    return p.build(loc, rot_z=r.uniform(0, 360) if rot_z is None else rot_z)


def round_tree(loc=(0, 0, 0), height=7.5, seed=0, col="leaf_sage"):
    """Tall leafy tree with a faceted teardrop crown on a slim trunk, sometimes a
    second smaller crown beside it."""
    p = Prop("round_tree", seed)
    r = p.rng
    trunk_h = height * 0.4
    p.cyl(height * 0.03, trunk_h, (0, 0, trunk_h / 2), col="trunk", segments=6, r2=height * 0.02)
    p.box((0.08, 0.08, height * 0.18), (0.25, 0, trunk_h * 0.75), rot=(0, 35, 0), col="trunk")
    crown = height * 0.62
    rad = height * 0.17
    p.blob(rad, (0, 0, height - crown * 0.52), col=col, scale=(1.0, 1.0, crown / (2 * rad)), subdiv=1, wobble=0.06)
    if r.random() < 0.5:
        p.blob(rad * 0.6, (rad * 0.9, rad * 0.2, height - crown * 0.75), col=col, scale=(1, 1, 1.5), subdiv=1, wobble=0.06)
    return p.build(loc, rot_z=r.uniform(0, 360))


def bush(loc=(0, 0, 0), size=0.5, seed=0, col="leaf_olive"):
    p = Prop("bush", seed)
    p.blob(size, (0, 0, size * 0.6), col=col, scale=(1.1, 1.0, 0.8), flat_bottom=True)
    p.blob(size * 0.7, (size * 0.6, 0.1, size * 0.45), col=col, scale=(1, 1, 0.8), flat_bottom=True)
    return p.build(loc)


def rock(loc=(0, 0, 0), size=0.6, seed=0, col="rock", moss=None):
    p = Prop("rock", seed)
    p.blob(size, (0, 0, size * 0.45), col=col, scale=(1.2, 1.0, 0.75), subdiv=1,
           wobble=0.18, flat_bottom=True, top=moss, top_min=0.8)
    return p.build(loc, rot_z=p.rng.uniform(0, 360))


def cliff(loc=(0, 0, 0), w=2.4, d=1.6, h=2.0, seed=0, col="rock", top="grass"):
    """Wide rock mass: a cluster of chunky, slightly tilted columns of different
    heights, tallest at the back, grass on every flat top (ref image)."""
    p = Prop("cliff", seed)
    r = p.rng
    nx, ny = max(2, round(w / 0.7)), max(1, round(d / 0.7))
    cw, cd = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            back = (j + 0.5) / ny                    # 0 front .. 1 back
            mid = 1 - abs((i + 0.5) / nx - 0.5) * 1.2  # higher in the middle
            ch = h * (0.35 + 0.65 * back * mid) * r.uniform(0.75, 1.05)
            x = -w / 2 + cw * (i + 0.5) + r.uniform(-.08, .08)
            y = -d / 2 + cd * (j + 0.5) + r.uniform(-.08, .08)
            z = 0.0
            while z < ch - 0.1:                      # each column: 1 to 3 blocks
                bh = min(ch - z, r.uniform(0.5, 1.0))
                k = 1.0 - 0.18 * z / h
                p.box((cw * 1.15 * k, cd * 1.15 * k, bh), (x, y, z + bh / 2),
                      rot=(r.uniform(-3, 3), r.uniform(-3, 3), r.uniform(-12, 12)),
                      col=col, top=top, top_min=0.8, bevel=0.03, wobble=0.025, jitter=0.06)
                z += bh * 0.95
    return p.build(loc)


def mushroom(loc=(0, 0, 0), size=0.15, seed=0, col="mushroom_red"):
    p = Prop("mushroom", seed)
    p.cyl(size * 0.25, size * 0.7, (0, 0, size * 0.35), col="cream", segments=6)
    p.cyl(size * 0.6, size * 0.35, (0, 0, size * 0.8), col=col, r2=size * 0.15, segments=7)
    return p.build(loc)


# ---------------------------------------------------------------------------
# Village props
# ---------------------------------------------------------------------------
def crate(loc=(0, 0, 0), s=0.5, seed=0):
    p = Prop("crate", seed)
    p.box((s, s, s), (0, 0, s / 2), col="plank", bevel=0.015)
    for z in (0.06, s - 0.06):  # frame boards stand slightly proud
        for (x, y, sx, sy) in ((0, -s / 2, s + 0.02, 0.03), (0, s / 2, s + 0.02, 0.03),
                               (-s / 2, 0, 0.03, s + 0.02), (s / 2, 0, 0.03, s + 0.02)):
            p.box((sx, sy, 0.08), (x, y, z), col="wood_dark")
    return p.build(loc, rot_z=p.rng.uniform(-15, 15))


def barrel(loc=(0, 0, 0), h=0.7, seed=0):
    p = Prop("barrel", seed)
    r = h * 0.36
    p.cyl(r * 0.88, h * 0.5, (0, 0, h * 0.25), col="wood", r2=r, segments=8)
    p.cyl(r, h * 0.5, (0, 0, h * 0.75), col="wood", r2=r * 0.88, segments=8)
    for z in (0.12, 0.5, 0.88):
        rr = r * (0.9 if z != 0.5 else 1.0) + 0.012
        p.cyl(rr, 0.05, (0, 0, h * z), col="iron", segments=8)
    return p.build(loc)


def stump_with_axe(loc=(0, 0, 0), seed=0):
    p = Prop("stump", seed)
    p.cyl(0.28, 0.35, (0, 0, 0.175), col="trunk", segments=7, top="plank", top_min=0.9)
    p.box((0.04, 0.04, 0.55), (0.05, 0, 0.55), rot=(0, 25, 0), col="wood")
    p.box((0.18, 0.03, 0.12), (-0.05, 0, 0.36), rot=(0, 25, 0), col="metal")
    return p.build(loc)


# ---------------------------------------------------------------------------
# Blocky characters (separate parts, pivots at joints, facing -Y)
# ---------------------------------------------------------------------------
DEFAULT_LOOK = dict(skin="skin_light", hair="hair_brown", beard=None, shirt="mustard",
                    pants="cloth_grey", boots="boot", hat="brim", hat_col="straw",
                    overalls=None, belt="leather", build=1.0)


def person(name="villager", loc=(0, 0, 0), rot_z=0.0, seed=0, **look):
    """Chunky blocky villager ~1.35 m. Head is about a third of the height.
    Parts: body, head, arm_L, arm_R, leg_L, leg_R under an empty `name`.
    look keys: skin, hair, beard (colour or None), shirt, pants, boots,
    hat ('brim', 'cap', 'hood', 'none'), hat_col, overalls (colour or None), belt, build."""
    L = dict(DEFAULT_LOOK, **look)
    b = L["build"]  # 0.85 slim .. 1.2 stocky
    root = empty(name, loc)
    root.rotation_euler.z = math.radians(rot_z)
    hip_z, sh_z = 0.42, 0.86
    tw = 0.46 * b

    # legs (pivot at hip)
    for side, x in (("L", 0.11 * b), ("R", -0.11 * b)):
        p = Prop(f"leg_{side}", seed)
        p.box((0.17 * b, 0.19, 0.32), (x, 0, hip_z - 0.16), col=L["pants"], bevel=0.012)
        p.box((0.19 * b, 0.25, 0.11), (x, -0.025, 0.055), col=L["boots"], bevel=0.015)
        p.build(pivot=(x, 0, hip_z), parent=root)

    # body (torso, belt, overalls)
    p = Prop("body", seed)
    p.box((tw, 0.3, sh_z - hip_z + 0.02), (0, 0, (hip_z + sh_z) / 2), col=L["shirt"],
          bevel=0.02, taper=1.04)
    if L["overalls"]:
        p.box((tw * 0.7, 0.04, 0.22), (0, -0.16, hip_z + 0.17), col=L["overalls"], bevel=0.008)
        for x in (-tw * 0.28, tw * 0.28):
            p.box((0.06, 0.32, 0.03), (x, 0, sh_z - 0.01), col=L["overalls"])
    if L["belt"]:
        p.box((tw + 0.02, 0.32, 0.06), (0, 0, hip_z + 0.04), col=L["belt"])
        p.box((0.08, 0.02, 0.06), (0, -0.165, hip_z + 0.04), col="gold")
    p.build(pivot=(0, 0, hip_z), parent=root)

    # arms (pivot at shoulder), mitten hands
    for side, x in (("L", tw / 2 + 0.07), ("R", -tw / 2 - 0.07)):
        p = Prop(f"arm_{side}", seed)
        p.box((0.13, 0.15, 0.34), (x, 0, sh_z - 0.17), col=L["shirt"], bevel=0.012)
        p.box((0.13, 0.15, 0.12), (x, -0.01, sh_z - 0.4), col=L["skin"], bevel=0.015)
        p.build(pivot=(x, 0, sh_z - 0.03), parent=root)

    # head (pivot at neck)
    hz = sh_z + 0.23
    p = Prop("head", seed)
    p.box((0.42, 0.38, 0.42), (0, 0, hz), col=L["skin"], bevel=0.03)
    p.box((0.09, 0.08, 0.12), (0, -0.22, hz - 0.02), col=L["skin"], bevel=0.01, jitter=0.0)
    for x in (-0.09, 0.09):
        p.box((0.045, 0.02, 0.06), (x, -0.195, hz + 0.05), col="eye", jitter=0.0)
        p.box((0.1, 0.03, 0.035), (x, -0.2, hz + 0.11), col=L["hair"], rot=(0, -8 if x > 0 else 8, 0))
    p.box((0.44, 0.4, 0.1), (0, 0.02, hz + 0.18), col=L["hair"], bevel=0.02)  # hair cap
    p.box((0.44, 0.1, 0.26), (0, 0.16, hz + 0.05), col=L["hair"], bevel=0.02)  # back of hair
    if L["beard"]:
        p.box((0.44, 0.14, 0.2), (0, -0.16, hz - 0.17), col=L["beard"], bevel=0.02, taper=1.08)
        p.box((0.22, 0.08, 0.06), (0, -0.215, hz - 0.075), col=L["beard"], bevel=0.01)
    hat, hc = L["hat"], L["hat_col"]
    if hat == "brim":
        p.box((0.62, 0.58, 0.04), (0, 0, hz + 0.24), col=hc, bevel=0.01)
        p.box((0.4, 0.36, 0.16), (0, 0, hz + 0.33), col=hc, bevel=0.02, taper=0.85)
    elif hat == "cap":
        p.box((0.46, 0.42, 0.14), (0, 0, hz + 0.27), col=hc, bevel=0.03, taper=0.9)
    elif hat == "hood":
        # hood sits behind the face so the face stays visible, rim frames it
        p.box((0.5, 0.36, 0.52), (0, 0.06, hz + 0.04), col=hc, bevel=0.03, taper=0.8)
        p.box((0.5, 0.05, 0.08), (0, -0.2, hz + 0.24), col=hc, bevel=0.015)
        for x in (-0.23, 0.23):
            p.box((0.05, 0.12, 0.44), (x, -0.16, hz + 0.02), col=hc, bevel=0.01)
        p.box((0.56, 0.42, 0.1), (0, 0.02, hz - 0.21), col=hc, bevel=0.02)  # collar
    p.build(pivot=(0, 0, sh_z + 0.01), parent=root)
    return root


# ---------------------------------------------------------------------------
# Lighting, camera, render, export
# ---------------------------------------------------------------------------
# Light moods. sky = (horizon, middle, top) of the gradient sky. ambient = how
# much the sky lights the scene. key = the sun (or moon): colour, energy,
# elevation and direction in degrees. fill = soft bounce from the other side.
MOODS = {
    "day":    dict(sky=("#e4e9ec", "#bfd0e2", "#8fb0d4"), ambient=0.6, exposure=0.1, glow=1.5,
                   key=("#fff0dc", 4.2, 48, -35), fill=("#cfdcff", 0.9)),
    "golden": dict(sky=("#f6cfae", "#d2b8d0", "#8ea7cc"), ambient=0.42, exposure=0.45, glow=3.0,
                   key=("#ffb066", 6.0, 20, 150), fill=("#8f92f0", 1.4)),
    "dusk":   dict(sky=("#f2ab8c", "#a993c4", "#5b6a9e"), ambient=0.5, exposure=0.5, glow=7.0,
                   key=("#ff9a62", 3.2, 8, -60), fill=("#8c86d6", 1.1)),
    "night":  dict(sky=("#7c5aa8", "#4a3d8c", "#262463"), ambient=0.5, exposure=0.8, glow=14.0,
                   key=("#b3b0ff", 0.8, 45, 30), fill=("#7a4fb8", 0.5)),
}


def studio(mood="golden", **_old):
    """Set the world and lights for a mood (day, golden, dusk, night).
    Golden is the default look of Together: warm low sun, long soft shadows,
    peach-to-lavender gradient sky, and shadows tinted by the sky.
    The game mirrors these values (style/STYLE.md, Lighting)."""
    M = MOODS[mood]
    sc = bpy.context.scene
    sc["together_mood"] = mood
    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    nt = world.node_tree
    out = nt.nodes["World Output"]
    for n in list(nt.nodes):
        if n != out:
            nt.nodes.remove(n)
    tc = _node(nt, "ShaderNodeTexCoord")
    sep = _node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = _node(nt, "ShaderNodeValToRGB")
    nt.links.new(_map(nt, sep.outputs["Z"], -0.05, 0.75, 0.0, 1.0), ramp.inputs["Fac"])
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, color(M["sky"][0])
    els[1].position, els[1].color = 1.0, color(M["sky"][2])
    mid = els.new(0.38)
    mid.color = color(M["sky"][1])
    ramp.color_ramp.interpolation = "EASE"
    # what the camera sees: a soft vertical gradient across the picture, like the
    # references, whatever way the camera points
    sep2 = _node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Window"], sep2.inputs[0])
    ramp2 = _node(nt, "ShaderNodeValToRGB")
    nt.links.new(_map(nt, sep2.outputs["Y"], 0.0, 1.0, 0.0, 1.0), ramp2.inputs["Fac"])
    e2 = ramp2.color_ramp.elements
    e2[0].position, e2[0].color = 0.0, color(M["sky"][0])
    e2[1].position, e2[1].color = 1.0, color(M["sky"][2])
    m2 = e2.new(0.45)
    m2.color = color(M["sky"][1])
    ramp2.color_ramp.interpolation = "EASE"
    seen = _node(nt, "ShaderNodeBackground")
    nt.links.new(ramp2.outputs["Color"], seen.inputs["Color"])
    seen.inputs["Strength"].default_value = 1.0
    lit = _node(nt, "ShaderNodeBackground")        # what lights the scene
    nt.links.new(ramp.outputs["Color"], lit.inputs["Color"])
    lit.inputs["Strength"].default_value = M["ambient"]
    lp_ = _node(nt, "ShaderNodeLightPath")
    mix = _node(nt, "ShaderNodeMixShader")
    nt.links.new(lp_.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(lit.outputs[0], mix.inputs[1])
    nt.links.new(seen.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    sc.world = world

    def sun(name, col, energy, elev, azim, angle):
        d = bpy.data.lights.new(name, "SUN")
        d.energy = energy
        d.color = color(col)[:3]
        d.angle = math.radians(angle)
        o = bpy.data.objects.new(name, d)
        o.rotation_euler = (math.radians(90 - elev), 0, math.radians(azim))
        return _link(o)

    kc, ke, kel, kaz = M["key"]
    sun("key", kc, ke, kel, kaz, 7)
    fc, fe = M["fill"]
    sun("fill", fc, fe, 35, kaz + 170, 35)
    sc.view_settings.exposure = M["exposure"]
    g = glow_material().node_tree.nodes.get("Principled BSDF")
    g.inputs["Emission Strength"].default_value = M["glow"]
    glow_lights(M["glow"] / 14.0)
    return sc


def glow_lights(scale=1.0):
    """Put a warm point light inside every glowing part (lantern glass, windows,
    flames) so it lights its surroundings: warm pools of light at night.
    Called by studio(); scale follows the mood (0 by day, 1 at night)."""
    if scale < 0.15:
        return
    for obj in list(bpy.context.scene.objects):
        if obj.type != "MESH" or len(obj.data.materials) < 2 or obj.data.materials[1].name != "TogetherGlow":
            continue
        faces = [f for f in obj.data.polygons if f.material_index == 1]
        if not faces:
            continue
        area = sum(f.area for f in faces)
        c = sum((f.center for f in faces), Vector()) / len(faces)
        d = bpy.data.lights.new(obj.name + "_glow", "POINT")
        d.color = color("window_glow")[:3]
        d.energy = max(4.0, min(120.0, area * 500.0)) * scale
        d.shadow_soft_size = 0.08
        lo = bpy.data.objects.new(obj.name + "_glow", d)
        lo.location = obj.matrix_world @ c
        _link(lo)


def iso_camera(target=(0, 0, 0.5), dist=9.0, elev=32.0, azim=-40.0, lens=50.0, ortho=None, dof=2.0):
    """3/4 diorama view. dof = f-stop for the miniature depth of field (lower =
    blurrier foreground and background, None = everything sharp).
    ortho=size switches to orthographic (matches a game camera)."""
    t = Vector(target)
    e, a = math.radians(elev), math.radians(azim)
    pos = t + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
    cam = bpy.data.cameras.new("cam")
    cam.lens = lens
    if ortho:
        cam.type = "ORTHO"
        cam.ortho_scale = ortho
    if dof and not ortho:
        cam.dof.use_dof = True
        cam.dof.focus_distance = dist
        cam.dof.aperture_fstop = dof
        cam.dof.aperture_blades = 6
    o = _link(bpy.data.objects.new("cam", cam))
    o.location = pos
    o.rotation_euler = (t - pos).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = o
    return o


def render(path, res=(900, 900), samples=48):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Base Contrast"
    except TypeError:
        pass
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def export_glb(path, objects=None):
    """Export for Three.js. Vertex colours go out as COLOR_0, Y-up, one material."""
    bpy.ops.object.select_all(action="DESELECT")
    objs = objects or [o for o in bpy.context.scene.objects if o.type in ("MESH", "EMPTY")]
    for o in objs:
        o.select_set(True)
        for c in o.children_recursive:
            c.select_set(True)
    # The render material's texture nodes hide the vertex colour from the exporter,
    # so swap in the plain game material just for the export.
    game = bpy.data.materials.get("TogetherFlatGame")
    if not game:
        game = bpy.data.materials.new("TogetherFlatGame")
        game.use_nodes = True
        nt = game.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        nt.links.new(_node(nt, "ShaderNodeVertexColor", layer_name="Col").outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.85
    swapped = []
    for o in bpy.context.selected_objects:
        if o.type == "MESH":
            for i, m in enumerate(o.data.materials):
                if m and m.name == "TogetherFlat":
                    o.data.materials[i] = game
                    swapped.append((o, i, m))
    opts = dict(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                export_extras=True)
    try:  # exactly one colour set (COLOR_0) per mesh
        bpy.ops.export_scene.gltf(**opts, export_vertex_color="MATERIAL", export_all_vertex_colors=False)
    except TypeError:
        bpy.ops.export_scene.gltf(**opts)
    for o, i, m in swapped:
        o.data.materials[i] = m
    return path


# ---------------------------------------------------------------------------
# Props batch 1 (gathering + tavern). Built like the real thing, simplified.
# ---------------------------------------------------------------------------
def _log(p, length, r, loc, rot_z, col="trunk", cap="plank"):
    """One lying log along its local x, with lighter cut ends."""
    r_ = p.rng
    p.cyl(r, length, loc, rot=(0, 90, rot_z), col=col, segments=7, wobble=r * 0.04, jitter=0.06)
    a = math.radians(rot_z)
    for s in (-1, 1):
        off = (length / 2 + 0.005) * s
        p.cyl(r * 0.86, 0.02, (loc[0] + math.cos(a) * off, loc[1] + math.sin(a) * off, loc[2]),
              rot=(0, 90, rot_z), col=cap, segments=7, jitter=0.03)
    return r_


def log_pile(loc=(0, 0, 0), seed=0, rows=3):
    """Stacked firewood logs (gathering drop-off). Pyramid stack held by two stakes."""
    p = Prop("log_pile", seed)
    r = p.rng
    lr, length = 0.16, 1.6
    for row in range(rows):
        n = rows + 1 - row
        for i in range(n):
            x = (i - (n - 1) / 2) * lr * 2.05
            _log(p, length * r.uniform(0.9, 1.05), lr * r.uniform(0.9, 1.08),
                 (r.uniform(-0.06, 0.06), x, lr + row * lr * 1.75), r.uniform(-4, 4))
    w = (rows + 1) * lr * 2.05 / 2 + 0.06
    for y in (-w, w):
        p.box((0.07, 0.07, rows * lr * 1.9 + 0.15), (0, y, (rows * lr * 1.9 + 0.15) / 2 - 0.05),
              rot=(r.uniform(-4, 4), 0, 0), col="wood_dark")
    return p.build(loc)


def stone_pile(loc=(0, 0, 0), seed=0):
    """Cut stone blocks from the quarry, stacked on a pallet, a few loose."""
    p = Prop("stone_pile", seed)
    r = p.rng
    for x in (-0.45, 0, 0.45):  # pallet runners and boards
        p.box((0.08, 1.3, 0.1), (x, 0, 0.05), col="wood_dark")
    for y in range(-3, 4):
        p.box((1.2, 0.16, 0.04), (0, y * 0.19, 0.12), col="plank", jitter=0.07)
    z = 0.14
    for layer, n in enumerate((3, 2)):
        for i in range(n):
            for j in range(2):
                bx, by, bz = 0.34, 0.5, 0.26
                p.box((bx, by, bz), ((i - (n - 1) / 2) * 0.37 + r.uniform(-.02, .02), (j - 0.5) * 0.53, z + bz / 2),
                      rot=(0, 0, r.uniform(-4, 4)), col=r.choice(("stone", "stone", "rock")), bevel=0.02, jitter=0.06)
        z += 0.27
    for a, bh in ((r.uniform(2.1, 2.6), 0.24), (r.uniform(3.6, 4.1), 0.2)):  # two loose blocks, apart
        p.box((0.32, 0.46, bh), (math.cos(a) * 0.98, math.sin(a) * 0.98, bh / 2), rot=(0, 0, r.uniform(0, 90)),
              col="stone", bevel=0.02)
    p.box((0.05, 0.05, 0.7), (0.72, 0.0, 0.32), rot=(0, -28, 0), col="wood")      # mallet leaning on the pallet
    p.box((0.18, 0.11, 0.11), (0.57, 0.0, 0.63), rot=(0, -28, 0), col="iron")
    return p.build(loc)


def notice_board(loc=(0, 0, 0), seed=0, notes=7):
    """Tavern notice board for jobs and loans: two posts, plank board, little roof, pinned notes."""
    p = Prop("notice_board", seed)
    r = p.rng
    for x in (-0.75, 0.75):
        p.box((0.12, 0.12, 2.2), (x, 0, 1.1), col="wood_dark", bevel=0.01)
    for k in range(5):  # board planks
        p.box((1.5, 0.06, 0.21), (0, 0.02, 0.95 + k * 0.215), col="plank", jitter=0.08)
    p.box((1.62, 0.08, 0.06), (0, 0, 0.83), col="wood_dark")
    p.box((1.62, 0.08, 0.06), (0, 0, 2.03), col="wood_dark")
    for s in (-1, 1):  # little gable roof
        p.box((1.9, 0.45, 0.05), (0, s * 0.17, 2.24), rot=(s * 32, 0, 0), col="roof_red", jitter=0.06)
    cells = [(cx_, cz_) for cx_ in (-0.5, -0.17, 0.17, 0.5) for cz_ in (1.15, 1.6)]
    r.shuffle(cells)
    for k, (gx, gz) in enumerate(cells[:notes]):
        w, h = r.uniform(0.2, 0.27), r.uniform(0.24, 0.33)
        x, z = gx + r.uniform(-0.03, 0.03), gz + r.uniform(-0.04, 0.04)
        y = -0.03 - k * 0.004
        p.box((w, 0.01, h), (x, y, z), rot=(0, r.uniform(-7, 7), 0),
              col=r.choice(("cream", "cream", "plaster", "straw")), jitter=0.02)
        p.box((0.035, 0.015, 0.035), (x, y - 0.012, z + h / 2 - 0.05), col="cloth_red", jitter=0)
    return p.build(loc)


def mug(p, loc, rot_z=0, col="wood"):
    x, y, z = loc
    p.cyl(0.06, 0.13, (x, y, z + 0.065), col=col, segments=7, jitter=0.04)
    p.cyl(0.05, 0.01, (x, y, z + 0.13), col="cream", segments=7, jitter=0)  # foam
    a = math.radians(rot_z)
    p.box((0.025, 0.03, 0.09), (x + math.cos(a) * 0.07, y + math.sin(a) * 0.07, z + 0.065), rot=(0, 0, rot_z), col=col)
    p.cyl(0.063, 0.015, (x, y, z + 0.03), col="iron", segments=7, jitter=0)


def bar_counter(loc=(0, 0, 0), seed=0, length=3.0):
    """Tavern bar: plank front, thick top, foot rail, a tap barrel and some mugs."""
    p = Prop("bar_counter", seed)
    r = p.rng
    h, d = 1.05, 0.6
    n = int(length / 0.2)
    for i in range(n):  # vertical front boards
        p.box((0.19, 0.05, h - 0.1), (-length / 2 + 0.1 + i * 0.2, -d / 2, (h - 0.1) / 2), col="plank", jitter=0.08)
    p.box((length, d - 0.05, h - 0.1), (0, 0.02, (h - 0.1) / 2), col="wood_dark", jitter=0.03)  # body
    p.box((length + 0.14, d + 0.12, 0.08), (0, 0, h - 0.04), col="wood", bevel=0.015)        # top
    for x in (-length / 2, 0, length / 2):
        p.box((0.1, 0.1, h - 0.1), (x, -d / 2 - 0.02, (h - 0.1) / 2), col="wood_dark")       # posts
    p.cyl(0.025, length, (0, -d / 2 - 0.18, 0.22), rot=(0, 90, 0), col="iron", segments=6)    # foot rail
    for x in (-length / 2 + 0.2, length / 2 - 0.2):
        p.box((0.04, 0.2, 0.04), (x, -d / 2 - 0.09, 0.22), col="iron")
    # tap barrel lying on top at one end
    bx = length / 2 - 0.45
    p.cyl(0.26, 0.55, (bx, 0.05, h + 0.3), rot=(90, 0, 0), col="wood", segments=8)
    for yy in (-0.18, 0.18):
        p.cyl(0.27, 0.04, (bx, 0.05 + yy, h + 0.3), rot=(90, 0, 0), col="iron", segments=8)
    for yy in (-0.15, 0.25):  # cradle blocks
        p.box((0.5, 0.08, 0.1), (bx, 0.05 + yy, h + 0.05), col="wood_dark")
    p.box((0.18, 0.06, 0.06), (bx - 0.18, -0.25, h + 0.33), col="wood_dark")
    p.box((0.04, 0.04, 0.12), (bx - 0.25, -0.27, h + 0.23), col="iron")
    for k in range(4):
        mug(p, (-length / 2 + 0.35 + k * r.uniform(0.32, 0.5), r.uniform(-0.12, 0.08), h), r.uniform(0, 360))
    p.box((0.3, 0.2, 0.02), (-0.2, 0.1, h + 0.01), rot=(0, 0, r.uniform(-10, 10)), col="cream")  # cloth
    return p.build(loc)


def tavern_table(loc=(0, 0, 0), seed=0):
    """Trestle table with two benches, mugs and a candle."""
    p = Prop("tavern_table", seed)
    r = p.rng
    L_, W_, H_ = 2.0, 0.8, 0.78
    for k in range(4):  # top boards
        p.box((L_, W_ / 4 - 0.01, 0.06), (0, -W_ / 2 + W_ / 8 + k * W_ / 4, H_ - 0.03), col="plank", jitter=0.07)
    for x in (-L_ / 2 + 0.25, L_ / 2 - 0.25):  # trestle legs (X shape)
        for s in (-1, 1):
            p.box((0.07, 0.07, 0.86), (x, 0, H_ / 2 - 0.03), rot=(s * 22, 0, 0), col="wood_dark")
        p.box((0.08, W_ - 0.1, 0.07), (x, 0, H_ - 0.1), col="wood_dark")
    p.box((L_ - 0.4, 0.06, 0.06), (0, 0, 0.3), col="wood_dark")  # stretcher
    for s in (-1, 1):  # benches
        y = s * (W_ / 2 + 0.32)
        p.box((L_ - 0.1, 0.3, 0.06), (0, y, 0.45), col="wood", jitter=0.06)
        for x in (-L_ / 2 + 0.25, L_ / 2 - 0.25):
            p.box((0.06, 0.26, 0.42), (x, y, 0.21), col="wood_dark")
    for _ in range(3):
        mug(p, (r.uniform(-0.8, 0.8), r.uniform(-0.25, 0.25), H_), r.uniform(0, 360))
    cx_ = r.uniform(-0.2, 0.2)
    p.cyl(0.07, 0.03, (cx_, 0, H_ + 0.015), col="iron", segments=6)  # candle
    p.cyl(0.03, 0.14, (cx_, 0, H_ + 0.1), col="cream", segments=6)
    p.cone(0.025, 0.07, (cx_, 0, H_ + 0.21), col="flame", segments=5, jitter=0, glow=True)
    bxy = r.uniform(0.3, 0.6), r.uniform(-0.15, 0.15)
    p.box((0.32, 0.22, 0.03), (bxy[0], bxy[1], H_ + 0.015), col="wood",
          rot=(0, 0, r.uniform(-15, 15)))  # bread board
    p.blob(0.1, (bxy[0], bxy[1], H_ + 0.08), col="hair_blond", scale=(1.5, 0.9, 0.7), subdiv=1, wobble=0.05)
    return p.build(loc)


def lantern_post(loc=(0, 0, 0), seed=0, h=2.3):
    """Wooden post with a bracket and a hanging lantern that glows at night."""
    p = Prop("lantern_post", seed)
    r = p.rng
    p.box((0.14, 0.14, h), (0, 0, h / 2), col="wood_dark", bevel=0.012, wobble=0.004)
    p.box((0.3, 0.3, 0.12), (0, 0, 0.06), col="stone", bevel=0.02)          # stone foot
    p.box((0.62, 0.07, 0.08), (0.28, 0, h - 0.12), col="wood_dark")         # arm
    p.box((0.05, 0.05, 0.32), (0.18, 0, h - 0.3), rot=(0, -40, 0), col="wood_dark")  # brace
    lx, lz = 0.52, h - 0.46
    p.box((0.015, 0.015, 0.14), (lx, 0, h - 0.23), col="iron", jitter=0)  # hook
    p.box((0.2, 0.2, 0.04), (lx, 0, lz + 0.15), col="iron")                # lantern top
    p.cone(0.15, 0.1, (lx, 0, lz + 0.21), col="iron", segments=4, rot=(0, 0, 45))
    p.box((0.2, 0.2, 0.04), (lx, 0, lz - 0.15), col="iron")                # lantern base
    p.box((0.15, 0.15, 0.26), (lx, 0, lz), col="window_glow", glow=True, jitter=0.02)  # glass
    for dx in (-0.09, 0.09):
        for dy in (-0.09, 0.09):
            p.box((0.025, 0.025, 0.3), (lx + dx, dy, lz), col="iron", jitter=0)
    return p.build(loc, rot_z=r.uniform(-20, 20))


# ---------------------------------------------------------------------------
# Buildings. Each building is an empty with two parts: "shell" (floor, walls,
# door, windows, everything you see from inside) and "roof" (roof, gables,
# chimney top), so the game can hide the roof when you walk in.
# The empty carries game data as custom properties (exported as glTF extras):
#   walls: JSON list of solid wall segments [x1, y1, x2, y2] (door gaps left out)
#   footprint: [x0, y0, x1, y1] inside area, door: [x, y]   (all local metres)
# ---------------------------------------------------------------------------
import json as _json  # noqa: E402


def _wbox(p, axis, fixed, u, v, z, size_u, size_v, size_z, **kw):
    """Box in wall coordinates: u along the wall, v across it, z up."""
    if axis == "x":
        p.box((size_u, size_v, size_z), (u, fixed + v, z), **kw)
    else:
        p.box((size_v, size_u, size_z), (fixed + v, u, z), **kw)


def timber_wall(p, axis, fixed, a0, a1, z0, h, openings=(), outward=1, plaster="plaster", beam="wood_dark"):
    """Half-timbered wall from a0 to a1 along axis, at fixed. openings: list of dicts
    {c: centre along the wall, w: width, b: bottom (above z0), t: top, kind: door|window}.
    Posts at both ends, at every opening edge and about every 1.8 m; plaster panels
    between them; sill, mid rail and top plate; a brace at each end."""
    r = p.rng
    th = 0.24
    edges = sorted({a0, a1, *[o["c"] - o["w"] / 2 for o in openings], *[o["c"] + o["w"] / 2 for o in openings]})
    posts = set(edges)
    for k in range(len(edges) - 1):  # extra posts on long blank stretches
        e0, e1 = edges[k], edges[k + 1]
        n = int((e1 - e0) / 1.8)
        for i in range(1, n + 1):
            if not any(abs(e0 + (e1 - e0) * i / (n + 1) - q) < 0.4 for q in posts):
                posts.add(e0 + (e1 - e0) * i / (n + 1))
    posts = sorted(posts)
    for u in posts:
        _wbox(p, axis, fixed, u, 0, z0 + h / 2, 0.2, th + 0.04, h, col=beam, bevel=0.01)
    L_ = a1 - a0
    _wbox(p, axis, fixed, (a0 + a1) / 2, 0, z0 + 0.08, L_ + 0.1, th + 0.06, 0.16, col=beam)        # sill
    _wbox(p, axis, fixed, (a0 + a1) / 2, 0, z0 + h - 0.08, L_ + 0.25, th + 0.06, 0.16, col=beam)   # top plate
    for i in range(len(posts) - 1):
        u0, u1 = posts[i], posts[i + 1]
        mid, wid = (u0 + u1) / 2, u1 - u0 - 0.2
        if wid <= 0.02:
            continue
        op = next((o for o in openings if o["c"] - o["w"] / 2 - 0.01 <= mid <= o["c"] + o["w"] / 2 + 0.01), None)
        spans = [(0.16, h - 0.16)]
        if op:
            spans = [(0.16, op["b"]), (op["t"], h - 0.16)] if op["b"] > 0.17 else [(op["t"], h - 0.16)]
        for zb, zt in spans:
            if zt - zb < 0.04:
                continue
            _wbox(p, axis, fixed, mid, 0, z0 + (zb + zt) / 2, wid + 0.02, th - 0.06, zt - zb,
                  col=plaster, jitter=0.05)
        if op:
            _wbox(p, axis, fixed, mid, 0, z0 + op["t"] + 0.07, wid + 0.25, th + 0.05, 0.14, col=beam)   # lintel
            if op["kind"] == "window":
                _wbox(p, axis, fixed, mid, 0, z0 + op["b"] - 0.04, wid + 0.3, th + 0.16, 0.08, col=beam)  # sill
                _wbox(p, axis, fixed, mid, 0, z0 + (op["b"] + op["t"]) / 2, wid, 0.04, op["t"] - op["b"],
                      col="window_glow", glow=True, jitter=0.02)
                for sgn in (-1, 1):  # window cross on both faces
                    _wbox(p, axis, fixed, mid, sgn * 0.035, z0 + (op["b"] + op["t"]) / 2, 0.06, 0.04,
                          op["t"] - op["b"], col=beam, jitter=0)
                    _wbox(p, axis, fixed, mid, sgn * 0.035, z0 + (op["b"] + op["t"]) / 2, wid, 0.04, 0.06,
                          col=beam, jitter=0)
        elif wid > 0.9 and r.random() < 0.6:  # mid rail on plain panels, half-timber look
            _wbox(p, axis, fixed, mid, 0, z0 + h * 0.48, wid, th + 0.02, 0.12, col=beam)
    for end, sgn in ((a0, 1), (a1, -1)):  # corner braces
        ang = 38 * sgn
        if axis == "x":
            p.box((0.12, th + 0.03, 1.35), (end + sgn * 0.55, fixed, z0 + 0.75), rot=(0, ang, 0), col=beam)
        else:
            p.box((th + 0.03, 0.12, 1.35), (fixed, end + sgn * 0.55, z0 + 0.75), rot=(-ang, 0, 0), col=beam)


def _solid_spans(a0, a1, openings):
    """Wall pieces you can't walk through: the wall minus its door openings."""
    cuts = sorted((o["c"] - o["w"] / 2, o["c"] + o["w"] / 2) for o in openings if o["kind"] == "door")
    out, cur = [], a0
    for c0, c1 in cuts:
        out.append((cur, c0))
        cur = c1
    out.append((cur, a1))
    return [(x0, x1) for x0, x1 in out if x1 - x0 > 0.05]


def tile_roof(p, W, D, z_eave, rise, over=0.45, col="roof_red", row=0.36):
    """Gable roof along X: rows of overlapping boards on both slopes, plus a ridge cap."""
    r = p.rng
    half = D / 2 + over
    ang = math.degrees(math.atan2(rise, D / 2))
    slope = math.hypot(half, rise * half / (D / 2))
    n = int(slope / row) + 1
    for side in (-1, 1):
        for k in range(n):
            t = (k + 0.5) / n
            y = side * half * (1 - t)
            z = z_eave - rise * over / (D / 2) + (rise + rise * over / (D / 2)) * t
            segs = r.choice((3, 4))
            for sidx in range(segs):
                seg_w = (W + 2 * over) / segs
                x = -W / 2 - over + seg_w * (sidx + 0.5) + (r.uniform(-0.08, 0.08) if k % 2 else 0)
                p.box((seg_w + 0.04, row * 1.35, 0.07), (x, y, z + 0.05),
                      rot=(-side * ang + r.uniform(-1.5, 1.5), 0, r.uniform(-0.8, 0.8)), col=col, jitter=0.09)
    p.box((W + 2 * over + 0.1, 0.34, 0.16), (0, 0, z_eave + rise + 0.07), col="wood_dark", bevel=0.02)


def hearth(loc=(0, 0, 0), seed=0, rot_z=0.0):
    """Stone fireplace with a mantle, logs and a glowing fire. Backs onto +Y."""
    p = Prop("hearth", seed)
    r = p.rng
    for x in (-0.75, 0.75):
        p.box((0.4, 0.75, 1.3), (x, 0, 0.65), col="stone", bevel=0.03, jitter=0.08)
    p.box((1.9, 0.8, 0.35), (0, 0, 1.45), col="stone", bevel=0.03, jitter=0.08)
    p.box((2.1, 0.9, 0.1), (0, -0.05, 1.67), col="wood_dark", bevel=0.01)          # mantle
    p.box((1.1, 0.3, 1.3), (0, 0.25, 0.65), col="stone_dark", jitter=0.06)          # back
    p.box((1.2, 0.85, 0.1), (0, 0, 0.05), col="stone_dark")                         # hearth floor
    for k in range(3):
        p.cyl(0.07, 0.8, (r.uniform(-0.1, 0.1), -0.05 + k * 0.12, 0.17 + (k == 1) * 0.1),
              rot=(0, 90, r.uniform(-20, 20)), col="trunk", segments=6)
    p.box((0.7, 0.4, 0.05), (0, 0, 0.13), col="ember", glow=True, jitter=0.1)
    for k in range(4):
        p.cone(0.12 - k * 0.015, 0.4 + r.uniform(0, 0.15), (r.uniform(-0.22, 0.22), r.uniform(-0.08, 0.08), 0.42),
               col="flame", segments=5, glow=True, jitter=0.05)
    mug(p, (-0.6, -0.1, 1.72))
    p.cyl(0.08, 0.25, (0.6, -0.1, 1.845), col="cream", segments=6)  # candle on the mantle
    return p.build(loc, rot_z=rot_z)


def storehouse(loc=(0, 0, 0), seed=0, rot_z=0.0):
    """Shared storehouse: an open-fronted shed (front = -Y) in the cottage style:
    chunky crooked posts, a swooping plank roof, plank back and sides, firewood
    stacked inside, crates and a sack. Players deliver wood at the open front."""
    p = Prop("storehouse", seed)
    r = p.rng
    W, D, hf, hb = 4.6, 2.8, 2.7, 2.1
    for x in (-W / 2, 0, W / 2):
        p.box((0.26, 0.26, hf), (x, -D / 2, hf / 2), col="wood_dark", bevel=0.04, wobble=0.02)
        p.box((0.26, 0.26, hb), (x, D / 2, hb / 2), col="wood_dark", bevel=0.04, wobble=0.02)
        for y in (-D / 2, D / 2):
            p.box((0.5, 0.5, 0.3), (x, y, 0.1), col=r.choice(("stone", "stone_dark")), bevel=0.06, wobble=0.03)
    p.box((W + 0.3, 0.22, 0.22), (0, -D / 2, hf - 0.1), col="wood_dark", bevel=0.03)
    p.box((W + 0.3, 0.22, 0.22), (0, D / 2, hb - 0.1), col="wood_dark", bevel=0.03)
    for k in range(int(hb / 0.26)):
        p.box((W, 0.09, 0.25), (0, D / 2 + 0.12, 0.14 + k * 0.26), col="plank", bevel=0.02, jitter=0.09)
    for x in (-W / 2 - 0.12, W / 2 + 0.12):
        for k in range(4):
            p.box((0.09, D, 0.25), (x, 0, 0.14 + k * 0.26), col="plank", bevel=0.02, jitter=0.09)
    ang = math.degrees(math.atan2(hf - hb, D))
    n = int((W + 0.9) / 0.42)
    for i in range(n):                      # chunky roof boards, ends swooping up
        x = -W / 2 - 0.45 + 0.21 + i * 0.42
        lift = 0.25 * ((2 * x / (W + 0.9)) ** 4)
        p.box((0.4, D + 1.0, 0.1), (x, -0.05, (hf + hb) / 2 + 0.16 + lift), rot=(-ang + r.uniform(-2, 2), 0, r.uniform(-1.5, 1.5)),
              col="terracotta", bevel=0.025, jitter=0.1)
    for row in range(4):
        for i in range(7 - row):
            _log(p, 1.3, 0.15, (-1.7 + i * 0.36 + row * 0.18, 0.45, 0.16 + row * 0.27), 90, col="trunk")
    for (x, y, sz) in ((1.6, 0.5, 0.5), (1.7, -0.2, 0.42)):
        p.box((sz, sz, sz), (x, y, sz / 2), col="plank", bevel=0.03)
    p.blob(0.28, (1.4, -0.75, 0.11), col="cream", scale=(1, 0.8, 1.1), subdiv=1, wobble=0.06, flat_bottom=True)   # the sack sits on the ground
    return p.build(loc, rot_z=rot_z)


# ---------------------------------------------------------------------------
# Whimsical cottage style (style lock v3). Inspired by the cosy-cottage reference:
# crooked, slightly leaning shapes, swooping roofs of chunky tiles, thick cream
# plaster on a rough stone base, arched glowing windows, stone arches over doors,
# leaning chimneys with faceted smoke. Every building is an original design.
# ---------------------------------------------------------------------------
def wonk(obj, lean=(0.08, 0.04), twist=2.0, height=4.0, seed=0):
    """Make a finished part a little crooked: it leans more the higher it goes and
    twists a few degrees. Use the same values for a building's shell and roof."""
    me = obj.data
    lx, ly = lean
    tw = math.radians(twist)
    for v in me.vertices:
        k = max(0.0, v.co.z) / height
        x, y = v.co.x, v.co.y
        a = tw * k
        v.co.x = x * math.cos(a) - y * math.sin(a) + lx * k * k
        v.co.y = x * math.sin(a) + y * math.cos(a) + ly * k * k
    me.update()


def _arch_pts(w, h, segs=7, x0=0.0):
    """Outline of an arched opening, width w, total height h (round top), in XZ."""
    r_ = w / 2
    zc = h - r_
    pts = [(x0 - r_, 0), (x0 + r_, 0)]
    for i in range(segs + 1):
        a = math.pi * i / segs
        pts.append((x0 + r_ * math.cos(a), zc + r_ * math.sin(a)))
    return pts


def _place_rot(axis):
    """Extrude rotation for a wall: XZ-plane shapes face along the wall's normal."""
    return (0, 0, 0) if axis == "x" else (0, 0, 90)


def _wpos(axis, fixed, u, z, v=0.0):
    return (u, fixed + v, z) if axis == "x" else (fixed + v, u, z)


def arch_window(p, axis, fixed, u, z0, w=0.9, h=1.25, th=0.36, col_frame="wood_dark"):
    """Arched window set into a thick wall: wood frame, glowing pane, cross bars, sill.
    Visible from both sides (the pane goes through the wall)."""
    rot = _place_rot(axis)
    p.extrude(_arch_pts(w + 0.24, h + 0.14, x0=0), th + 0.1, loc=_wpos(axis, fixed, u, z0 - 0.07), rot=rot,
              col=col_frame, jitter=0.04)
    p.extrude(_arch_pts(w, h, x0=0), th + 0.14, loc=_wpos(axis, fixed, u, z0), rot=rot,
              col="window_glow", glow=True, jitter=0.02)
    for side in (-1, 1):
        if axis == "x":
            p.box((0.07, 0.04, h - 0.05), (u, fixed + side * (th / 2 + 0.08), z0 + h / 2), col=col_frame, jitter=0)
            p.box((w, 0.04, 0.07), (u, fixed + side * (th / 2 + 0.08), z0 + (h - w / 2) * 0.95), col=col_frame, jitter=0)
        else:
            p.box((0.04, 0.07, h - 0.05), (fixed + side * (th / 2 + 0.08), u, z0 + h / 2), col=col_frame, jitter=0)
            p.box((0.04, w, 0.07), (fixed + side * (th / 2 + 0.08), u, z0 + (h - w / 2) * 0.95), col=col_frame, jitter=0)
    _wbox(p, axis, fixed, u, 0, z0 - 0.1, w + 0.45, th + 0.3, 0.12, col="stone", bevel=0.03)


def arch_door(p, axis, fixed, u, z0, w, h, th, inward=1, open_deg=72):
    """Door opening with a stone arch (voussoirs), the corners above it filled with
    plaster, and an arched plank door swung open inward."""
    rot = _place_rot(axis)
    r_ = w / 2
    zc = z0 + h - r_
    n = 9
    for i in range(n):                       # stone voussoirs around the arch
        a = math.pi * (i + 0.5) / n
        rr = r_ + 0.13
        cx, cz = u + rr * math.cos(a), zc + rr * math.sin(a)
        if axis == "x":
            p.box((0.24, th + 0.08, 0.3), (cx, fixed, cz), rot=(0, -(math.degrees(a) - 90), 0),
                  col=p.rng.choice(("stone", "stone", "stone_dark")), bevel=0.03)
        else:
            p.box((th + 0.08, 0.24, 0.3), (fixed, cx, cz), rot=(math.degrees(a) - 90, 0, 0),
                  col=p.rng.choice(("stone", "stone", "stone_dark")), bevel=0.03)
    for side in (-1, 1):                     # jamb stones
        for k in range(3):
            _wbox(p, axis, fixed, u + side * (r_ + 0.13), 0, z0 + 0.22 + k * 0.42, 0.26, th + 0.08, 0.38,
                  col=p.rng.choice(("stone", "stone_dark")), bevel=0.03)
    for side in (-1, 1):                     # plaster fills the corners between the arch and the wall above
        steps = [math.pi / 2 + side * -1 * (math.pi / 2) * k / 6 for k in range(1, 6)] if side > 0 else \
                [math.pi / 2 + (math.pi / 2) * k / 6 for k in range(1, 6)]
        poly = [(side * r_, h - r_), (side * r_, h + 0.02), (0, h + 0.02)] + \
               [(r_ * math.cos(a), h - r_ + r_ * math.sin(a)) for a in steps]
        p.extrude(poly, th, loc=_wpos(axis, fixed, u, z0), rot=rot, col="cottage_wall", jitter=0.03)
    # the door leaf: arched planks, hinged on the left, swung inward
    leaf = [(0, 0), (w - 0.06, 0)] + [((w - 0.06) / 2 + ((w - 0.06) / 2) * math.cos(a), (h - 0.05) - (w - 0.06) / 2 +
                                       ((w - 0.06) / 2) * math.sin(a)) for a in [math.pi * k / 7 for k in range(8)]]
    hx, hy = _wpos(axis, fixed, u - r_ + 0.03, 0)[:2]
    base = 0 if axis == "x" else 90
    p.extrude(leaf, 0.09, loc=(hx, hy, z0), rot=(0, 0, base + inward * open_deg), col="door_wood", jitter=0.05)
    a = math.radians(base + inward * open_deg)
    for zz in (0.45, h * 0.62):
        mid = (w - 0.06) / 2
        p.box((w - 0.2, 0.05, 0.07), (hx + math.cos(a) * mid, hy + math.sin(a) * mid, z0 + zz),
              rot=(0, 0, math.degrees(a)), col="iron", jitter=0)


def stone_base(p, axis, fixed, a0, a1, th, height=0.55, gaps=()):
    """Rough stone footing along a wall: chunky stones of different sizes, set into
    the ground, standing a little proud of the plaster."""
    r = p.rng
    u = a0 - 0.05
    while u < a1 + 0.05:
        w = r.uniform(0.38, 0.7)
        c = u + w / 2
        if not any(g0 - 0.05 < c < g1 + 0.05 for g0, g1 in gaps):
            hgt = height * r.uniform(0.75, 1.15)
            _wbox(p, axis, fixed, c, r.uniform(-0.02, 0.02), -0.3 + hgt / 2 + 0.05, w, th + 0.12, hgt + 0.3,
                  col=r.choice(("stone", "stone", "stone_dark", "rock")), bevel=0.05, wobble=0.02)
        u += w + 0.02


def plaster_wall(p, axis, fixed, a0, a1, z0, H, th, doors=(), patches=2):
    """Thick cream plaster wall from a0 to a1, with door gaps (door dicts c, w, t).
    A few bare stones show through the plaster."""
    r = p.rng
    gaps = [(d["c"] - d["w"] / 2, d["c"] + d["w"] / 2) for d in doors]
    edges = [a0] + [g for gg in gaps for g in gg] + [a1]
    for i in range(0, len(edges), 2):
        g0, g1 = edges[i], edges[i + 1]
        if g1 - g0 > 0.02:
            _wbox(p, axis, fixed, (g0 + g1) / 2, 0, z0 + H / 2, g1 - g0, th, H, col="cottage_wall", bevel=0.05, jitter=0.03)
    for d in doors:                          # plaster above the door, up to the eaves
        top = z0 + d["t"] + 0.02
        if z0 + H - top > 0.05:
            _wbox(p, axis, fixed, d["c"], 0, (top + z0 + H) / 2, d["w"] + 0.02, th, z0 + H - top,
                  col="cottage_wall", bevel=0.04, jitter=0.03)
    for _ in range(patches):                 # bare stones showing through
        u = r.uniform(a0 + 0.5, a1 - 0.5)
        if any(g0 - 0.4 < u < g1 + 0.4 for g0, g1 in gaps):
            continue
        z = z0 + r.uniform(0.8, H - 0.6)
        for k in range(r.randint(2, 3)):
            _wbox(p, axis, fixed, u + r.uniform(-0.25, 0.25), r.choice((-1, 1)) * 0.0, z + r.uniform(-0.15, 0.15),
                  r.uniform(0.2, 0.32), th + 0.06, r.uniform(0.12, 0.18), col="stone", bevel=0.03)
    return gaps


def swoop_roof(p, W, D, z_eave, rise, over=0.6, col="terracotta", row=0.5, thick=0.16, sag=0.25, kick=0.55,
               segs=(6, 8), bevel=0.04, curve=2.4, flare=0.35):
    """Gable roof along X that swoops: steep at the ridge, flattening toward the
    eaves, the ridge sagging a little in the middle and kicking up at the ends.
    Rows of chunky, slightly crooked tiles. Returns the height function z(x, y)."""
    r = p.rng
    half = D / 2
    L_ = W + 2 * over

    def bend(x, u=0.0):                      # the ridge sags in the middle; the eaves stay level on the walls
        q = (2 * x / L_) ** 2
        return -sag * (1 - q) * max(0.0, 1 - u / half) + kick * q * q

    def prof(u):                             # u = horizontal distance from the ridge
        t = min(u / half, 1.3)
        z = z_eave + rise - rise * (1 - (1 - min(t, 1.0)) ** curve)
        return z - max(0.0, t - 1.0) * half * flare        # overhang keeps going down a little

    n = int((half + over) / row) + 1
    for side in (-1, 1):
        for k in range(n):
            u = (half + over) - (k + 0.5) * (half + over) / n
            u2 = u + 0.02
            slope = (prof(u) - prof(u2 + 0.05)) / 0.07
            ang = math.degrees(math.atan(slope))
            ns = r.randint(*segs)
            for si in range(ns):
                sw = L_ / ns
                x = -L_ / 2 + sw * (si + 0.5) + (r.uniform(-0.1, 0.1) if k % 2 else 0)
                du = (half + over) / n                       # horizontal step between rows
                along = du / max(0.25, math.cos(math.radians(ang))) * 1.45   # slope length + overlap
                p.box((sw + 0.04, along, thick), (x, side * u, prof(u) + bend(x, u) + thick / 2),
                      rot=(-side * ang + r.uniform(-1.2, 1.2), r.uniform(-1, 1), r.uniform(-1, 1)),
                      col=(col + "_dark") if (col == "terracotta" and r.random() < 0.18) else col,
                      bevel=bevel, jitter=0.09)
    m = int(L_ / 0.5)
    for i in range(m):                       # ridge cap
        x = -L_ / 2 + (i + 0.5) * L_ / m
        p.box((L_ / m + 0.04, 0.4, 0.2 + thick * 0.5), (x, 0, z_eave + rise + bend(x) + 0.12 - thick * 0.25), rot=(0, r.uniform(-3, 3), 0),   # sits down into the top tiles
              col=col + "_dark" if col == "terracotta" else col, bevel=0.04)
    return lambda x, y: prof(abs(y)) + bend(x, abs(y))


def gable_ends(p, W, D, z_eave, rise, th, prof_fn, col="cottage_wall"):
    """Plaster gable triangles that follow the swooping roof line."""
    half = D / 2
    for x in (-W / 2, W / 2):
        pts = [(-half, 0)]
        for i in range(31):                       # dense, so straight pieces between points stay under a curved roof
            y = -half + D * i / 30
            pts.append((y, max(0.0, prof_fn(x, y) - z_eave - 0.42)))
        pts.append((half, 0))
        p.extrude(pts, th, loc=(x, 0, z_eave), rot=(0, 0, 90), col=col, jitter=0.03)


def workshop(name="workshop", loc=(0, 0, 0), seed=0, rot_z=0.0):
    """Village workshop, 5.6 x 4.2 m, storybook style like the tavern: an open-fronted
    smithy with cream daub walls on a rough stone base, crooked timber posts, a swooping
    terracotta roof with a leaning forge chimney, a tool wall, workbench, anvil and a
    hanging sign. The open side (local -Y) faces the square."""
    W, D, H, z0, th = 5.6, 4.2, 2.4, 0.04, 0.3
    root = empty(name, loc)
    root.rotation_euler.z = math.radians(rot_z)
    win = dict(c=0.0, w=0.8, b=0.9, t=1.85, kind="window")
    walls_def = [("x", D / 2, -W / 2, W / 2, []),
                 ("y", -W / 2, -D / 2 + 1.1, D / 2, []), ("y", W / 2, -D / 2 + 1.1, D / 2, [])]
    p = Prop("shell", seed)
    r = p.rng
    for i in range(7):                                                   # plank floor, a little uneven
        p.box((W / 7 - 0.03, D - 0.1, 0.08), (-W / 2 + (i + 0.5) * W / 7, 0, z0 - 0.02), col=r.choice(("plank", "wood")), jitter=0.04, bevel=0.02)
    for (axis, fixed, a0, a1, ops) in walls_def:
        gaps = plaster_wall(p, axis, fixed, a0, a1, z0, H, th, [], patches=2)
        stone_base(p, axis, fixed, a0 - 0.15, a1 + 0.15, th, height=0.5, gaps=gaps)
    arch_window(p, "y", -W / 2, 0.9, z0 + 0.85, w=0.7, h=0.95, th=th)
    for x in (-W / 2, -W / 6, W / 6, W / 2):                             # crooked posts along the open front
        p.box((0.3, 0.3, H - 0.25), (x * 0.98, -D / 2 + 0.25, z0 + (H - 0.25) / 2), rot=(r.uniform(-2, 2), r.uniform(-2, 2), r.uniform(-4, 4)),   # tops stay under the curved eave
              col="trunk", bevel=0.06, wobble=0.03)
    p.box((W - 0.1, 0.28, 0.26), (0, -D / 2 + 0.25, z0 + H - 0.42), rot=(0, r.uniform(-1.0, 1.0), 0), col="wood_dark", bevel=0.06, wobble=0.02)
    for x in (-W / 2, W / 2):
        p.box((0.28, 0.28, H + 0.05), (x, D / 2, z0 + H / 2), rot=(r.uniform(-2, 2), r.uniform(-2, 2), 0), col="trunk", bevel=0.05, wobble=0.02)
    # inside: workbench, anvil on a stump, forge, barrel, tools on the back wall
    p.box((2.2, 0.75, 0.12), (-1.2, D / 2 - 0.75, z0 + 0.92), col="wood_dark", bevel=0.04, wobble=0.02)
    for dx in (-1.0, 1.0):
        for dy in (-0.3, 0.3):
            p.box((0.12, 0.12, 0.9), (-1.2 + dx, D / 2 - 0.75 + dy, z0 + 0.45), col="wood_dark", bevel=0.03)
    p.cyl(0.32, 0.5, (1.0, -0.2, z0 + 0.25), col="trunk", segments=8)
    p.box((0.75, 0.3, 0.22), (1.0, -0.2, z0 + 0.62), col="iron", bevel=0.05)
    p.box((0.3, 0.18, 0.14), (1.47, -0.2, z0 + 0.66), col="iron", bevel=0.04)
    p.box((1.1, 0.9, 0.8), (W / 2 - 0.95, D / 2 - 0.7, z0 + 0.4), col="stone_dark", bevel=0.08, jitter=0.05)        # forge
    p.box((0.7, 0.5, 0.1), (W / 2 - 0.95, D / 2 - 0.75, z0 + 0.82), col="ember", glow=True)
    p.cyl(0.32, 0.75, (-W / 2 + 0.55, -0.6, z0 + 0.38), col="wood", segments=9)                                     # barrel
    for i in range(4):
        x = -2.0 + i * 0.5
        p.box((0.06, 0.06, 0.75), (x, D / 2 - th / 2 - 0.06, z0 + 1.75), rot=(0, r.uniform(-8, 8), 0), col="trunk", bevel=0.02)
        if i % 2:
            p.box((0.12, 0.08, 0.26), (x, D / 2 - th / 2 - 0.08, z0 + 2.08), col="iron", bevel=0.03)
        else:
            p.box((0.26, 0.08, 0.12), (x + 0.08, D / 2 - th / 2 - 0.08, z0 + 2.05), col="iron", bevel=0.03)
    # hanging sign on the front beam: a board with an anvil shape
    sy, sz = -D / 2 + 0.25, z0 + H - 0.55                                   # hangs from the beam, below the eave
    p.box((0.05, 0.05, 0.3), (-W / 6 - 0.35, sy - 0.05, sz - 0.15), col="iron")
    p.box((0.05, 0.05, 0.3), (-W / 6 + 0.35, sy - 0.05, sz - 0.15), col="iron")
    p.box((1.0, 0.08, 0.55), (-W / 6, sy - 0.05, sz - 0.55), rot=(0, r.uniform(-4, 4), 0), col="plank", bevel=0.05, wobble=0.02)
    p.box((0.5, 0.1, 0.14), (-W / 6, sy - 0.1, sz - 0.5), col="iron", bevel=0.03)
    p.box((0.2, 0.1, 0.16), (-W / 6, sy - 0.1, sz - 0.65), col="iron", bevel=0.03)
    sh = p.build(parent=root, pivot=(0, 0, 0))
    q = Prop("roof", seed + 1)
    rise = 2.5
    prof = swoop_roof(q, W, D, z0 + H, rise, over=0.7, col="terracotta", row=0.5, thick=0.18, sag=0.3, kick=0.6,
                      segs=(6, 8), curve=2.2, flare=0.55)
    gable_ends(q, W, D, z0 + H, rise, th, prof, col="cottage_wall")
    smoke_at = chimney(q, W / 2 - 0.95, D / 2 - 0.6, z0 + H + 0.3, 3.0, seed_lean=1, smoke=False)
    rf = q.build(parent=root, pivot=(0, 0, 0), ground_shade=0)
    lean = (r.uniform(-0.1, 0.1), r.uniform(0.03, 0.08))
    for o in (sh, rf):
        wonk(o, lean=lean, twist=r.uniform(-3, 3), height=5.0)
    root["walls"] = _json.dumps(_walls_data(walls_def))
    root["footprint"] = _json.dumps([-W / 2, -D / 2, W / 2, D / 2])
    root["door"] = _json.dumps([0.0, -D / 2])
    root["smoke"] = _json.dumps([round(v, 3) for v in smoke_at])
    return root


def chimney(p, x, y, z_base, height, seed_lean=1, smoke=True):
    """Stone chimney that leans a little more the higher it goes, with a cap and
    faceted smoke puffs drifting off."""
    r = p.rng
    k = 0
    z = z_base
    while z < z_base + height:
        lean = 0.05 * k * seed_lean
        p.box((0.75 - k * 0.01, 0.75 - k * 0.01, 0.34), (x + lean, y, z + 0.17), rot=(0, r.uniform(-2, 2) - k, 0),
              col=r.choice(("stone", "stone", "stone_dark", "terracotta_dark")), bevel=0.04, jitter=0.06)
        z += 0.33
        k += 1
    top = (x + 0.05 * k * seed_lean, y, z)
    p.box((0.95, 0.95, 0.14), (top[0], y, z + 0.06), col="stone_dark", bevel=0.03)
    if smoke:
        for i, rad in enumerate((0.28, 0.4, 0.55)):
            p.blob(rad, (top[0] + 0.25 * i * seed_lean, y + 0.1 * i, z + 0.45 + i * 0.75), col="smoke",
                   subdiv=0, wobble=0.15, jitter=0.03)
    return top


def wall_lantern(p, x, y, z, nx, ny):
    """Lantern on an iron bracket, out from a wall whose outward normal is (nx, ny)."""
    p.box((0.06 + abs(nx) * 0.56, 0.06 + abs(ny) * 0.56, 0.06), (x + nx * 0.25, y + ny * 0.25, z + 0.35), col="iron", jitter=0)   # the arm points out from the wall
    lx, ly = x + nx * 0.48, y + ny * 0.48
    p.box((0.2, 0.2, 0.05), (lx, ly, z + 0.22), col="iron")
    p.cone(0.16, 0.12, (lx, ly, z + 0.3), col="iron", segments=4, rot=(0, 0, 45))
    p.box((0.16, 0.16, 0.28), (lx, ly, z + 0.05), col="window_glow", glow=True, jitter=0.02)
    p.box((0.22, 0.22, 0.05), (lx, ly, z - 0.11), col="iron")


def _walls_data(walls_def):
    walls = []
    for (axis, fixed, a0, a1, ops) in walls_def:
        for a, b in _solid_spans(a0, a1, ops):
            walls.append([a, fixed, b, fixed] if axis == "x" else [fixed, a, fixed, b])
    return walls


def tavern_v3(name="tavern", loc=(0, 0, 0), seed=0, rot_z=0.0):
    """The tavern, 9 x 7 m inside: a crooked cottage-style inn. Thick cream plaster
    on a rough stone base, timber corner posts, arched glowing windows, a stone-
    arched door with the door swung open, a lantern and a hanging sign, a swooping
    terracotta roof with a dormer, and a leaning chimney with smoke."""
    W, D, H, z0, th = 9.0, 7.0, 3.1, 0.06, 0.36
    root = empty(name, loc)
    root.rotation_euler.z = math.radians(rot_z)
    door = dict(c=-1.4, w=1.7, b=0.0, t=2.5, kind="door")
    walls_def = [("x", -D / 2, -W / 2, W / 2, [door]), ("x", D / 2, -W / 2, W / 2, []),
                 ("y", -W / 2, -D / 2, D / 2, []), ("y", W / 2, -D / 2, D / 2, [])]
    p = Prop("shell", seed)
    r = p.rng
    for i in range(int(W / 0.34)):           # plank floor
        p.box((0.33, D, 0.06), (-W / 2 + 0.17 + i * 0.34, 0, z0 - 0.03), col="plank", jitter=0.08)
    for (axis, fixed, a0, a1, ops) in walls_def:
        gaps = plaster_wall(p, axis, fixed, a0, a1, z0, H, th, [o for o in ops if o["kind"] == "door"], patches=2)
        stone_base(p, axis, fixed, a0 - 0.2, a1 + 0.2, th, gaps=gaps)
    arch_door(p, "x", -D / 2, door["c"], z0, door["w"], door["t"], th)
    for (axis, fixed, u) in (("x", -D / 2, 2.2), ("x", D / 2, -2.4), ("x", D / 2, 1.8), ("y", -W / 2, 0.2), ("y", W / 2, -1.9)):
        arch_window(p, axis, fixed, u, z0 + 1.05, w=1.0, h=1.4, th=th)
    for x in (-W / 2, W / 2):                # timber corner posts, a little crooked
        for y in (-D / 2, D / 2):
            p.box((0.34, 0.34, H - 0.2), (x, y, z0 + (H - 0.2) / 2), rot=(r.uniform(-1.5, 1.5), r.uniform(-1.5, 1.5), 0),
                  col="wood_dark", bevel=0.05)
    for y in (-D / 2, D / 2):                # top beam along the long walls
        p.box((W - 0.05, th + 0.1, 0.24), (0, y, z0 + H - 0.32), col="wood_dark", bevel=0.04)   # under the eave, not through the tiles
    p.box((0.5, 0.7, 0.2), (door["c"], -D / 2 - 0.5, -0.04), col="stone", bevel=0.04)          # door step
    wall_lantern(p, door["c"] + 1.35, -D / 2 - th / 2, z0 + 2.0, 0, -1)
    p.box((0.1, 1.3, 0.12), (-3.6, -D / 2 - 0.5, 2.75), col="iron", jitter=0)                  # sign bracket, set into the wall
    for dy in (-0.28, 0.24):                                                                      # two chains down to the sign
        p.box((0.03, 0.03, 0.22), (-3.6, -D / 2 - 0.75 + dy, 2.6), col="iron", jitter=0)
    p.box((0.08, 0.72, 0.56), (-3.6, -D / 2 - 0.75, 2.25), col="plank", bevel=0.03, jitter=0.06)
    p.cyl(0.13, 0.24, (-3.6, -D / 2 - 0.8, 2.22), rot=(0, 90, 0), col="mustard", segments=7)
    sh = p.build(parent=root, pivot=(0, 0, 0))
    q = Prop("roof", seed + 1)
    rise = 4.0
    prof = swoop_roof(q, W, D, z0 + H, rise, over=0.8)
    gable_ends(q, W, D, z0 + H, rise, th, prof)
    dx, dy = 1.0, -1.25                      # a dormer on the front slope
    zr = prof(dx, dy)
    q.box((1.5, 1.6, 1.2), (dx, dy - 0.2, zr + 0.25), col="cottage_wall", bevel=0.05)
    arch_window(q, "x", dy - 1.0, dx, zr - 0.05, w=0.7, h=0.95, th=0.2)
    for s_ in (-1, 1):
        q.box((2.0, 0.12, 1.25), (dx, dy - 0.25 + s_ * 0.45, zr + 1.05), rot=(s_ * 40, 0, 0), col="terracotta", bevel=0.03)
    smoke_at = chimney(q, W / 2 - 1.3, 1.4, z0 + H + 0.4, 3.6, seed_lean=1, smoke=False)   # the game adds live smoke
    rf = q.build(parent=root, pivot=(0, 0, 0), ground_shade=0)
    for o in (sh, rf):
        wonk(o, lean=(0.12, 0.05), twist=1.5, height=7.0)
    root["walls"] = _json.dumps(_walls_data(walls_def))
    root["footprint"] = _json.dumps([-W / 2, -D / 2, W / 2, D / 2])
    root["door"] = _json.dumps([door["c"], -D / 2])
    root["smoke"] = _json.dumps([round(v, 3) for v in smoke_at])
    return root


def quoins(p, x, y, z0, z1, sx, sy, seed_k=0):
    """Stone blocks stacked up a building corner, long and short in turn (sx, sy: which
    way the two walls run from the corner, +1 or -1)."""
    r = p.rng
    z, k = z0, seed_k
    while z < z1 - 0.15:
        h = r.uniform(0.28, 0.36)
        long_x = k % 2 == 0
        lx, ly = (0.75, 0.42) if long_x else (0.42, 0.75)
        p.box((lx, 0.14, h - 0.03), (x + sx * lx / 2, y - sy * 0.04, z + h / 2), rot=(0, 0, r.uniform(-1.5, 1.5)),
              col=r.choice(("stone", "stone", "stone_dark")), bevel=0.04, jitter=0.05)
        p.box((0.14, ly, h - 0.03), (x - sx * 0.04, y + sy * ly / 2, z + h / 2), rot=(0, 0, r.uniform(-1.5, 1.5)),
              col=r.choice(("stone", "stone", "stone_dark")), bevel=0.04, jitter=0.05)
        z += h
        k += 1


def shutters_and_box(p, axis, fixed, u, z0, w, h, out=-1, flowers=True):
    """A pair of open shutters beside a window and a flower box under it. out: which side
    the wall's outside is on (-1 or +1, along the wall's normal)."""
    r = p.rng
    for s in (-1, 1):
        _wbox(p, axis, fixed, u + s * (w / 2 + 0.3), out * 0.24, z0 + h / 2, 0.42, 0.05, h * 0.95, col="shutter", bevel=0.02, jitter=0.05)
        for zz in (z0 + h * 0.25, z0 + h * 0.75):
            _wbox(p, axis, fixed, u + s * (w / 2 + 0.3), out * 0.27, zz, 0.36, 0.03, 0.05, col="timber", jitter=0)
    if flowers:
        _wbox(p, axis, fixed, u, out * 0.36, z0 - 0.18, w + 0.2, 0.3, 0.24, col="timber", bevel=0.03)
        for i in range(int((w + 0.1) / 0.16)):
            c = r.choice(("flower_red", "flower_pink", "flower_yellow", "flower_white"))
            uu = u - w / 2 + 0.08 + i * 0.16
            pos = _wpos(axis, fixed, uu, z0 - 0.02 + r.uniform(0, 0.08), out * 0.36)
            p.blob(r.uniform(0.07, 0.1), pos, col=c, subdiv=0, wobble=0.02)
            p.blob(0.09, _wpos(axis, fixed, uu + 0.05, z0 - 0.07, out * 0.36 + r.uniform(-0.05, 0.05)), col="ivy_light", subdiv=0, wobble=0.02)


def ivy(p, x, y, z0, z1, nx, ny, spread=0.9):
    """Ivy climbing a wall from the ground: clumps of leaves thinning out as it climbs."""
    r = p.rng
    z = z0
    while z < z1:
        n = max(1, int(4 * (1 - (z - z0) / (z1 - z0)) + 1))
        for _ in range(n):
            ox = r.uniform(-spread, spread) * (1 - (z - z0) / (z1 - z0) * 0.6)
            p.blob(r.uniform(0.17, 0.27), (x + ox * abs(ny) + nx * 0.24, y + ox * abs(nx) + ny * 0.24, z + r.uniform(0, 0.2)),
                   col=r.choice(("ivy", "ivy", "ivy_light")), subdiv=0, wobble=0.05, scale=(1, 1, 0.8))
        z += 0.28


def round_window(p, axis, fixed, u, z, r_=0.38, th=0.3):
    """Round window with a cross: a timber ring and a glowing pane."""
    rot = (90, 0, 0) if axis == "x" else (90, 0, 90)
    p.cyl(r_ + 0.1, th + 0.08, _wpos(axis, fixed, u, z), rot=rot, col="timber", segments=10)
    p.cyl(r_, th + 0.12, _wpos(axis, fixed, u, z), rot=rot, col="window_glow", segments=10, glow=True, jitter=0.02)
    _wbox(p, axis, fixed, u, 0, z, r_ * 2, th + 0.16, 0.06, col="timber", jitter=0)
    _wbox(p, axis, fixed, u, 0, z, 0.06, th + 0.16, r_ * 2, col="timber", jitter=0)


def tavern(name="tavern", loc=(0, 0, 0), seed=0, rot_z=0.0):
    """The tavern, storybook v4 (style from Tina's v4 references, design our own): a stone-
    cornered ground floor of cream plaster with shuttered windows and flower boxes, a half-
    timbered upper floor that juts out over the street, a chunky board roof in rhythmic rows
    with crossed log ends at the gables, a round gable window, a stone chimney, ivy on one
    corner, a weathervane, a hanging sign and a lantern. Footprint, door and walls as before
    (9 x 7 m), so the game places it the same way."""
    W, D, H, z0, th = 9.0, 7.0, 3.0, 0.06, 0.36
    J, H2 = 0.4, 2.5                          # upper floor juts out 0.4 m front and back, 2.5 m tall
    root = empty(name, loc)
    root.rotation_euler.z = math.radians(rot_z)
    door = dict(c=-1.4, w=1.7, b=0.0, t=2.5, kind="door")
    walls_def = [("x", -D / 2, -W / 2, W / 2, [door]), ("x", D / 2, -W / 2, W / 2, []),
                 ("y", -W / 2, -D / 2, D / 2, []), ("y", W / 2, -D / 2, D / 2, [])]
    p = Prop("shell", seed)
    r = p.rng
    for i in range(int(W / 0.34)):           # plank floor
        p.box((0.33, D, 0.06), (-W / 2 + 0.17 + i * 0.34, 0, z0 - 0.03), col="plank", jitter=0.08)
    for (axis, fixed, a0, a1, ops) in walls_def:
        gaps = plaster_wall(p, axis, fixed, a0, a1, z0, H, th, [o for o in ops if o["kind"] == "door"], patches=1)
        stone_base(p, axis, fixed, a0 - 0.2, a1 + 0.2, th, height=0.5, gaps=gaps)
    for (x, y, sx, sy) in ((-W / 2, -D / 2, 1, 1), (W / 2, -D / 2, -1, 1), (-W / 2, D / 2, 1, -1), (W / 2, D / 2, -1, -1)):
        quoins(p, x + (-0.1 if sx > 0 else 0.1), y + (-0.1 if sy > 0 else 0.1), z0 + 0.5, z0 + H, sx, sy, seed_k=int(x + y))
    arch_door(p, "x", -D / 2, door["c"], z0, door["w"], door["t"], th)
    wins = (("x", -D / 2, 2.2, -1), ("x", D / 2, -2.4, 1), ("x", D / 2, 1.8, 1), ("y", -W / 2, 0.2, -1), ("y", W / 2, -1.9, 1))
    for (axis, fixed, u, out) in wins:
        arch_window(p, axis, fixed, u, z0 + 1.0, w=1.0, h=1.35, th=th)
        shutters_and_box(p, axis, fixed, u, z0 + 1.0, 1.0, 1.35, out=out, flowers=(axis == "x"))
    p.box((0.5, 0.7, 0.2), (door["c"], -D / 2 - 0.5, -0.04), col="stone", bevel=0.04)          # door step
    for i, (dx, dy) in enumerate(((0.1, -1.25), (-0.25, -1.85), (0.2, -2.45))):                 # stepping stones
        p.cyl(r.uniform(0.28, 0.36), 0.1, (door["c"] + dx, -D / 2 + dy, -0.02), col="stone", segments=7, jitter=0.05)
    wall_lantern(p, door["c"] + 1.35, -D / 2 - th / 2, z0 + 2.0, 0, -1)
    p.box((0.1, 1.3, 0.12), (-3.6, -D / 2 - 0.5, 2.75), col="iron", jitter=0)                  # sign bracket, set into the wall
    for dy in (-0.28, 0.24):
        p.box((0.03, 0.03, 0.22), (-3.6, -D / 2 - 0.75 + dy, 2.6), col="iron", jitter=0)
    p.box((0.08, 0.72, 0.56), (-3.6, -D / 2 - 0.75, 2.25), col="plank", bevel=0.03, jitter=0.06)
    p.cyl(0.13, 0.24, (-3.6, -D / 2 - 0.8, 2.22), rot=(0, 90, 0), col="mustard", segments=7)
    ivy(p, W / 2 + 0.05, -D / 2 + 0.9, z0, z0 + H + 0.3, 1, 0, spread=1.0)                     # ivy round the front right corner
    ivy(p, W / 2 - 0.8, -D / 2 - 0.05, z0, z0 + H + 0.3, 0, -1, spread=0.8)
    for i in range(5):                                                                            # firewood by the side wall
        for j in range(3 - i // 2):
            p.cyl(0.13, 1.1, (-W / 2 - 0.35 - i % 2 * 0.0, -1.2 + j * 0.28 + (i % 2) * 0.14, 0.13 + i * 0.22), rot=(90, 0, 0), col="trunk", segments=7)
            p.cyl(0.11, 1.12, (-W / 2 - 0.35, -1.2 + j * 0.28 + (i % 2) * 0.14, 0.13 + i * 0.22), rot=(90, 0, 0), col="log_end", segments=7)
    sh = p.build(parent=root, pivot=(0, 0, 0))

    # upper floor (hides with the roof when you walk in): joists, a jutting half-timbered storey
    q = Prop("roof", seed + 1)
    zu = z0 + H
    for y_side in (-1, 1):
        for i in range(int(W / 0.6) + 1):    # joist ends showing under the jetty
            q.box((0.2, J + 0.3, 0.22), (-W / 2 + 0.15 + i * (W - 0.3) / int(W / 0.6), y_side * (D / 2 + J / 2 - 0.05), zu + 0.05), col="timber", bevel=0.03)
        q.box((W + 0.3, 0.3, 0.3), (0, y_side * (D / 2 + J - 0.05), zu + 0.3), col="timber", bevel=0.04)   # sill beam
    for x_side in (-1, 1):
        q.box((0.3, D + 2 * J, 0.3), (x_side * (W / 2 - 0.05), 0, zu + 0.3), col="timber", bevel=0.04)
    Du = D + 2 * J
    up_ops = [dict(c=c, w=0.8, b=0.7, t=1.75, kind="window") for c in (-2.6, 0.3, 2.9)]
    timber_wall(q, "x", -Du / 2, -W / 2, W / 2, zu + 0.45, H2, openings=up_ops, plaster="cottage_wall", beam="timber")
    timber_wall(q, "x", Du / 2, -W / 2, W / 2, zu + 0.45, H2, openings=up_ops[:2], plaster="cottage_wall", beam="timber")
    timber_wall(q, "y", -W / 2, -Du / 2, Du / 2, zu + 0.45, H2, openings=[], plaster="cottage_wall", beam="timber")
    timber_wall(q, "y", W / 2, -Du / 2, Du / 2, zu + 0.45, H2, openings=[], plaster="cottage_wall", beam="timber")
    for c in (-2.6, 0.3, 2.9):
        shutters_and_box(q, "x", -Du / 2, c, zu + 0.45 + 0.7, 0.8, 1.05, out=-1, flowers=(c != 0.3))
    ze = zu + 0.45 + H2                      # eaves
    rise = 3.4
    prof = swoop_roof(q, W, Du, ze, rise, over=0.7, col="roof_board", row=0.3, thick=0.13, sag=0.18, kick=0.35,
                      segs=(7, 10), curve=1.7, flare=0.4, bevel=0.03)      # long thin boards in tight rows
    gable_ends(q, W, Du, ze, rise, 0.26, prof, col="cottage_wall")
    for x_side in (-1, 1):                   # half-timbering in the gables, a round window, crossed log ends at the peak
        xg = x_side * W / 2
        q.box((0.24, 0.2, rise - 0.6), (xg + x_side * 0.03, 0, ze + (rise - 0.6) / 2), col="timber", bevel=0.02)
        for s_ in (-1, 1):
            q.box((0.2, 0.2, 2.2), (xg + x_side * 0.03, s_ * 1.15, ze + 0.85), rot=(s_ * 52, 0, 0), col="timber", bevel=0.02)
        round_window(q, "y", xg, 0.0 if False else 1.25, ze + 1.2, r_=0.32, th=0.26)
        cx_, cz_, L_, th_ = xg + x_side * 0.62, ze + rise + 0.15, 2.0, math.radians(38)
        for s_ in (-1, 1):                   # two logs crossing at the ridge, their ends sticking up past it
            q.box((0.3, 0.3, L_), (cx_, 0, cz_), rot=(s_ * 38, 0, 0), col="timber", bevel=0.05)
            ey, ez = -s_ * math.sin(th_) * L_ / 2, math.cos(th_) * L_ / 2
            q.cyl(0.12, 0.04, (cx_, ey * 1.01, cz_ + ez * 1.01), rot=(s_ * 38, 0, 0), col="log_end", segments=8)
    smoke_at = chimney(q, W / 2 - 1.6, 1.3, ze + 0.6, 3.2, seed_lean=1, smoke=False)
    q.box((0.06, 0.06, 1.1), (-1.5, 0, ze + rise + 0.55), col="iron", jitter=0)               # weathervane: pole, arrow, rooster
    q.box((0.9, 0.04, 0.06), (-1.5, 0, ze + rise + 0.9), col="iron", jitter=0)
    q.cone(0.1, 0.18, (-1.05, 0, ze + rise + 0.9), rot=(0, 90, 0), col="iron", segments=4)
    q.box((0.34, 0.05, 0.26), (-1.5, 0, ze + rise + 1.2), col="iron", jitter=0)
    q.box((0.12, 0.05, 0.18), (-1.38, 0, ze + rise + 1.38), col="iron", jitter=0)
    rf = q.build(parent=root, pivot=(0, 0, 0), ground_shade=0)
    for o in (sh, rf):
        wonk(o, lean=(0.06, 0.03), twist=1.0, height=9.0)
    root["walls"] = _json.dumps(_walls_data(walls_def))
    root["footprint"] = _json.dumps([-W / 2, -D / 2, W / 2, D / 2])
    root["door"] = _json.dumps([door["c"], -D / 2])
    root["smoke"] = _json.dumps([round(v, 3) for v in smoke_at])
    return root


def hut(name="hut", loc=(0, 0, 0), seed=0, rot_z=0.0):
    """House level 1, 4.2 x 3.6 m: a small crooked cottage of cream daub on a rough
    stone base, a thick swooping thatch roof, one arched window, an arched door
    with stone surround, a stubby leaning chimney and a straw bed inside."""
    W, D, H, z0, th = 4.2, 3.6, 2.2, 0.04, 0.32
    root = empty(name, loc)
    root.rotation_euler.z = math.radians(rot_z)
    door = dict(c=0.6, w=1.2, b=0.0, t=1.95, kind="door")
    walls_def = [("x", -D / 2, -W / 2, W / 2, [door]), ("x", D / 2, -W / 2, W / 2, []),
                 ("y", -W / 2, -D / 2, D / 2, []), ("y", W / 2, -D / 2, D / 2, [])]
    p = Prop("shell", seed)
    r = p.rng
    p.box((W - 0.2, D - 0.2, 0.06), (0, 0, z0 - 0.03), col="earth", jitter=0.06)
    p.box((1.6, 1.1, 0.12), (-0.8, 0.6, z0 + 0.06), col="straw", jitter=0.1, wobble=0.02)
    p.box((0.5, 0.35, 0.18), (-1.4, 0.6, z0 + 0.15), col="cream", bevel=0.05)                 # pillow
    for (axis, fixed, a0, a1, ops) in walls_def:
        gaps = plaster_wall(p, axis, fixed, a0, a1, z0, H, th, [o for o in ops if o["kind"] == "door"], patches=1)
        stone_base(p, axis, fixed, a0 - 0.15, a1 + 0.15, th, height=0.45, gaps=gaps)
    arch_door(p, "x", -D / 2, door["c"], z0, door["w"], door["t"], th)
    arch_window(p, "y", W / 2, 0.2, z0 + 0.85, w=0.7, h=0.95, th=th)
    arch_window(p, "x", -D / 2, -1.2, z0 + 0.9, w=0.6, h=0.85, th=th)
    for x in (-W / 2, W / 2):
        for y in (-D / 2, D / 2):
            p.box((0.28, 0.28, H + 0.05), (x, y, z0 + H / 2), rot=(r.uniform(-2, 2), r.uniform(-2, 2), 0),
                  col="trunk", bevel=0.05, wobble=0.02)
    p.box((0.45, 0.55, 0.16), (door["c"], -D / 2 - 0.4, -0.03), col="stone", bevel=0.04)
    sh = p.build(parent=root, pivot=(0, 0, 0))
    q = Prop("roof", seed + 1)
    rise = 2.6
    prof = swoop_roof(q, W, D, z0 + H, rise, over=0.65, col="thatch", row=0.55, thick=0.36, sag=0.25, kick=0.45,
                      segs=(1, 1), bevel=0.16, curve=2.0, flare=0.5)
    gable_ends(q, W, D, z0 + H, rise, th, prof, col="daub")
    smoke_at = chimney(q, -W / 2 + 0.9, 0.9, z0 + H + 0.2, 2.4, seed_lean=-1, smoke=False)   # the game adds live smoke
    rf = q.build(parent=root, pivot=(0, 0, 0), ground_shade=0)
    lean = (r.uniform(-0.12, 0.12), r.uniform(0.04, 0.1))
    for o in (sh, rf):
        wonk(o, lean=lean, twist=r.uniform(-3, 3), height=5.0)
    root["walls"] = _json.dumps(_walls_data(walls_def))
    root["footprint"] = _json.dumps([-W / 2, -D / 2, W / 2, D / 2])
    root["door"] = _json.dumps([door["c"], -D / 2])
    root["smoke"] = _json.dumps([round(v, 3) for v in smoke_at])
    return root
