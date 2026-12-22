"""The building kit as a Blender asset library: every material and every part of tools/shops.py, ready to drag in.

Run: python3 tools/kit_library.py /tmp/kit     (needs the maps from tools/shop_textures.py and tools/shop_signs.py)
Writes together-kit.blend and blender_assets.cats.txt. Both go into one folder; in Blender: Preferences, File Paths, Asset Libraries, add that folder.
"""
import os
import sys
import uuid
from math import pi

import bpy
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shops as S
from shops import T

OUT = os.path.abspath(sys.argv[1])
CATS = ['Materials', 'Wood', 'Stone and brick', 'Doors and windows', 'Roofs', 'Metal and machines', 'Signs', 'Tools and props', 'Plants']
IDS = {c: str(uuid.uuid5(uuid.NAMESPACE_URL, 'together-kit/' + c)) for c in CATS}
WALL = T()                                                # a wall along x, its outside facing -y


def roof(k):
    R = S.Swoop(1.7, .6, 0, 2.1)
    S.swoop_roof(k, R, -2, 2, T())


def quoin(k): k.quoins(0, 0, 1, -1, 0, 2.5)


# catalogue, name, what it is good for, how it is built
PARTS = [
    ('Wood', 'Beam 1 m', 'Worn edges, runs along x', lambda k: k.box((1, .22, .22), T(0, 0, .11), ch=.04)),
    ('Wood', 'Beam 3 m', 'Bows a little, runs along x', lambda k: k.box((3, .24, .24), T(0, 0, .12), ch=.04)),
    ('Wood', 'Post 2.5 m', 'Stands on a stone foot', lambda k: (k.box((.22, .22, 2.4), T(0, 0, 1.36), ch=.04), k.block((.42, .42, .24), T(0, 0, .12)))),
    ('Wood', 'Brace', 'Between post and beam', lambda k: k.beam((0, 0, 0), (.6, 0, .6), .13, .13)),
    ('Wood', 'Board wall 2 x 2.5 m', 'Boards standing up', lambda k: k.prism([(-1, 0), (1, 0), (1, 2.5), (-1, 2.5)], .10, WALL, 'boards', 'up')),
    ('Wood', 'Log', 'With cut ends', lambda k: k.log((-.6, 0, .16), (.6, 0, .16), .16)),
    ('Wood', 'Rail fence 2 m', 'Set end to end, every 2 m; the left post hides the next one', lambda k: S.rail_fence(k)),
    ('Wood', 'Rail fence gate', 'Stands open, 1.5 m between the posts', lambda k: S.gate(k)),
    ('Wood', 'Picket fence 2 m', 'Chipped teal pickets, for gardens', lambda k: S.fence(k, (((-1, 0), (1, 0)),))),
    ('Stone and brick', 'Plinth 3 x 2 m', 'House base, corners worn round', lambda k: k.plinth(-1.5, -1, 1.5, 1, .5)),
    ('Stone and brick', 'Corner stones 2.5 m', 'Long and short stones up a corner', quoin),
    ('Stone and brick', 'Stone block', 'One dressed stone', lambda k: k.block((.5, .4, .35), T(0, 0, .175))),
    ('Stone and brick', 'Brick chimney', 'Corbelled top and clay pot; sink it into the roof', lambda k: k.chimney(0, 0, 0, 2.4)),
    ('Doors and windows', 'Arched door with steps', 'Origin on the floor, 46 cm above the ground', lambda k: k.door(WALL, 0, .46, 1.06, 2.06)),
    ('Doors and windows', 'Window', 'Glows', lambda k: k.window(WALL, 0, 0, 1, 1)),
    ('Doors and windows', 'Window with shutters', 'Chipped teal paint', lambda k: k.window(WALL, 0, 0, 1, 1, 2, 2, True)),
    ('Doors and windows', 'Porthole', 'Copper ring', lambda k: k.porthole(WALL, 0, 0, .34)),
    ('Doors and windows', 'Shop window with goods', 'Stands out 46 cm from the wall', lambda k: S.display(k, WALL, 0, 0, 1.7, 1.22)),
    ('Doors and windows', 'Awning', 'Tiled, over a shop window', lambda k: S.awning(k, WALL, 0, 0, 2.3, .84)),
    ('Roofs', 'Swooping roof 4 m', 'With bargeboards and ridge tiles; wall 3.4 m wide', roof),
    ('Roofs', 'Lean-to roof', 'From a wall down to posts', lambda k: S.lean_roof(k, 0, 2.2, -1.5, 1.5, .8, 0)),
    ('Metal and machines', 'Boiler', 'On two stone saddles', lambda k: S.boiler(k, 0, 0, .74, 1.2, .36)),
    ('Metal and machines', 'Gear', 'Turns round y', lambda k: k.gear(.5, 12, .10, T(), 'copper', .7)),
    ('Metal and machines', 'Flywheel', 'Turns round y', lambda k: k.wheel(.46, .09, T())),
    ('Metal and machines', 'Pipe with elbow', 'Brass fitting on the bend', lambda k: k.pipe([(0, 0, 0), (0, 0, .9), (.7, 0, .9)], .06)),
    ('Metal and machines', 'Stovepipe', 'Rusty iron, copper cap', lambda k: (k.pipe([(0, 0, 0), (0, 0, 1.6)], .11, 'iron', 9), k.lathe([(.13, 0), (.13, .05), (.21, .20), (.21, .27), (.13, .27)], T(0, 0, 1.57), 'copper', 10))),
    ('Metal and machines', 'Wall lamp', 'Glows; add a warm point light in front', lambda k: k.lamp(WALL, 0, 0)),
    ('Metal and machines', 'Weathervane', 'For the ridge', lambda k: S.vane(k, 0, 0, 0)),
    ('Signs', 'Sign Knot & Plank', 'Wood workshop', lambda k: k.signboard(WALL, 3.5, .60, 0)),
    ('Signs', 'Sign Crank & Spanner', 'Tool shop', lambda k: k.signboard(WALL, 4.1, .56, 1)),
    ('Signs', 'Sign Kettle & Keg', 'Tavern', lambda k: k.signboard(WALL, 3.2, .56, 0, 'tavernsign', 1)),
    ('Tools and props', 'Axe', '', lambda k: S.axe(k, T(), .84)),
    ('Tools and props', 'Hammer', '', lambda k: S.hammer(k, T(), .74)),
    ('Tools and props', 'Wrench', '', lambda k: S.wrench(k, T(), .56, 'steel')),
    ('Tools and props', 'Saw', '', lambda k: S.saw_tool(k, T(), .78)),
    ('Tools and props', 'Shovel', '', lambda k: S.shovel(k, T(), 1.05)),
    ('Tools and props', 'Barrel', '', lambda k: k.barrel(0, 0, 0, .32, .78)),
    ('Tools and props', 'Gold coin', '32 cm, reads from the game camera', None),
    ('Plants', 'Grass clump', '', lambda k: k.tuft(0, 0, .05, .42, 7, 'grass')),
    ('Plants', 'Broad leaves', '', lambda k: k.tuft(0, 0, .05, .46, 8, 'broad')),
    ('Plants', 'Violet flower', '', lambda k: k.flower(0, 0, .05, .38)),
    ('Plants', 'Ivy 2.5 m', 'Climbs a wall', lambda k: k.ivy([(0, -.01, 0), (.06, -.01, .8), (-.08, -.01, 1.6), (.05, -.01, 2.5)], (0, -1, 0), .08, .16, .17)),
]
NOTES = {'boards': 'Planks', 'timber': 'Dark beams', 'door': 'Door wood', 'stone': 'Field stone', 'block': 'Dressed stone', 'brick': 'Old brick', 'plaster': 'Cream plaster', 'roof': 'Roof tiles',
         'clay': 'Clay pot and ridge', 'paint': 'Chipped teal paint', 'copper': 'Copper with patina', 'iron': 'Rusty iron', 'brass': 'Brass', 'steel': 'Steel', 'endgrain': 'Cut wood end', 'glow': 'Window glow',
         'dark': 'Dark inside', 'rope': 'Rope', 'sign': 'Name boards', 'tavernsign': 'Tavern name board', 'softcopper': 'Clean copper', 'lit': 'Lamp-lit plaster', 'gold': 'Coin gold', 'leaf': 'Leaf', 'sprout': 'Young leaf', 'petal': 'Violet petal'}


