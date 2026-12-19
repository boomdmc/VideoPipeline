#!/usr/bin/env python3
"""Scripted gates for news-video-pipeline. Prints one short line per check.

  python gate.py <workdir> [stage ...]     stages: facts script board reading voice scene sub sound mix
  python gate.py flat <image> [--grid 16x9] [--std 6]     flat empty area (>= 1/8 frame) in a still
  python gate.py sheet <video> <outdir> [--every 2] [--cols 3] [--rows 3] [--width 480]   contact sheets

Needs python 3.9+ and ffmpeg/ffprobe on PATH. `flat` also needs Pillow and numpy.
Exit code 1 if any check fails. Prints line numbers, never Thai text (Windows console safe).
"""
import json, re, subprocess, sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

MIN = {  # scene detail minimums per layer (from references/scene-rules.md)
    "normal": {"far": 5, "mid": 8, "near": 8, "fx": 5, "total": 26},
    "wide": {"far": 5, "mid": 8, "near": 8, "fx": 5, "total": 40},
    "closeup": {"far": 3, "mid": 3, "near": 6, "fx": 5, "total": 0},
}
SFX_BELOW_VOICE_DB = 3.0  # default: SFX stem peak must sit at least this far under the voice stem peak
THAI_MARKS = set("\u0e31\u0e34\u0e35\u0e36\u0e37\u0e38\u0e39\u0e3a\u0e47\u0e48\u0e49\u0e4a\u0e4b\u0e4c\u0e4d\u0e4e")
results = []


def out(ok, stage, msg):
    results.append(ok)
    print(("PASS " if ok else "FAIL ") + stage + (": " + msg if msg else ""))


def report(stage, problems, ok_msg=""):
    if problems:
        extra = f" (+{len(problems) - 3} more)" if len(problems) > 3 else ""
        out(False, stage, "; ".join(problems[:3]) + extra)
    else:
        out(True, stage, ok_msg)


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.stdout + p.stderr


def probe(path):
    j = json.loads(run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)]))
    return j


def duration(path):
    return float(probe(path)["format"]["duration"])


def read_lines(path):
    return [l.rstrip("\n") for l in Path(path).read_text(encoding="utf-8").splitlines()]


# ---------- stage 1: facts ----------
def facts(w):
    f = w / "01_news/facts.md"
    ids, bad = set(), []
    for l in read_lines(f):
        m = re.match(r"\s*\|?\s*(F\d+)\s*\|", l)
        if not m:
            continue
        ids.add(m.group(1))
        if not re.search(r"https?://", l):
            bad.append(f"{m.group(1)} no url")
        if not re.search(r"\d{4}", l.split("|", 2)[-1] if l.count("|") >= 2 else l):
            bad.append(f"{m.group(1)} no date")
    if not ids:
        bad.append("no fact rows (format: F1 | fact | url | date)")
    report("facts", bad, f"{len(ids)} facts (2+ sources for key facts: check by hand)")
    return ids


# ---------- stage 2: script ----------
def script(w, fact_ids):
    f = w / "02_script/script.md"
    nums, bad = [], []
    for l in read_lines(f):
        if not l.strip() or l.lstrip().startswith("#"):
            continue
        m = re.match(r"\s*(\d+)\.\s+.+?\s*\[(F\d+(?:\s*,\s*F\d+)*)\]\s*$", l)
        if not m:
            n = re.match(r"\s*(\d+)\.", l)
            bad.append(f"line {n.group(1) if n else '?'} has no fact id (format: 1. text [F1,F2])")
            if n:
                nums.append(int(n.group(1)))
            continue
        nums.append(int(m.group(1)))
        for fid in re.split(r"\s*,\s*", m.group(2)):
            if fact_ids and fid not in fact_ids:
                bad.append(f"line {m.group(1)} cites unknown {fid}")
    if nums != list(range(1, len(nums) + 1)):
        bad.append("line numbers not 1..N in order")
    report("script", bad, f"{len(nums)} lines")
    return nums


# ---------- stage 2b: storyboard ----------
def board(w, lines):
    f = w / "02_script/storyboard.json"
    data = json.loads(f.read_text(encoding="utf-8"))
    scenes = data["scenes"] if isinstance(data, dict) else data
    bad, seen = [], {}
    for s in scenes:
        no, kind = s.get("no"), s.get("type", "normal")
        if kind not in MIN:
            bad.append(f"scene {no} type '{kind}' not normal/wide/closeup")
            continue
        if not str(s.get("hero", "")).strip():
            bad.append(f"scene {no} has no hero")
        L = s.get("layers", {})
        counts = {k: len(L.get(k, [])) for k in ("far", "mid", "near", "fx")}
        total = sum(counts.values())
        low = [f"{k} {counts[k]}<{MIN[kind][k]}" for k in counts if counts[k] < MIN[kind][k]]
        if total < MIN[kind]["total"]:
            low.append(f"total {total}<{MIN[kind]['total']}")
        if low:
            bad.append(f"scene {no} ({kind}) " + ", ".join(low))
        for n in s.get("lines", []):
            seen.setdefault(n, []).append(no)
    for n in lines:
        if n not in seen:
            bad.append(f"line {n} in no scene")
        elif len(seen[n]) > 1:
            bad.append(f"line {n} in scenes {seen[n]}")
    for n in seen:
        if lines and n not in lines:
            bad.append(f"scene cites unknown line {n}")
    report("board", bad, f"{len(scenes)} scenes meet detail minimums")
    return scenes


