"""Convert non-character GLBs to web assets. Villagers use scenes/atelier/atelier.py.
Buildings and props are being rebuilt with the new kit pipeline (see roadmap.md).
Run from the repo root:  python3 scenes/export_game_assets.py
"""
import base64
import glob
import json
import os
import struct
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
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


# Buildings and props: removed in the 3D restart (2026-12-19). The game draws clay placeholders from
# site/assets/placeholders.json until the new kit buildings are exported.

# write every model the game uses into the web folder as glTF JSON
for old in glob.glob(os.path.join(ROOT, "site", "assets", "*", "*.glb")):
    os.remove(old)
for src in glob.glob(os.path.join(ROOT, "assets", "*", "*.glb")):
    if os.path.basename(os.path.dirname(src)) == "characters":
        continue
    rel = os.path.relpath(src, os.path.join(ROOT, "assets"))[:-4] + ".json"
    dst = os.path.join(ROOT, "site", "assets", rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    glb_to_gltf_json(src, dst)
    print("site/assets/" + rel)
