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


def _link(obj, parent=None):
    bpy.context.scene.collection.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def flat_material():
    """The one shared material: vertex colour 'Col' -> matte Principled BSDF."""
    m = bpy.data.materials.get("TogetherFlat")
    if m:
        return m
    m = bpy.data.materials.new("TogetherFlat")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    attr = nt.nodes.new("ShaderNodeVertexColor")
    attr.layer_name = "Col"
    nt.links.new(attr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85
    for name in ("Specular IOR Level", "Specular"):
        if name in bsdf.inputs:
            bsdf.inputs[name].default_value = 0.2
            break
    return m


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    e.empty_display_size = 0.3
    return _link(e, parent)


# ---------------------------------------------------------------------------
# Prop builder: add coloured parts, then build() one flat-shaded object
# ---------------------------------------------------------------------------
class Prop:
    """Collects parts into one mesh. Every part gets its colour painted per face.

    jitter: random brightness per face (0.03 to 0.06 gives the hand-made facet look)
    top:    optional second colour for upward faces (grass on rocks, snow, moss)
    """

    def __init__(self, name, seed=0):
        self.name = name
        self.rng = random.Random(seed)
        self.bm = bmesh.new()

    # -- internals ---------------------------------------------------------
    def _finish(self, bm, col, jitter, top, top_min, wobble):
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
            taper=1.0, jitter=0.04, top=None, top_min=0.7, wobble=0.0):
        """Box centred on loc. taper < 1 shrinks the top face (trunks, roofs, legs)."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            f = taper if v.co.z > 0 else 1.0
            v.co = Vector((v.co.x * size[0] * f, v.co.y * size[1] * f, v.co.z * size[2]))
        self._bevel(bm, bevel)
        self._xform(bm, loc, rot)
        return self._finish(bm, col, jitter, top, top_min, wobble)

    def cyl(self, r, depth, loc=(0, 0, 0), rot=(0, 0, 0), col="wood", r2=None,
            segments=7, bevel=0.0, jitter=0.04, top=None, top_min=0.7, wobble=0.0):
        """Low-segment cylinder (5 to 8 sides). r2=0 makes a cone."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments,
                              radius1=r, radius2=r if r2 is None else r2, depth=depth)
        self._bevel(bm, bevel)
        self._xform(bm, loc, rot)
        return self._finish(bm, col, jitter, top, top_min, wobble)

    def cone(self, r, depth, loc=(0, 0, 0), rot=(0, 0, 0), col="pine", segments=7, **kw):
        return self.cyl(r, depth, loc, rot, col, r2=0.0, segments=segments, **kw)

    def blob(self, r, loc=(0, 0, 0), col="leaf", scale=(1, 1, 1), subdiv=1,
             wobble=0.12, rot=(0, 0, 0), jitter=0.05, top=None, top_min=0.7, flat_bottom=False):
        """Faceted ball (icosphere, subdiv 1 or 2) for canopies, bushes, boulders."""
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
        for v in bm.verts:
            v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))
            v.co += Vector((self.rng.uniform(-1, 1) for _ in range(3))) * (wobble * r)
            if flat_bottom and v.co.z < -0.35 * r * scale[2]:
                v.co.z = -0.35 * r * scale[2]
        self._xform(bm, loc, rot)
        return self._finish(bm, col, jitter, top, top_min, 0.0)

    # -- output ----------------------------------------------------------------
    def build(self, loc=(0, 0, 0), pivot=None, parent=None, rot_z=0.0):
        """Make the object. pivot: world point that becomes the origin (joints).
        Default origin is the bottom centre, so props sit on the ground at loc."""
        bm = self.bm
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
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = False
        me.materials.append(flat_material())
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
    return p.build(loc)