# ---------- stage 3: reading ----------
def reading(w, lines):
    f = w / "03_reading/reading.md"
    bad, have = [], set()
    for l in read_lines(f):
        if not l.strip() or l.lstrip().startswith("#"):
            continue
        m = re.match(r"\s*(\d+)(?:\.(\d+))?\s*:\s*(.*)$", l)
        if not m:
            bad.append("row not in 'NN: text' or 'NN.P: text | pause' form")
            continue
        have.add(int(m.group(1)))
        text = m.group(3).rsplit(" | ", 1)[0]
        tag = m.group(1) + ("." + m.group(2) if m.group(2) else "")
        if re.search(r"[0-9\u0e50-\u0e59]", text):
            bad.append(f"{tag} has digits")
        if re.search(r"[A-Za-z]", text):
            bad.append(f"{tag} has Latin letters")
        if m.group(2) and len(text.strip()) > 80:
            bad.append(f"{tag} phrase over 80 chars")
    for n in lines:
        if n not in have:
            bad.append(f"line {n} missing")
    report("reading", bad, f"{len(have)} lines clean")


# ---------- stage 4: voice ----------
def voice(w, lines):
    d = json.loads((w / "04_voice/durations.json").read_text(encoding="utf-8"))
    dur = {int(k): float(v) for k, v in d.items()}
    bad = []
    for n in sorted(set(lines) | set(dur)):
        p = w / f"04_voice/line_{n:02d}.wav"
        if not p.exists():
            bad.append(f"line {n} wav missing")
            continue
        txt = run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", "silencedetect=noise=-40dB:d=1.5,volumedetect", "-f", "null", "-"])
        if re.search(r"silence_duration", txt):
            bad.append(f"line {n} silence over 1.5 s")
        m = re.search(r"max_volume:\s*(-?[\d.]+) dB", txt)
        if m and float(m.group(1)) >= -0.1:
            bad.append(f"line {n} clipping ({m.group(1)} dB)")
        real = duration(p)
        if n in dur and abs(real - dur[n]) > 0.05:
            bad.append(f"line {n} duration {real:.2f} vs json {dur[n]:.2f}")
        if n not in dur:
            bad.append(f"line {n} not in durations.json")
    report("voice", bad, f"{len(dur)} clips ok (listen to joins and names by hand)")
    return dur


# ---------- stage 6: scene ----------
def scene(w, scenes, dur):
    bad, fmt = [], {}
    for s in scenes:
        no = s["no"]
        p = w / f"06_scene/scene_{no:02d}.mp4"
        if not p.exists():
            bad.append(f"scene {no} mp4 missing")
            continue
        j = probe(p)
        v = next(x for x in j["streams"] if x["codec_type"] == "video")
        fmt[no] = (v["codec_name"], v["width"], v["height"], v["r_frame_rate"])
        voice_len = sum(dur.get(n, 0) for n in s.get("lines", []))
        d = float(j["format"]["duration"])
        if d < voice_len - 0.02:
            bad.append(f"scene {no} {d:.2f}s shorter than voice {voice_len:.2f}s")
        elif d > voice_len + 0.3:
            bad.append(f"scene {no} {d:.2f}s over voice {voice_len:.2f}s by more than 0.3")
    if len(set(fmt.values())) > 1:
        bad.append("scenes differ in codec/size/fps: " + str(sorted(set(fmt.values()))[:2]))
    report("scene", bad, f"{len(scenes)} scenes match voice length, one format")


# ---------- stage 7: sub ----------
def disp_len(s):
    return sum(1 for c in s if c not in THAI_MARKS)


def ts(t):
    h, m, s, ms = re.match(r"(\d+):(\d+):(\d+)[,.](\d+)", t).groups()
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms.ljust(3, "0")[:3]) / 1000


