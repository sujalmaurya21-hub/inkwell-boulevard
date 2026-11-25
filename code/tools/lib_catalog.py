# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Regenerate library/CATALOG.md and library/LIST.md from the data (cast JSON, animal JSON, set modules, set checks).
    .venv/Scripts/python -I code/tools/lib_catalog.py
"""
import ast
import glob
import json
import os

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
LIB = os.path.join(ROOT, "library")
SETS_DIR = os.path.join(ROOT, "code", "engine", "sets")
GROUPS = [("street", "STREET"), ("beach_gym", "BEACH / GYM"), ("city", "CITY"), ("law", "LAW (generic uniforms, no insignia)"),
          ("swamp_marina", "SWAMP / MARINA"), ("rich_party", "RICH / PARTY"), ("crowd", "CROWD")]
LIB_SETS = ["marina", "gas_station", "beach_boulevard", "airboat_dock", "pawn_shop", "motel_pool_day", "hotel_lobby", "diner",
            "nightclub", "car_interior", "apartment", "rooftop_party", "police_station", "bank_lobby", "mansion_pool",
            "stripmall_lot", "beach_court", "icecream_street", "trailer_park", "garage"]
FILM_SETS = ["liquor_day", "liquor_interior", "beach_gym", "beach_extra", "causeway", "motel_night"]


def cast():
    out = []
    for f in sorted(glob.glob(os.path.join(LIB, "cast", "*.json"))):
        out.append(json.load(open(f, encoding="utf-8")))
    return out


def core():
    return [json.load(open(os.path.join(LIB, "core", i + ".json"), encoding="utf-8"))
            for i in ("ray", "nova", "clerk", "cop", "extra1", "extra2", "extra3")]


def dir_mb(*paths, skip=()):
    n = 0
    for p in paths:
        for f in (glob.glob(p) if any(c in p for c in "*?") else [p]):
            if os.path.isfile(f):
                n += os.path.getsize(f)
            for r, ds, fs in os.walk(f):
                ds[:] = [d for d in ds if d not in skip]
                n += sum(os.path.getsize(os.path.join(r, x)) for x in fs)
    return n / 1e6


def animals():
    return [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(os.path.join(LIB, "animals", "*.json")))]


def set_info(sid):
    path = os.path.join(SETS_DIR, sid + ".py")
    doc, spots = "", []
    if os.path.exists(path):
        tree = ast.parse(open(path, encoding="utf-8").read())
        doc = (ast.get_docstring(tree) or "").split("\n\n")[0].replace("\n", " ")
        for node in tree.body:
            if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "SPOTS" for t in node.targets):
                if isinstance(node.value, ast.Dict):
                    spots = [k.value for k in node.value.keys if isinstance(k, ast.Constant)]
    times = {}
    for t in ("day", "golden", "night"):
        p = os.path.join(LIB, "_gen", "sets", sid, f"{t}_check.json")
        if os.path.exists(p):
            times[t] = json.load(open(p, encoding="utf-8"))
    return doc, spots, times


def rt(times):
    if not times:
        return "-"
    parts = []
    for cam in ("wide", "medium", "close"):
        v = [times[t][cam]["render_s_50pct"] for t in times if cam in times[t]]
        parts.append(f"{cam} {min(v):.1f}-{max(v):.1f} s" if len(set(v)) > 1 else f"{cam} {v[0]:.1f} s")
    issues = sum(len(times[t][c]["issues"]) for t in times for c in times[t])
    return " · ".join(parts) + ("" if not issues else f" · {issues} check issue(s)")


def look(j):
    return ", ".join(t for t in j.get("tags", []) if t not in (j.get("group"), "man", "woman"))


def main():
    C, A = cast(), animals()
    K = core()
    CORE, EXTRAS = [j for j in K if j["group"] == "core"], [j for j in K if j["group"] == "extra"]
    L = ["# Library catalogue", "",
         "Pick a cast and a set for any story. Everything here is our own design, in the same family as the core cast (Ray,",
         "Nova, the Clerk, the Cop, extra1-3): disc heads with the plum ink outline, bean bodies, line limbs, facegen faces, the",
         "same pose()/walk/acting layer, light rig and grade. Regenerate this file with `code/tools/lib_catalog.py`.", "",
         f"**Built:** {len(C) + len(CORE)} characters ({len(C)} library + {len(CORE)} core) + {len(EXTRAS)} extras · {len(A)} animals · "
         f"{len(LIB_SETS) + len(FILM_SETS)} sets ({len(LIB_SETS)} new + the {len(FILM_SETS)} film sets with a time switch), each in "
         "day / golden / night with 3 tested cameras.", "",
         "Contact sheets: [`contact_cast.jpg`](contact_cast.jpg) (all characters and animals) · [`contact_sets.jpg`](contact_sets.jpg) "
         "(every set and time).", "",
         "## How to use", "```python",
         "import bpy, char, sets, libprops, animals",
         'info = sets.load("marina", time="golden")            # day | golden | night (also the 6 film sets)',
         'fig = char.Figure.from_library("small_boss")         # library/cast/small_boss.json',
         'sp = info["spots"]["dock_main"]',
         'fig.pose(loc=sp["loc"], yaw=sp["yaw"], weight=0.6, hands={"R": "rest", "L": "hip"})',
         'sig = fig.spec["lib"]["signature"]["prop"]            # the signature prop, held in the right hand',
         'prop = libprops.make(sig, "sig", None); grip, rot = libprops.hold(sig)',
         'fig.pose(loc=sp["loc"], yaw=sp["yaw"], hands={"R": fig.M["body"] @ grip, "L": "hip"}, hand_props={"R": (prop, rot)})',
         'dog = animals.Animal.from_library("small_dog").pose(loc=(1, 2, 0), yaw=0.3, walk=0.25, t=frame)',
         'sets.camera(bpy.context.scene, info, "medium")       # wide | medium | close (tested)', "```",
         "New character: write `library/cast/<id>.json` → `code/tools/libgen.py <id>` (faces, hair map, clothing, prints) →",
         "`code/engine/lib_sheet.py -- <id>` + `code/tools/lib_compose.py cast <id>` (sheet) → `code/engine/lib_check.py -- --render <id>`",
         "(checks + 2 s walk at 30 fps) → `code/tools/lib_walkvideo.py <id>`. Line-up: `code/engine/lib_lineup.py` (animals: `anim:<id>`).", "",
         "Checks run on every character over 60 walk frames: no limb through the body, no floating or buried hand, every",
         "visible part outlined, no hair through a hat (all clean; rerun with `code/engine/lib_check.py -- <id>`, add `--render` and",
         "`code/tools/lib_walkvideo.py <id>` for a 2 s walk test video). Same-show proof, shipped in [`proofs/`](proofs/):",
         "`proofs/lineup_01..10_day.jpg` (every library character, 5 at a time, next to Ray and Nova on the beach boulevard),",
         "`proofs/lineup_11_day.jpg` (the animals) and `proofs/regression_short07.jpg` (Short 07 frames before | after a",
         "library change: unchanged).", "",
         f"## CORE CAST ({len(CORE)}) + EXTRAS ({len(EXTRAS)})", "",
         "The cast of the Short 07 example, defined in `code/engine/char.py` (`CAST`), catalogue data in `library/core/<id>.json`.",
         'Load them like any library character: `char.Figure.from_library("ray")` (or `shortkit.cast("ray")` in a shot module).', "",
         "| Sheet | id | Name | Role | Personality | Look |", "|---|---|---|---|---|---|"]
    for j in CORE + EXTRAS:
        L.append(f"| ![](sheets/{j['id']}.jpg) | `{j['id']}` | {j['name']} | {j['role']} | {j['personality']} | {', '.join(j['tags'])} |")
    L.append("")
    for g, title in GROUPS:
        rows = [j for j in C if j.get("group") == g]
        if not rows:
            continue
        L += [f"## {title} ({len(rows)})", "", "| Sheet | id | Name | Role | Personality | Look | Signature |", "|---|---|---|---|---|---|---|"]
        for j in rows:
            L.append(f"| ![](sheets/{j['id']}.jpg) | `{j['id']}` | {j['name']} | {j.get('role', '')} | {j.get('personality', '')} | "
                     f"{look(j)} | {j.get('signature', {}).get('desc', '')} |")
        L.append("")
    L += [f"## ANIMALS ({len(A)})", "", "`code/engine/animals.py`: `Animal.from_library(id).pose(loc, yaw, walk=phase|None, t=frame, head_turn)`.",
          "The small dog is also a held prop (`libprops.make(\"small_dog\")`, Pearl Ashby's signature).", "",
          "| Sheet | id | Name | Kind | Personality |", "|---|---|---|---|---|"]
    for a in A:
        L.append(f"| ![](sheets/anim_{a['id']}.jpg) | `{a['id']}` | {a['name']} | {a['kind']} | {a.get('personality', '')} |")
    L += ["", f"## SETS ({len(LIB_SETS)} new)", "",
          "`sets.load(id, time)`; every set has marked spots (`info['spots']`, MAIN = the spot the checker uses) and 3 cameras",
          "checked at day, golden and night (`code/engine/set_check.py`: lens blocked, head cut, head hidden, face above the caption",
          "band). Render time per frame at 50 % (Eevee, 16 samples, this PC; first frame of a run includes shader compile).", "",
          "| Sheets (wide / medium / close: day · golden · night) | id | Reads as | Spots | Render s / frame at 50 % |", "|---|---|---|---|---|"]
    for sid in LIB_SETS + FILM_SETS:
        if sid == FILM_SETS[0]:
            L += ["", f"## FILM SETS with the time switch ({len(FILM_SETS)})", "",
                  "The Short 07 sets, wrapped by `code/engine/sets/film_sets.py` (their own modules are untouched).", "",
                  "| Sheets | id | Spots | Render s / frame at 50 % |", "|---|---|---|---|"]
        doc, spots, times = set_info(sid)
        imgs = " ".join(f"![](sheets/set_{sid}_{t}.jpg)" for t in ("day", "golden", "night")
                        if os.path.exists(os.path.join(LIB, "sheets", f"set_{sid}_{t}.jpg")))
        if sid in FILM_SETS:
            import importlib.util
            spec = importlib.util.spec_from_file_location("fs", os.path.join(SETS_DIR, "film_sets.py"))
            src = open(os.path.join(SETS_DIR, "film_sets.py"), encoding="utf-8").read()
            seg = src.split(f'"{sid}": dict(')[1].split("cams=")[0]
            sp = [s.split('"')[1] for s in seg.split("spots={")[1].split("dict(")[:-1]]
            L.append(f"| {imgs} | `{sid}` | {', '.join(sp)} | {rt(times)} |")
        else:
            L.append(f"| {imgs} | `{sid}` | {doc} | {', '.join(spots)} | {rt(times)} |")
    # sizes of what ships in the kit (the same files _package/_build.py copies)
    js = dir_mb(os.path.join(LIB, "cast"), os.path.join(LIB, "core"), os.path.join(LIB, "animals"))
    gen = dir_mb(os.path.join(LIB, "_gen"), skip=("sheet",))
    sh = dir_mb(os.path.join(LIB, "sheets"))
    n_sh = len(glob.glob(os.path.join(LIB, "sheets", "*.jpg")))
    pr = dir_mb(os.path.join(LIB, "_tests", "lineup_*_day.jpg"), os.path.join(LIB, "_tests", "regression_short07.jpg"))
    md = dir_mb(*[os.path.join(LIB, f) for f in ("contact_cast.jpg", "contact_sets.jpg", "CATALOG.md", "LIST.md", "SET_GUIDE.md")])
    code = dir_mb(os.path.join(SETS_DIR, "*.py"), *[os.path.join(ROOT, "engine", f) for f in
                  ("libparts.py", "libparts_more.py", "libprops.py", "animals.py", "tod.py", "setkit.py", "library.py")])
    cc0 = dir_mb(os.path.join(ROOT, "assets", "cc0"))
    tot = js + gen + sh + pr + md
    L += ["", "## Size on disk (as shipped in the kit)", "", "| Part | Size | Notes |", "|---|---|---|",
          f"| `library/` total | **{tot:.0f} MB** | everything below |",
          f"| `library/cast/` + `library/core/` + `library/animals/` | {js:.1f} MB | {len(C)} + {len(K)} + {len(A)} JSON files: the characters themselves |",
          f"| `library/_gen/` | {gen:.0f} MB | faces, hair maps, clothing fronts and prints made by `code/tools/libgen.py` (rebuildable from the JSON) |",
          f"| `library/sheets/` | {sh:.0f} MB | {n_sh} sheets: {len(C) + len(K)} characters, {len(A)} animals, {n_sh - len(C) - len(K) - len(A)} set sheets "
          f"({len(LIB_SETS) + len(FILM_SETS)} sets × day / golden / night) |",
          f"| `library/proofs/` | {pr:.1f} MB | 11 line-ups and the Short 07 regression image |",
          f"| contact sheets + Markdown | {md:.1f} MB | `contact_cast.jpg`, `contact_sets.jpg`, CATALOG, LIST, SET_GUIDE |",
          f"| library code in `code/engine/` | {code:.1f} MB | {len(LIB_SETS) + len(FILM_SETS)} set modules, parts, props, animals, time of day |",
          f"| `assets/cc0/` (shared with the film) | {cc0:.0f} MB | Poly Haven CC0 assets, logged in `assets/cc0/LICENSES.md` |", "",
          "No meshes are stored for characters or sets: everything is procedural and rebuilt from code and JSON.", ""]
    open(os.path.join(LIB, "CATALOG.md"), "w", encoding="utf-8").write("\n".join(L))

    # LIST.md: the plan, synced with the data
    M = ["# Library list (synced from the data by code/tools/lib_catalog.py)", ""]
    for g, title in GROUPS:
        rows = [j for j in C if j.get("group") == g]
        M += [f"## {title} ({len(rows)})"] + [f"- `{j['id']}` **{j['name']}**, {j.get('role', '')}: {j.get('personality', '')} "
                                             f"Signature: {j.get('signature', {}).get('desc', '')}." for j in rows] + [""]
    M += [f"## ANIMALS ({len(A)})"] + [f"- `{a['id']}` **{a['name']}** ({a['kind']}): {a.get('personality', '')}" for a in A] + [""]
    M += [f"## SETS ({len(LIB_SETS)} new + {len(FILM_SETS)} film sets with the time switch)"]
    M += [f"- `{s}`: {set_info(s)[0]}" for s in LIB_SETS] + [f"- `{s}` (film set, wrapped)" for s in FILM_SETS] + [""]
    open(os.path.join(LIB, "LIST.md"), "w", encoding="utf-8").write("\n".join(M))
    print("catalog", len(C), len(A), len(LIB_SETS) + len(FILM_SETS))


if __name__ == "__main__":
    main()
