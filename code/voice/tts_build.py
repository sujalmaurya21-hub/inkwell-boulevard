# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Multi-voice narration builder (ElevenLabs API). 

Run from the project folder (the one holding script_multivoice.txt and voices.json). The API key is read from the environment (ELEVENLABS_API_KEY) or from a
local `.env.local` (written by `npx -y @elevenlabs/cli@latest onboard init`). Never commit or share that file.

  python tools/tts_build.py check                 # your plan, characters left, and the script's character count
  python tools/tts_build.py search YOU            # searches the Voice Library for a role, downloads free previews
  python tools/tts_build.py search YOU "warm young male"   # same, with your own search words
  python tools/tts_build.py samples               # one short line per role with the chosen voices (costs few credits)
  python tools/tts_build.py build                 # whole script; asks before spending, caches every turn
  python tools/tts_build.py build --yes           # no confirmation prompt

Inputs:  script_multivoice.txt (SPEAKER: text, blank line = paragraph break), voices.json (role -> voice + settings)
Outputs: vo/turns/*.mp3 (cache, one file per turn), the WAV named by "output_wav" in voices.json (48 kHz mono),
         vo/timings.json (turns, speakers and word timings on the final timeline), vo/build_report.json
Needs:   Python 3.9+ with numpy; ffmpeg + ffprobe (on PATH, or set "ffmpeg" in voices.json).
"""
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

import numpy as np

ROOT = os.getcwd()                     # the voice project folder you run it from
API = "https://api.elevenlabs.io"
SR = 48000
PART = None            # set by `--part NAME`: script parts/NAME.txt, cache vo/turns/NAME/, outputs vo/parts/NAME*


def turns_dir(*p):
    return rel("vo", "turns", *((PART,) if PART else ()), *p)


# ---------------------------------------------------------------- config / IO
def rel(*p):
    return os.path.join(ROOT, *p)


def fail(msg):
    print(f"\nERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def load_cfg():
    p = rel("voices.json")
    if not os.path.exists(p):
        fail("voices.json not found next to script_multivoice.txt")
    return json.load(open(p, encoding="utf-8"))


def save_cfg(c):
    json.dump(c, open(rel("voices.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)


def api_key():
    k = os.environ.get("ELEVENLABS_API_KEY")
    for envf in (".env.local", ".env"):          # .env.local is what `elevenlabs onboard` writes
        if k or not os.path.exists(rel(envf)):
            continue
        for line in open(rel(envf), encoding="utf-8"):
            if line.strip().startswith("ELEVENLABS_API_KEY="):
                k = line.split("=", 1)[1].strip().strip('"')
    if not k:
        fail("No API key. Run `npx -y @elevenlabs/cli@latest onboard init` in this folder, or put ELEVENLABS_API_KEY=... in .env.local")
    return k


def http(method, path, body=None, query=None, raw=False):
    url = API + path + ("?" + urllib.parse.urlencode(query) if query else "")
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"xi-api-key": api_key(), "Content-Type": "application/json", "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            b = r.read()
            return b if raw else json.loads(b)
    except urllib.error.HTTPError as e:
        fail(f"ElevenLabs {method} {path} -> HTTP {e.code}: {e.read().decode(errors='replace')[:800]}")
    except urllib.error.URLError as e:
        fail(f"Cannot reach ElevenLabs ({e.reason}). Check your internet connection.")


def tool(name):
    c = load_cfg()
    return c.get(name) or name


def decode(path):
    """Any audio file -> float32 mono at 48 kHz."""
    p = subprocess.run([tool("ffmpeg"), "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True)
    if p.returncode != 0:
        fail(f"ffmpeg could not decode {path}: {p.stderr.decode(errors='replace')[:300]}")
    return np.frombuffer(p.stdout, dtype=np.float32).copy()


def write_wav(path, x):
    import wave
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


# ---------------------------------------------------------------- script parsing
def parse_script():
    """Returns turns: [{i, speaker, text, para_break_before}] in order."""
    p = rel("parts", PART + ".txt") if PART else rel("script_multivoice.txt")
    if not os.path.exists(p):
        fail("script_multivoice.txt not found")
    turns, brk, pause = [], True, None
    for line in open(p, encoding="utf-8").read().splitlines():
        if not line.strip():
            brk = True
            continue
        mp = re.match(r"^PAUSE:\s*([0-9.]+)\s*$", line.strip())
        if mp:                                    # "PAUSE: 0.5" = exactly this much silence before the next turn
            pause = float(mp.group(1))
            continue
        m = re.match(r"^([A-Z][A-Z_]*):\s*(.*)$", line)
        if m:
            turns.append(dict(i=len(turns), speaker=m.group(1), text=m.group(2).strip(), para_break_before=brk, pause_before=pause))
            pause = None
        else:
            if not turns:
                fail(f"Text before the first SPEAKER: label: {line[:60]}")
            turns[-1]["text"] += "\n" + line.strip()
        brk = False
    return turns


# ---------------------------------------------------------------- voice settings
def spoken(c, t):
    """Text sent to ElevenLabs. voices.json "spoken": {"intro:2": "... [slowly] ..."} (key = part:turn) - the script text stays as written."""
    return ((c.get("spoken") or {}).get(f"{PART}:{t['i']}") if t else None) or t["text"]


def turn_settings(c, t):
    return (c.get("turn_settings") or {}).get(f"{PART}:{t['i']}") if t else None


def role_cfg(c, role, t=None):
    r = c["roles"].get(role)
    if not r:
        fail(f"Role {role} is in the script but not in voices.json")
    if not r.get("voice_id"):
        fail(f"Role {role} has no voice_id yet. Run `search {role}` and paste the chosen voice_id into voices.json")
    s = dict(c.get("default_settings", {}))
    s.update(r.get("settings") or {})
    s.update(turn_settings(c, t) or {})
    return r["voice_id"], s


def tts(c, role, text, prev_text=None, next_text=None, t=None):
    vid, s = role_cfg(c, role, t)
    body = {"text": text, "model_id": c["model_id"], "voice_settings": s}
    if prev_text:
        body["previous_text"] = prev_text
    if next_text:
        body["next_text"] = next_text
    r = http("POST", f"/v1/text-to-speech/{vid}/with-timestamps", body, {"output_format": c.get("output_format", "mp3_44100_192")})
    return base64.b64decode(r["audio_base64"]), r.get("alignment") or r.get("normalized_alignment")


# ---------------------------------------------------------------- commands
def cmd_check():
    c = load_cfg()
    sub = http("GET", "/v1/user/subscription")
    used, lim = sub.get("character_count"), sub.get("character_limit")
    print(f"Plan: {sub.get('tier')} · characters used {used} of {lim} · left {None if lim is None else lim - used}")
    chars = sum(len(t["text"]) for t in parse_script())
    print(f"Full script: {chars} characters (one full build). Samples cost about {60 * len(c['roles'])} characters.")


def cmd_search(role, words=None):
    c = load_cfg()
    r = c["roles"].get(role) or fail(f"unknown role {role}")
    q = {"page_size": 8, "search": words or r.get("search", ""), "language": c.get("language", "en")}
    for k in ("gender", "age"):
        if r.get(k):
            q[k] = r[k]
    res = http("GET", "/v1/shared-voices", query=q).get("voices", [])
    if not res:
        print("No voices found; try other words: python tools/tts_build.py search", role, '"..."')
        return
    out = rel("vo", "previews", role)
    os.makedirs(out, exist_ok=True)
    for k, v in enumerate(res, 1):
        name = re.sub(r"[^A-Za-z0-9]+", "_", v.get("name", "voice"))[:40]
        line = f"{k}. {v.get('name')} · voice_id {v.get('voice_id')} · owner {v.get('public_owner_id')} · " \
               f"{v.get('gender')}/{v.get('age')}/{v.get('accent')} · {(v.get('description') or '')[:90]}"
        print(line)
        if v.get("preview_url"):
            try:
                urllib.request.urlretrieve(v["preview_url"], os.path.join(out, f"{k:02d}_{name}.mp3"))
            except Exception as e:  # previews are optional
                print("   (preview download failed:", e, ")")
    print(f"\nPreviews (free) in {out}. Library voices may need adding to your account first:\n"
          f"  in the ElevenLabs Voice Library click 'Add', or POST /v1/voices/add/<owner>/<voice_id>.\n"
          f"Then put the voice_id under roles.{role}.voice_id in voices.json.")


def cmd_samples():
    c = load_cfg()
    turns = parse_script()
    os.makedirs(rel("vo", "samples"), exist_ok=True)
    for role in c["roles"]:
        lines = [t["text"] for t in turns if t["speaker"] == role]
        if not lines:
            continue
        text = max(lines, key=len)[:160]
        audio, _ = tts(c, role, text)
        p = rel("vo", "samples", f"{role}.mp3")
        open(p, "wb").write(audio)
        print(f"{role}: {p}  ({len(text)} chars) — {text[:70]}")


def turn_key(c, t):
    vid, s = role_cfg(c, t["speaker"], t)
    return hashlib.sha1(json.dumps([spoken(c, t), vid, c["model_id"], s], sort_keys=True).encode()).hexdigest()[:12]


def gap_before(t, prev, c):
    G = c.get("gaps", {})
    if t.get("pause_before") is not None:          # an explicit PAUSE line wins over every gap rule
        return t["pause_before"]
    if prev is None:
        return G.get("lead", 0.15)
    if re.search(r"(\.\.\.|…|-)$", prev["text"].strip()):          # cut-off line ("Hypothetically...", "tr...")
        return G.get("interrupt", 0.06)
    if t["para_break_before"]:
        return G.get("paragraph", 0.55)
    if t["speaker"] != prev["speaker"]:
        return G.get("turn", 0.30)
    return G.get("same", 0.25)


def strip_tail_blip(x, thr_db=-55, max_blip=0.25, min_gap=0.2, edge=0.05):
    """eleven_v4 sometimes starts saying next_text and is cut off: a short burst that touches the end of the
    file after a clear pause. Real last words fade out before the file ends, so only that case is removed."""
    w = 480
    e = 20 * np.log10(np.array([np.sqrt(np.mean(x[k:k + w] ** 2)) for k in range(0, len(x) - w + 1, w)]) + 1e-9)
    on = np.where(e > thr_db)[0]
    if not len(on) or (len(e) - 1 - on[-1]) * w / SR > edge:
        return x, False
    k = on[-1]
    while True:                                   # walk back over the burst, bridging dips shorter than 100 ms
        while k > 0 and e[k - 1] > thr_db:
            k -= 1
        before = on[on < k]
        if len(before) and k - before[-1] - 1 < 10:
            k = before[-1]
            continue
        break
    blip = (on[-1] + 1 - k) * w / SR
    prev = on[on < k]
    if blip > max_blip or not len(prev) or (k - prev[-1] - 1) * w / SR < min_gap:
        return x, False
    return x[:(prev[-1] + 1) * w + int(0.3 * SR)], True


def widen_pause(x, al, lead, after, min_s, thr_db=-50):
    """Find the silence that follows the text `after` inside this turn and lengthen it to min_s.
    Returns (x, (t_local, added_s)) or (x, None). The silence nearest to the aligned end of `after` is used."""
    if not al or not al.get("characters"):
        return x, None
    txt = "".join(al["characters"])
    k = txt.find(after)
    if k < 0:
        return x, None
    t_end = al["character_end_times_seconds"][k + len(after) - 1] - lead
    w = int(0.01 * SR)
    e = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(w) / w, "same")) + 1e-9)
    sil = e < thr_db
    runs, i = [], 0
    while i < len(sil):
        if sil[i]:
            j = i
            while j < len(sil) and sil[j]:
                j += 1
            if i > 0 and j < len(sil) and (j - i) / SR >= 0.03:
                runs.append((i, j))
            i = j
        else:
            i += 1
    if not runs:
        return x, None
    a, b = min(runs, key=lambda r: abs(r[0] / SR - t_end))
    if abs(a / SR - t_end) > 0.6:
        return x, None
    add = int(min_s * SR) - (b - a)
    if add <= 0:
        return x, (round(a / SR, 3), 0.0)
    mid = (a + b) // 2
    return np.concatenate([x[:mid], np.zeros(add, np.float32), x[mid:]]), (round(mid / SR, 3), round(add / SR, 3))


def trim(x, thr_db=-50):
    e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same"))
    idx = np.where(e > 10 ** (thr_db / 20))[0]
    if not len(idx):
        return x, 0
    a, b = max(0, idx[0] - 480), min(len(x), idx[-1] + 960)
    return x[a:b], a


def speech_rms_db(x):
    e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same"))
    s = x[e > e.max() * 0.1]
    return 20 * np.log10(np.sqrt(np.mean(s ** 2)) + 1e-9)


def words_from_alignment(text, al, offset, lead_cut):
    """Character alignment -> word list with start/end on the final timeline."""
    if not al:
        return []
    ch, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    words, cur = [], None
    for k, c_ in enumerate(ch):
        if c_.isspace():
            if cur:
                words.append(cur)
                cur = None
            continue
        if cur is None:
            cur = {"w": "", "t": st[k], "end": en[k]}
        cur["w"] += c_
        cur["end"] = en[k]
    if cur:
        words.append(cur)
    return [{"w": w["w"], "t": round(offset + w["t"] - lead_cut, 3), "end": round(offset + w["end"] - lead_cut, 3)} for w in words]


def cmd_build(yes=False):
    c = load_cfg()
    turns = parse_script()
    if not c.get("model_id"):
        fail("model_id is empty in voices.json. Run `check` first.")
    os.makedirs(turns_dir(), exist_ok=True)
    todo = [t for t in turns if not os.path.exists(turns_dir(f"{t['i']:03d}_{t['speaker']}_{turn_key(c, t)}.mp3"))]
    chars = sum(len(t["text"]) for t in todo)
    print(f"{len(turns)} turns, {len(todo)} to generate, about {chars} characters. Cached turns cost nothing.")
    if todo and not yes and input("Generate now? [y/N] ").strip().lower() != "y":
        print("Stopped. Nothing was spent.")
        return
    for t in turns:
        f = turns_dir(f"{t['i']:03d}_{t['speaker']}_{turn_key(c, t)}")
        if os.path.exists(f + ".mp3"):
            continue
        prev = " ".join(x["text"] for x in turns[max(0, t["i"] - 2):t["i"]])[-300:] or None
        nxt = turns[t["i"] + 1]["text"][:200] if t["i"] + 1 < len(turns) else None
        if c.get("cross_part_context") and PART:      # one line per part: take context from the neighbouring part files
            names = sorted(os.path.splitext(f)[0] for f in os.listdir(rel("parts")) if f.endswith(".txt"))
            k = names.index(PART)
            def _txt(nm):
                return " ".join(re.sub(r"^[A-Z_]+:\s*", "", l).strip() for l in open(rel("parts", nm + ".txt"), encoding="utf-8")
                                if l.strip() and not l.startswith("PAUSE:"))
            if t["i"] == 0 and k > 0:
                prev = (" ".join(_txt(n) for n in names[max(0, k - 2):k]) + " " + (prev or "")).strip()[-300:] or None
            if t["i"] == len(turns) - 1 and k + 1 < len(names):
                nxt = _txt(names[k + 1])[:200]
        audio, al = tts(c, t["speaker"], spoken(c, t), prev, nxt, t)
        open(f + ".mp3", "wb").write(audio)
        json.dump(al, open(f + ".json", "w"))
        print(f"  {t['i']:03d} {t['speaker']:<11} {t['text'][:60]!r}")
    # assemble
    target = c.get("speech_rms_dbfs", -20.0)
    out, pos, prev, T, levels, blips, widened = [], 0.0, None, [], [], [], {}
    for t in turns:
        f = turns_dir(f"{t['i']:03d}_{t['speaker']}_{turn_key(c, t)}")
        raw, blip = strip_tail_blip(decode(f + ".mp3"))
        if blip:
            blips.append(t["i"])
        x, cut = trim(raw)
        al = json.load(open(f + ".json")) if os.path.exists(f + ".json") else None
        if al and al.get("character_start_times_seconds"):
            lead0 = next((s for ch, s in zip(al["characters"], al["character_start_times_seconds"]) if not ch.isspace()), 0.0) - 0.01
        else:
            lead0 = cut / SR
        ins = None
        mpa = (c.get("min_pause_after") or {}).get(f"{PART}:{t['i']}")
        if mpa:
            x, ins = widen_pause(x, al, lead0, mpa["after"], mpa["min"])
            widened[t["i"]] = ins
        lvl = speech_rms_db(x)
        x = x * 10 ** ((target - lvl + ((c.get("turn_gain_db") or {}).get(f"{PART}:{t['i']}") or 0.0)) / 20)   # optional per-turn level (quiet landing lines)
        levels.append(round(float(lvl), 1))
        g = gap_before(t, prev, c)
        out.append(np.zeros(int(round(g * SR)), np.float32))
        pos += g
        # Re-anchor ElevenLabs' character times to the decoded audio: the trimmed clip starts 10 ms before the
        # measured speech onset, so the first character belongs at +0.01 s. This removes any MP3 encoder delay.
        if al and al.get("character_start_times_seconds"):
            first = next((s for ch, s in zip(al["characters"], al["character_start_times_seconds"]) if not ch.isspace()), 0.0)
            lead = first - 0.01
        else:
            lead = cut / SR
        end = round(pos + len(x) / SR, 3)
        def shift(v):   # words after a widened pause move later by the added silence
            return round(v + (ins[1] if ins and v - pos > ins[0] else 0.0), 3)
        words = [dict(w, t=min(shift(w["t"]), end), end=min(shift(w["end"]), end)) for w in words_from_alignment(t["text"], al, pos, lead)
                 if not re.fullmatch(r"\[[a-z ]+\][.,]?", w["w"])]      # audio tags like [pause]/[slowly] are not words
        sw = t["text"].split()
        if spoken(c, t) != t["text"] and len(sw) == len(words):   # respelled for the voice: put the script spelling back
            words = [dict(w, w=s_) for w, s_ in zip(words, sw)]
        T.append(dict(turn=t["i"], speaker=t["speaker"], text=t["text"], start=round(pos, 3),
                      end=end, gap_before=round(g, 3), settings=turn_settings(c, t), words=words))
        out.append(x.astype(np.float32))
        pos += len(x) / SR
        prev = t
    out.append(np.zeros(int(0.5 * SR), np.float32))
    y = np.concatenate(out)
    peak = np.abs(y).max()
    if peak > 0.89:                       # keep ~1 dB of headroom
        y *= 0.89 / peak
    out_rel = c.get("output_wav", "vo/vo.wav").replace("PART", PART or "vo")
    os.makedirs(os.path.dirname(rel(*out_rel.split("/"))), exist_ok=True)
    write_wav(rel(*out_rel.split("/")), y)
    json.dump(dict(audio=out_rel, sample_rate=SR, duration=round(len(y) / SR, 3), turns=T),
              open(rel("vo", "parts", PART + "_timings.json") if PART else rel("vo", "timings.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    spk = {}
    for t, l in zip(T, levels):
        spk.setdefault(t["speaker"], []).append(l)
    rep = dict(duration_s=round(len(y) / SR, 2), turns=len(T), words=sum(len(t["words"]) for t in T),
               raw_level_dbfs_by_speaker={k: [min(v), max(v)] for k, v in spk.items()},
               normalised_to_dbfs=target, gaps=c.get("gaps"), tail_blips_removed=blips, pauses_widened=widened)
    json.dump(rep, open(rel("vo", "parts", PART + "_report.json") if PART else rel("vo", "build_report.json"), "w"), indent=1)
    print(f"\n→ {out_rel} ({rep['duration_s']} s), " + (f"vo/parts/{PART}_timings.json" if PART else "vo/timings.json"))


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--part" in a:
        k = a.index("--part")
        PART = a[k + 1]
        del a[k:k + 2]
    if not a:
        print(__doc__)
    elif a[0] == "check":
        cmd_check()
    elif a[0] == "search" and len(a) >= 2:
        cmd_search(a[1], a[2] if len(a) > 2 else None)
    elif a[0] == "samples":
        cmd_samples()
    elif a[0] == "build":
        cmd_build("--yes" in a)
    else:
        print(__doc__)