def sub(w, maxchars=44):
    txt = (w / "07_sub/subs.srt").read_text(encoding="utf-8-sig")
    bad, prev_end, n = [], 0.0, 0
    for blk in re.split(r"\n\s*\n", txt.strip()):
        rows = blk.strip().splitlines()
        if len(rows) < 3:
            bad.append("block with no text")
            continue
        n += 1
        a, b = [x.strip() for x in rows[1].split("-->")]
        s, e = ts(a), ts(b)
        if e <= s:
            bad.append(f"cue {rows[0]} end <= start")
        if s < prev_end - 0.001:
            bad.append(f"cue {rows[0]} overlaps previous")
        prev_end = e
        body = rows[2:]
        if len(body) > 2:
            bad.append(f"cue {rows[0]} has {len(body)} lines")
        for r in body:
            if disp_len(r) > maxchars:
                bad.append(f"cue {rows[0]} line {disp_len(r)} chars > {maxchars}")
    report("sub", bad, f"{n} cues (max {maxchars} display chars; word breaks: check by hand)")


# ---------- stage 7b: sound ----------
def sound(w, scenes):
    cues = json.loads((w / "07_sound/cues.json").read_text(encoding="utf-8"))
    sdur = {}
    for s in scenes:
        p = w / f"06_scene/scene_{s['no']:02d}.mp4"
        sdur[s["no"]] = duration(p) if p.exists() else float(s.get("duration") or 0)
    lic_path = w / "licence.md"
    lic = lic_path.read_text(encoding="utf-8") if lic_path.exists() else None
    bad, covered = [], set()
    if lic is None:
        bad.append("licence.md missing")

    def check_file(item, label):
        f = item.get("file")
        path = w / "07_sound" / f if f else None
        if not path or not path.exists():
            bad.append(f"{label} file missing ({f})")
            return None
        if not item.get("source"):
            bad.append(f"{label} {f} has no source")
        if lic is not None and f not in lic:
            bad.append(f"{label} {f} not in licence.md")
        return path

    gain = cues.get("sfx_gain", 0.6)
    if not isinstance(gain, (int, float)) or not 0 < gain <= 1:
        bad.append(f"sfx_gain {gain!r} must be a number above 0 and at most 1 (default 0.6)")
    for m in cues.get("music", []):
        a, b = m.get("from_scene"), m.get("to_scene")
        if a not in sdur or b not in sdur or a > b:
            bad.append(f"music {m.get('file')} has bad scene range {a}-{b}")
            continue
        covered.update(range(a, b + 1))
        path = check_file(m, "music")
        span = sum(sdur[n] for n in range(a, b + 1))
        if path and not m.get("loop") and duration(path) < span - 0.5:
            bad.append(f"music {m['file']} {duration(path):.1f}s shorter than scenes {a}-{b} ({span:.1f}s), set loop or use a longer track")
    for m in cues.get("ambience", []):
        if m.get("scene") not in sdur:
            bad.append(f"ambience {m.get('file')} names unknown scene {m.get('scene')}")
            continue
        covered.add(m["scene"])
        check_file(m, "ambience")
    for c in cues.get("sfx", []):
        n, at = c.get("scene"), c.get("at")
        if n not in sdur:
            bad.append(f"sfx {c.get('file')} names unknown scene {n}")
            continue
        if not isinstance(at, (int, float)) or not 0 <= at <= sdur[n]:
            bad.append(f"sfx {c.get('file')} at {at} outside scene {n} (0-{sdur[n]:.1f}s)")
        check_file(c, "sfx")
    for s in scenes:
        if s["no"] not in covered:
            bad.append(f"scene {s['no']} has no music or ambience")
    report("sound", bad, f"{len(cues.get('music', []))} music, {len(cues.get('ambience', []))} ambience, {len(cues.get('sfx', []))} sfx cues; every scene covered, all files licensed (ducking and balance: listen)")


