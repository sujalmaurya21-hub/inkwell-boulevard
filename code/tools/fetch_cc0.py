# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Download CC0 assets from Poly Haven (public domain) into assets/cc0/ with a manifest.
python -I tools/fetch_cc0.py"""
import json
import os
import urllib.request

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(ROOT, "assets", "cc0")
TEX = ["road_damaged_clean", "asphalt_02", "concrete_pavement", "square_tiles_03", "coast_sand_04", "sand_01",
       "wood_floor_deck", "white_stucco_02", "plastered_wall_04", "concrete_floor_01", "rubber_tiles", "wood_planks",
       "denim_fabric", "rough_linen", "cotton_jersey", "waffle_pique_cotton", "terrazzo_tiles", "clay_roof_tiles",
       "painted_metal_shutter", "leather_white", "terry_cloth", "checkered_pavement_tiles", "brushed_concrete"]
MOD = ["cardboard_box_01", "plastic_crate_01", "potted_plant_01", "potted_plant_02", "potted_plant_04", "planter_box_01",
       "metal_trash_can", "trashbag", "wine_bottles_01", "painted_wooden_bench", "outdoor_table_chair_set_01",
       "bar_chair_round_01", "boombox", "barrel_03", "plastic_monobloc_chair_01", "wicker_basket_01", "wooden_crate_01",
       "utility_box_01", "plastic_bottle_gallon",
       "steel_frame_shelves_01", "wooden_display_shelves_01", "food_lime_01", "food_apple_01", "street_lamp_01",
       "street_lamp_02", "fire_hydrant", "ceiling_fan", "metal_stool_01", "plastic_crate_02", "plastic_crate_03",
       "side_table_01", "planter_box_02", "planter_pot_clay", "power_box_01", "utility_box_02", "wooden_bucket_01",
       "portable_cassette_player", "coffee_table_round_01"]
UA = {"User-Agent": "asset-fetch/1.0"}


def get(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
        f.write(r.read())


def files(asset):
    req = urllib.request.Request(f"https://api.polyhaven.com/files/{asset}", headers=UA)
    return json.load(urllib.request.urlopen(req, timeout=60))


manifest = {"source": "https://polyhaven.com", "license": "CC0 1.0 Universal (public domain)", "textures": {}, "models": {}}
for t in TEX:
    fj = files(t)
    got = {}
    for key, nm in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough")):
        if key in fj and "1k" in fj[key] and "jpg" in fj[key]["1k"]:
            u = fj[key]["1k"]["jpg"]["url"]
            p = os.path.join(OUT, "textures", t, f"{nm}.jpg")
            get(u, p)
            got[nm] = os.path.relpath(p, ROOT).replace("\\", "/")
    manifest["textures"][t] = dict(url=f"https://polyhaven.com/a/{t}", files=got)
    print("tex", t, list(got))
for m in MOD:
    fj = files(m)
    g = fj.get("gltf", {}).get("1k", {}).get("gltf")
    if not g:
        print("no gltf", m)
        continue
    d = os.path.join(OUT, "models", m)
    get(g["url"], os.path.join(d, f"{m}.gltf"))
    for rel, info in (g.get("include") or {}).items():
        get(info["url"], os.path.join(d, rel))
    manifest["models"][m] = dict(url=f"https://polyhaven.com/a/{m}", gltf=os.path.relpath(os.path.join(d, f"{m}.gltf"), ROOT).replace("\\", "/"))
    print("model", m)
json.dump(manifest, open(os.path.join(OUT, "MANIFEST.json"), "w"), indent=1)
print("done")
