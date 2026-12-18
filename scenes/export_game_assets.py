"""Export game-ready GLBs: villagers (6 animatable parts) and copy all assets into site/.
Run from the repo root:  python3 scenes/export_game_assets.py
"""
import base64
import glob
import json
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import lowpoly as lp  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LOOKS = {
    "villager_1": dict(hair="hair_black", beard="hair_black", shirt="mustard", overalls="cloth_grey",
                       hat="brim", hat_col="straw", build=1.1),
    "villager_2": dict(skin="skin_tan", hair="hair_ginger", shirt="cloth_green", pants="cloth_brown", hat="none"),
    "villager_3": dict(skin="skin_deep", hair="hair_black", shirt="terracotta", pants="cream", hat="cap",
                       hat_col="cloth_blue"),
    "villager_4": dict(hair="hair_blond", shirt="cloth_blue", pants="cloth_grey", hat="hood", hat_col="cloth_brown",
                       build=0.95),
}
for name, look in LOOKS.items():
    lp.reset()
    root = lp.person("villager", (0, 0, 0), seed=len(name), **look)
    lp.export_glb(os.path.join(ROOT, "assets", "characters", f"{name}.glb"), [root])

def glb_to_gltf_json(src, dst):
    """GLB -> glTF JSON with the binary embedded as base64. Same model, but a plain
    .json file, which every host serves (the artifact preview refuses .glb)."""
    data = open(src, "rb").read()
    jlen = struct.unpack("<I", data[12:16])[0]
    gltf = json.loads(data[20:20 + jlen])
    off = 20 + jlen
    blen = struct.unpack("<I", data[off:off + 4])[0]
    binary = data[off + 8:off + 8 + blen]
    gltf["buffers"][0]["uri"] = "data:application/octet-stream;base64," + base64.b64encode(binary).decode()
    with open(dst, "w") as f:
        json.dump(gltf, f, separators=(",", ":"))


# buildings (root empty carries walls, footprint and door as glTF extras) and the hearth
for name, fn in (("tavern", lp.tavern), ("hut", lp.hut), ("workshop", lp.workshop)):
    lp.reset()
    root = fn(name, (0, 0, 0), seed={"tavern": 3, "hut": 4, "workshop": 6}[name])
    lp.export_glb(os.path.join(ROOT, "assets", "buildings", f"{name}.glb"), [root])
lp.reset()
lp.export_glb(os.path.join(ROOT, "assets", "props", "hearth.glb"), [lp.hearth((0, 0, 0), seed=1)])
lp.reset()
lp.export_glb(os.path.join(ROOT, "assets", "props", "barrel.glb"), [lp.barrel((0, 0, 0))])
lp.reset()
lp.export_glb(os.path.join(ROOT, "assets", "props", "storehouse.glb"), [lp.storehouse((0, 0, 0), seed=5)])

# write every model the game uses into the web folder as glTF JSON
for old in glob.glob(os.path.join(ROOT, "site", "assets", "*", "*.glb")):
    os.remove(old)
for src in glob.glob(os.path.join(ROOT, "assets", "*", "*.glb")):
    rel = os.path.relpath(src, os.path.join(ROOT, "assets"))[:-4] + ".json"
    dst = os.path.join(ROOT, "site", "assets", rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    glb_to_gltf_json(src, dst)
    print("site/assets/" + rel)