def stem_peak(path):
    m = re.search(r"max_volume:\s*(-?[\d.]+) dB", run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"]))
    return float(m.group(1)) if m else None


# ---------- stage 8: mix ----------
def mix(w):
    p = w / "08_mix/final.mp4"
    txt = run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", "loudnorm=I=-14:TP=-1:print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", txt, re.S)
    if not m:
        return out(False, "mix", "could not measure loudness")
    j = json.loads(m.group(0))
    i, tp = float(j["input_i"]), float(j["input_tp"])
    bad = []
    if not -15.0 <= i <= -13.0:
        bad.append(f"loudness {i:.1f} LUFS, target -14 +-1")
    if tp > -1.0:
        bad.append(f"true peak {tp:.1f} dB, must be under -1")
    msg = f"{i:.1f} LUFS, peak {tp:.1f} dB"
    st = w / "08_mix/stems"
    if (st / "voice.wav").exists() and (st / "sfx.wav").exists():
        pv, ps = stem_peak(st / "voice.wav"), stem_peak(st / "sfx.wav")
        if pv is None or ps is None:
            bad.append("could not measure stem peaks")
        elif ps > pv - SFX_BELOW_VOICE_DB:
            bad.append(f"SFX peak {ps:.1f} dB is not {SFX_BELOW_VOICE_DB:.0f} dB under voice peak {pv:.1f} dB: lower sfx_gain")
        else:
            msg += f", SFX {pv - ps:.1f} dB under voice"
    else:
        msg += " (no stems in 08_mix/stems: SFX level vs voice not checked)"
    report("mix", bad, msg)


# ---------- helpers: flat area, contact sheet ----------
def flat(img, grid="16x9", std=6.0):
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        return out(False, "flat", "needs Pillow and numpy")
    gx, gy = (int(x) for x in grid.lower().split("x"))
    a = np.asarray(Image.open(img).convert("L").resize((gx * 40, gy * 40)), dtype=float)
    cell = np.zeros((gy, gx), bool)
    for y in range(gy):
        for x in range(gx):
            cell[y, x] = a[y * 40:(y + 1) * 40, x * 40:(x + 1) * 40].std() < std
    seen, worst = np.zeros_like(cell), (0, None)
    for y in range(gy):
        for x in range(gx):
            if cell[y, x] and not seen[y, x]:
                stack, comp = [(y, x)], []
                seen[y, x] = True
                while stack:
                    cy, cx = stack.pop()
                    comp.append((cy, cx))
                    for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                        if 0 <= ny < gy and 0 <= nx < gx and cell[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            stack.append((ny, nx))
                if len(comp) > worst[0]:
                    worst = (len(comp), comp)
    frac = worst[0] / (gx * gy)
    if frac >= 1 / 8:
        ys, xs = [c[0] for c in worst[1]], [c[1] for c in worst[1]]
        box = f"x {min(xs)/gx:.2f}-{(max(xs)+1)/gx:.2f}, y {min(ys)/gy:.2f}-{(max(ys)+1)/gy:.2f}"
        out(False, "flat", f"empty area {frac:.0%} of frame at {box}: look at this crop")
    else:
        out(True, "flat", f"largest flat area {frac:.0%} (limit 12%)")


def sheet(video, outdir, every=2, cols=3, rows=3, width=480):
    Path(outdir).mkdir(parents=True, exist_ok=True)
    vf = f"fps=1/{every},scale={width}:-1,tile={cols}x{rows}"
    run(["ffmpeg", "-y", "-hide_banner", "-i", str(video), "-vf", vf, str(Path(outdir) / "sheet_%02d.png")])
    n = len(list(Path(outdir).glob("sheet_*.png")))
    out(n > 0, "sheet", f"{n} sheets in {outdir} ({cols}x{rows} frames each, one frame per {every}s)")


# ---------- main ----------
def opt(args, name, default):
    return args[args.index(name) + 1] if name in args else default


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    if argv[1] == "flat":
        flat(argv[2], opt(argv, "--grid", "16x9"), float(opt(argv, "--std", 6)))
    elif argv[1] == "sheet":
        sheet(argv[2], argv[3], int(opt(argv, "--every", 2)), int(opt(argv, "--cols", 3)), int(opt(argv, "--rows", 3)), int(opt(argv, "--width", 480)))
    else:
        w = Path(argv[1])
        want = argv[2:] or ["facts", "script", "board", "reading", "voice", "scene", "sub", "sound", "mix"]
        need = {"facts": "01_news/facts.md", "script": "02_script/script.md", "board": "02_script/storyboard.json",
                "reading": "03_reading/reading.md", "voice": "04_voice/durations.json", "scene": "06_scene",
                "sub": "07_sub/subs.srt", "sound": "07_sound/cues.json", "mix": "08_mix/final.mp4"}
        ids, nums, scenes, dur = set(), [], [], {}
        for st in ["facts", "script", "board", "reading", "voice", "scene", "sub", "sound", "mix"]:
            if st not in want:
                continue
            if not (w / need[st]).exists():
                print(f"SKIP {st}: {need[st]} not found")
                continue
            try:
                if st == "facts": ids = facts(w)
                elif st == "script": nums = script(w, ids)
                elif st == "board": scenes = board(w, nums)
                elif st == "reading": reading(w, nums)
                elif st == "voice": dur = voice(w, nums)
                elif st == "scene":
                    scene(w, scenes, dur) if scenes else print("SKIP scene: needs storyboard.json")
                elif st == "sub": sub(w)
                elif st == "sound":
                    sound(w, scenes) if scenes else print("SKIP sound: needs storyboard.json")
                elif st == "mix": mix(w)
            except Exception as e:  # keep going, report once
                out(False, st, f"error {type(e).__name__}: {e}")
    ok = sum(results)
    print(f"GATE: {ok} pass, {len(results) - ok} fail")
    return 0 if ok == len(results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