def tag(block, cat, text):
    block.asset_mark()
    d = block.asset_data; d.catalog_id = IDS[cat]; d.description = text; d.author = 'Together'
    d.tags.new('together'); d.tags.new(cat.lower())


def build(name, make, mats, i):
    if make is None: k = S.coin(); k.pivots = {'shell': S.Vector((0, 0, 5))}; k.parts = [('shell', *p[1:]) for p in k.parts]
    else: k = S.Kit(100 + i); make(k)
    lift = k.pivots['shell'].copy()
    for n in k.pivots:                                    # one object per part, moving bits included
        k.parts = [('shell', *p[1:]) for p in k.parts]
    k.pivots, k.hooks = {'shell': lift}, {}
    root = S.to_blender(k, 'part', mats); o = root.children[0]
    o.parent = None; bpy.data.objects.remove(root)
    o.name = o.data.name = name; o.location = (0, 0, 0)
    return o


def picture(sc, cam, objects, path):
    """A small portrait: only this part, framed."""
    for o in sc.objects:
        if o.type == 'MESH': o.hide_render = o not in objects
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in objects for v in o.data.vertices]
    lo, hi = (S.Vector([f(p[i] for p in pts) for i in range(3)]) for f in (min, max))
    d = S.Vector((-.5, -.95, .42)).normalized()
    cam.location = (lo + hi) / 2 + d * max(.35, (hi - lo).length) * 1.72; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S.stage(False)
    sc = bpy.context.scene; ground = bpy.context.object; ground.name = 'Ground'
    mats = S.materials('library'); col = bpy.data.collections
    made, x, row = [], {c: 0 for c in CATS}, {c: -i * 5.5 for i, c in enumerate(CATS)}
    where = {}
    for c in CATS: where[c] = col.new(c); sc.collection.children.link(where[c])
    def place(o, cat, text):
        for q in list(o.users_collection): q.objects.unlink(o)
        where[cat].objects.link(o)
        w = [v.co.x for v in o.data.vertices]; z = min(v.co.z for v in o.data.vertices)
        o.location = (x[cat] - min(w), row[cat], max(0, -z) if cat not in ('Stone and brick', 'Doors and windows') or z > -.3 else 0); x[cat] += max(w) - min(w) + .7
        made.append((o, cat, text))
    for i, (m, text) in enumerate(NOTES.items()):          # a worn block of every material
        k = S.Kit(300 + i); k.box((.9, .9, .9), T(0, 0, .45), m, .06, .006)
        root = S.to_blender(k, 'swatch', mats); o = root.children[0]; o.parent = None; bpy.data.objects.remove(root)
        o.name = o.data.name = 'Swatch ' + text; place(o, 'Materials', text)
    for i, (cat, name, text, make) in enumerate(PARTS): place(build(name, make, mats, i), cat, text)
    for m, text in NOTES.items(): mats[m].name = text; tag(mats[m], 'Materials', text)
    for c in CATS:                                         # a name in front of every row
        t = bpy.data.objects.new('Label ' + c, bpy.data.curves.new(c, 'FONT')); t.data.body = c; t.data.size = .5; t.data.extrude = .02
        t.location, t.rotation_euler = (-5.5, row[c], 0), (pi / 2, 0, 0); where[c].objects.link(t)
    cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50
    sc.render.resolution_x = sc.render.resolution_y = 160; sc.cycles.samples = 16; sc.render.film_transparent = True
    by = {text: m for m, text in NOTES.items()}
    shots = []
    for i, (o, cat, text) in enumerate(made):
        png = os.path.join(OUT, f'_{i:02}.png'); picture(sc, cam, [o], png); shots.append(png)
        who = mats[by[text]] if cat == 'Materials' else o
        if cat != 'Materials': tag(o, cat, text)
        with bpy.context.temp_override(id=who): bpy.ops.ed.lib_id_load_custom_preview(filepath=png)
    sheet = Image.new('RGB', (160 * 10, 160 * ((len(shots) + 9) // 10)), (206, 190, 170))
    for i, p in enumerate(shots): im = Image.open(p).convert('RGBA'); sheet.paste(im, (i % 10 * 160, i // 10 * 160), im); os.remove(p)
    sheet.save(os.path.join(OUT, 'kit-overview.jpg'), quality=90)
    for o in sc.objects: o.hide_render = False
    sc.render.film_transparent = False; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    for im in list(bpy.data.images):                       # packed as webp: the file stays small
        if im.source != 'FILE' or not im.filepath: continue
        web = os.path.join(OUT, '_' + im.name.split('.')[0] + '.webp'); Image.open(bpy.path.abspath(im.filepath)).convert('RGB').save(web, quality=94, method=4)
        cs = im.colorspace_settings.name; im.filepath = web; im.reload(); im.colorspace_settings.name = cs; im.pack(); os.remove(web)
    here = os.path.dirname(os.path.abspath(__file__))
    for f in ('shops.py', 'kit_library.py'): bpy.data.texts.new(f).write(open(os.path.join(here, f)).read())
    for s in bpy.data.screens:
        for a in s.areas:
            for v in a.spaces:
                if v.type == 'VIEW_3D': v.shading.type = 'RENDERED'; v.overlay.show_relationship_lines = False
    with open(os.path.join(OUT, 'blender_assets.cats.txt'), 'w') as f:
        f.write('VERSION 1\n\n' + ''.join(f'{IDS[c]}:Together/{c}:Together-{c}\n' for c in CATS))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'together-kit.blend'), compress=True)
    print('KIT', len(NOTES), 'materials,', len(PARTS), 'parts')


main()
