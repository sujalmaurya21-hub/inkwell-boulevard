# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""One command for a whole Short: words from the voice-over (local) -> check the plan against the words -> render
every shot in Blender -> assemble (grade, captions, -14 LUFS) -> QA. Prints the time of each step.

    .venv\\Scripts\\python -I code/tools/pipeline.py examples/ex03_hold_hands [--scale 50] [--samples 16] [--redo-words]

The example folder holds plan.json (+ the voice-over wav when there is one); see references/PIPELINE.md.
"""
import json
import os
import subprocess
import sys
import time

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
BLENDER = os.path.join(ROOT, "tools", "blender", "blender.exe")
PY = sys.executable


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def main():
    ex = os.path.abspath(sys.argv[1])
    scale, samples = arg("--scale", "50"), arg("--samples", "16")
    plan = json.load(open(os.path.join(ex, "plan.json"), encoding="utf-8"))
    times = {}
    t0 = time.time()
    if plan.get("audio") and not os.path.exists(os.path.join(ex, plan["audio"])):
        mk = os.path.join(ex, "make_voice.ps1")       # examples ship no audio: make it with Windows' built-in speech
        if not os.path.exists(mk):
            raise SystemExit(f"missing voice-over: {os.path.join(ex, plan['audio'])}")
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", mk], check=True)
    if plan.get("audio"):
        wj = os.path.join(ex, plan.get("words") or "words.json")
        if not os.path.exists(wj) or "--redo-words" in sys.argv:
            subprocess.run([PY, "-I", os.path.join(ROOT, "code", "tools", "words_from_wav.py"), os.path.join(ex, plan["audio"]), wj],
                           check=True)
        words = json.load(open(wj, encoding="utf-8"))["words"]
        times["words"] = round(time.time() - t0, 1)
        for s in plan["shots"][1:]:                 # the plan cuts on words: each cut must sit on a word onset
            near = min(words, key=lambda w: abs(w["t"] * plan["fps"] - s[1]))
            print(f"cut to {s[0]} at frame {s[1]} -> word '{near['w']}' at frame {near['t'] * plan['fps']:.1f}")
    for sid, a, b, _ in plan["shots"]:
        t1 = time.time()
        subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P",
                        os.path.join(ROOT, "code", "engine", "render_shot.py"), "--", plan["module"], sid,
                        os.path.join(ex, "renders", sid), scale, samples], check=True,
                       stdout=subprocess.DEVNULL if "--quiet" in sys.argv else None)
        times[f"render_{sid}"] = round(time.time() - t1, 1)
    t1 = time.time()
    subprocess.run([PY, "-I", os.path.join(ROOT, "code", "tools", "assemble.py"), ex], check=True)
    times["assemble_qa"] = round(time.time() - t1, 1)
    times["total"] = round(time.time() - t0, 1)
    json.dump(times, open(os.path.join(ex, "out", "times.json"), "w", encoding="utf-8"), indent=1)
    print("TIMES", json.dumps(times))


if __name__ == "__main__":
    main()