def pine(loc=(0, 0, 0), height=2.4, tiers=3, seed=0, col="pine", rot_z=None):
    p = Prop("pine", seed)
    r = p.rng
    trunk_h = height * 0.32
    p.cyl(height * 0.035, trunk_h, (0, 0, trunk_h / 2), col="trunk", segments=5)
    z = trunk_h * 0.75
    tier_h = (height - z) / (tiers * 0.72)
    for i in range(tiers):
        k = 1.0 - i / (tiers + 0.6)
        p.cone(height * 0.2 * k, tier_h * k, (0, 0, z + tier_h * k / 2),
               rot=(r.uniform(-4, 4), r.uniform(-4, 4), r.uniform(0, 60)),
               col=col, segments=r.choice((6, 7)), jitter=0.06)
        z += tier_h * k * 0.62
    return p.build(loc, rot_z=r.uniform(0, 360) if rot_z is None else rot_z)


def round_tree(loc=(0, 0, 0), height=2.2, seed=0, col="leaf"):
    p = Prop("round_tree", seed)
    r = p.rng
    trunk_h = height * 0.55
    p.cyl(height * 0.045, trunk_h, (0, 0, trunk_h / 2), col="trunk", segments=5, r2=height * 0.03)
    p.box((0.04, 0.04, 0.35), (0.12, 0, trunk_h * 0.62), rot=(0, 40, 0), col="trunk")
    rad = height * 0.26
    for i in range(r.choice((2, 3))):
        a = r.uniform(0, math.tau)
        off = (math.cos(a) * rad * 0.5 * (i > 0), math.sin(a) * rad * 0.5 * (i > 0))
        p.blob(rad * (1.0 if i == 0 else 0.75), (off[0], off[1], height - rad * (1.0 + 0.35 * i)),
               col=col, wobble=0.08)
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
def studio(bg="backdrop", key_energy=4.0, warm=True, shadow_softness=8.0):
    """Soft studio light matching the references: warm key from upper left front,
    cool sky fill, flat backdrop colour. Same values are mirrored in the game
    (see style/STYLE.md, Lighting)."""
    sc = bpy.context.scene
    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    bgn = world.node_tree.nodes["Background"]
    bgn.inputs["Color"].default_value = color(bg)
    bgn.inputs["Strength"].default_value = 0.55  # low ambient = readable facets
    sc.world = world

    def sun(name, rot, energy, col, angle):
        d = bpy.data.lights.new(name, "SUN")
        d.energy = energy
        d.color = color(col)[:3]
        d.angle = math.radians(angle)
        o = bpy.data.objects.new(name, d)
        o.rotation_euler = [math.radians(a) for a in rot]
        return _link(o)

    sun("key", (50, 0, -35), key_energy, "#fff0dc" if warm else "#ffffff", shadow_softness)
    sun("fill", (65, 0, 145), key_energy * 0.25, "#cfdcff", 30)
    return sc


def iso_camera(target=(0, 0, 0.5), dist=9.0, elev=32.0, azim=-40.0, lens=50.0, ortho=None):
    """3/4 diorama view. ortho=size switches to orthographic (matches a game camera)."""
    t = Vector(target)
    e, a = math.radians(elev), math.radians(azim)
    pos = t + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
    cam = bpy.data.cameras.new("cam")
    cam.lens = lens
    if ortho:
        cam.type = "ORTHO"
        cam.ortho_scale = ortho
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
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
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
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True,
                              export_apply=True, export_yup=True)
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
    p.cone(0.02, 0.05, (cx_, 0, H_ + 0.2), col="mustard", segments=5, jitter=0)
    bxy = r.uniform(0.3, 0.6), r.uniform(-0.15, 0.15)
    p.box((0.32, 0.22, 0.03), (bxy[0], bxy[1], H_ + 0.015), col="wood",
          rot=(0, 0, r.uniform(-15, 15)))  # bread board
    p.blob(0.1, (bxy[0], bxy[1], H_ + 0.08), col="hair_blond", scale=(1.5, 0.9, 0.7), subdiv=1, wobble=0.05)
    return p.build(loc)
