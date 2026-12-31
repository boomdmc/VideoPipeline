#!/usr/bin/env python3
"""Scripted gates for VideoPipeline. Prints one short line per check.

  python gate.py <workdir> [stage ...]     stages: facts script board look reading voice scene sub sound mix approvals publish
                                           (numbers work too: 1 2 2b 3 4 6 7 7b 8 10). Name a stage to rerun it alone: it reads its inputs from the files.
                                           A named stage whose output is missing FAILS; with no stage named, missing outputs are skipped.
  python gate.py preflight <workdir>   tools, packages, font and key the chosen engine, voice and language need (stage 0)
  python gate.py status <workdir>      which stage outputs exist, which are older than their inputs, and the next stage (no gate run)
  python gate.py flat <image> [--grid 16x9] [--std 6]     flat empty area (>= 1/8 frame) in a still
  python gate.py sheet <video> <outdir> [--every 2] [--cols 3] [--rows 3] [--width 480]   contact sheets
  python gate.py palette <image> <style.json>      share of pixels near the style card palette
  python gate.py contrast <image> x,y,w,h [--large]   text contrast in a box (pixels, or fractions of the frame)

The script language is read from a `language: th|en|zh` line in 00_brief/brief.md (default th).
Optional brief lines `runtime: <seconds>` and `format: <W>x<H>@<fps>` make the scene stage check total length (+-15%) and picture size and fps.
Needs python 3.9+ and ffmpeg/ffprobe on PATH. `flat`, `palette`, `contrast` and the `look` stage also need Pillow and numpy.
Exit code 1 if any check fails. Prints line numbers, never Thai text (Windows console safe).
"""
import hashlib, importlib.util, io, json, os, re, shutil, subprocess, sys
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
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
TEXT_RULES, SAMPLE_ASSETS, ASSET_SOURCES = ("none", "short", "free"), ("code", "generated", "mixed"), ("code", "generated", "supplied")
PALETTE_DIST, PALETTE_MIN = 70, 0.55  # RGB distance to the nearest palette colour; share of pixels that must be that close
CONTRAST_MIN, CONTRAST_LARGE = 4.5, 3.0  # WCAG ratios for normal and large text
LANGS = {"th": "th", "thai": "th", "\u0e44\u0e17\u0e22": "th", "\u4e2d\u6587": "zh", "en": "en", "english": "en", "zh": "zh", "chinese": "zh", "mandarin": "zh"}
SUB_MAX = {"th": 44, "en": 42, "zh": 18}  # subtitle display characters per line, by language
SUB_MAX_TALL = {"th": 28, "en": 28, "zh": 15}  # the same on a frame taller than wide (9:16)
SUB_MAX_TALL_SHORT = {"th": 25, "en": 28, "zh": 14}  # up to 180 s: what still fits at 56 px letters (H7)
SCRIPT_CLASS = {"th": r"[\u0e00-\u0e7f]", "en": r"[A-Za-z]", "zh": r"[\u4e00-\u9fff]"}
SFX_BELOW_VOICE_DB = 10.0  # while speech plays, SFX loudness (0.4 s RMS) must sit this far under the voice
BED_BELOW_VOICE_DB = 12.0  # floor for music and ambience (aim about 14)
STEM_MIN_VOICE_DB = -50.0  # a 0.4 s window counts as speech above this RMS (dBFS)
SPEECH_WINDOW_DB = 10.0   # only windows within this many dB of the median speech level are compared
TAIL_BELOW_BODY_DB = 18.0  # last 100 ms of a voice clip must be this far under its speech level
ASR_EXTRA_TAIL_CHARS = 3   # letters allowed after the reading text's last words in the ASR transcript
MIN_SIDE = 1080            # H6: shortest side of anything shown to the user
FREEZE_NOISE_DB = -70      # freezedetect noise floor: a picture that changes less than this is a still
THAI_MARKS = set("\u0e31\u0e34\u0e35\u0e36\u0e37\u0e38\u0e39\u0e3a\u0e47\u0e48\u0e49\u0e4a\u0e4b\u0e4c\u0e4d\u0e4e")
results = []
LONG_SECONDS = 180         # a runtime above this is a long video: chapters, chapter proof, paced scenes
SCENE_MAX_LONG = 20.0      # most seconds of voice one scene of a long video may hold
CHAPTERS_MIN = 3           # also the fewest chapters YouTube shows
CHAPTER_GAP = 10           # YouTube: seconds between chapter times


def out(ok, stage, msg):
    results.append(ok)
    print(("PASS " if ok else "FAIL ") + stage + (": " + msg if msg else ""))


def report(stage, problems, ok_msg=""):
    if problems:
        extra = f" (+{len(problems) - 30} more)" if len(problems) > 30 else ""
        out(False, stage, "; ".join(problems[:30]) + extra)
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


def video_size(path):
    """(width, height) of the first video or image stream, or None."""
    v = next((x for x in probe(path).get("streams", []) if x.get("codec_type") == "video"), None)
    return (v["width"], v["height"]) if v else None


def frozen_seconds(path, length):
    """Longest stretch with no visible change (ffmpeg freezedetect)."""
    d = min(2.0, max(0.5, length * 0.8))
    txt = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-map", "0:v:0", "-vf",
               f"freezedetect=n={FREEZE_NOISE_DB}dB:d={d:.2f}", "-f", "null", "-"])
    starts = [float(x) for x in re.findall(r"freeze_start:\s*(-?[\d.]+)", txt)]
    spans = [float(x) for x in re.findall(r"freeze_duration:\s*([\d.]+)", txt)]
    if len(starts) > len(spans):  # still frozen at the end of the file: no duration is printed
        spans.append(length - starts[-1])
    return max(spans, default=0.0)


def read_lines(path):
    return [l.rstrip("\n") for l in Path(path).read_text(encoding="utf-8-sig").splitlines()]


def brief_val(w, key):
    p = w / "00_brief/brief.md"
    if p.exists():
        m = re.search(rf"^\W*{key}\W*[:=|]\s*(.+?)\s*$", p.read_text(encoding="utf-8-sig"), re.I | re.M)
        if m:
            return m.group(1).strip().strip("*`_| ").rstrip(". ") or None
    return None


SECONDS = r"(\d+(?:\.\d+)?)\s*(?:s|sec|secs|seconds?|\u0e27\u0e34\u0e19\u0e32\u0e17\u0e35|\u79d2)?(?:\s*[(\uff08].*)?"
SIZE_FPS = r"(\d+)\s*x\s*(\d+)\s*@\s*(\d+(?:\.\d+)?).*"


def format_of(w):
    """(width, height, fps) from the brief's format line, or None."""
    m = re.fullmatch(SIZE_FPS, brief_val(w, "format") or "")
    return (int(m.group(1)), int(m.group(2)), float(m.group(3))) if m else None


def brief_problems(w, choices):
    """A brief line the gates cannot read switches their checks off without a word, so it fails here."""
    if choices.get("legacy") is True or not (w / "00_brief/brief.md").exists():
        return []
    bad, rt, fmt, lang = [], brief_val(w, "runtime"), format_of(w), brief_val(w, "language")
    mm = re.fullmatch(SECONDS, rt or "")
    if not mm:
        bad.append(f"brief.md needs 'runtime: <seconds>' as a plain number like 600, got '{rt or 'nothing'}'")
    if not fmt:
        bad.append(f"brief.md needs 'format: <width>x<height>@<fps>' like 1920x1080@30, got '{brief_val(w, 'format') or 'nothing'}'")
    word = re.match(r"[A-Za-z]+|\u0e44\u0e17\u0e22|\u4e2d\u6587", lang or "")
    if lang and not (word and word.group(0).lower() in LANGS):
        bad.append(f"brief language '{lang}' is not one of th, en, zh")
    chosen = choices.get("runtime")
    value = re.fullmatch(SECONDS, str(chosen.get("value") if isinstance(chosen, dict) else ""))
    if mm and value and float(value.group(1)) != float(mm.group(1)):
        bad.append(f"brief runtime {mm.group(1)} differs from the user's choice {value.group(1)}")
    engine = choices.get("engine")
    engine = str(engine.get("value") if isinstance(engine, dict) else "").lower()
    if fmt and mm:
        tall = fmt[1] > fmt[0]
        if "shorts" in engine and not (tall and 55 <= float(mm.group(1)) <= 70):
            bad.append("claude-shorts-skills makes 9:16 videos of 55-70 s only: change the engine, format or runtime with the user")
        if ("weilanx" in engine or "cpp" in engine) and fmt[1] >= fmt[0]:
            bad.append(f"the chosen engine makes 16:9 only, the format is {fmt[0]}x{fmt[1]}: change one with the user")
    return bad


def digest(data):
    return hashlib.sha256(data if isinstance(data, bytes) else str(data).encode("utf-8")).hexdigest()[:16]


def output_of(path):
    """Fingerprint of a made file: its content and when it was written, so an identical re-render counts as redone."""
    return f"{digest(path.read_bytes())}:{path.stat().st_mtime_ns}"


def made_from(record, now):
    """Compare {name: [source hash, output hash]} with the record kept beside the outputs.
    Returns the names whose source changed while the output stayed the same, and writes the rest down."""
    try:
        old = json.loads(record.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        old = {}
    stale, new = [], {}
    for name, (source, output) in now.items():
        was = old.get(name)
        if was and was[0] != source and was[1] == output:
            stale.append(name)
            new[name] = was
        else:
            new[name] = [source, output]
    if new != old:
        record.write_text(json.dumps(new, indent=1), encoding="utf-8")
    return stale


def reading_of(w):
    """{line number: its reading rows, text and pause} from 03_reading/reading.md."""
    p, got = w / "03_reading/reading.md", {}
    for l in read_lines(p) if p.exists() else []:
        m = re.match(r"\s*(\d+)(?:\.\d+)?\s*:\s*(.*)$", l)
        if m:
            got.setdefault(int(m.group(1)), []).append(m.group(2).strip())
    return got


def timeline(w, scenes, dur):
    """(start of every line, start of every scene, total length) on the joined video: each scene's mp4 length
    (its voice length until it is rendered), its lines one after another from its start."""
    lines, starts, t = {}, {}, 0.0
    for sc in sorted(scenes, key=lambda x: x.get("no", 0)):
        starts[sc.get("no")] = t
        at = t
        for n in sc.get("lines", []):
            lines[n] = at
            at += dur.get(n, 0.0)
        p = w / f"06_scene/scene_{sc.get('no', 0):02d}.mp4"
        t += duration(p) if p.exists() else at - t
    return lines, starts, t


def is_long(w):
    """Runtime over LONG_SECONDS, from the brief line or the stage 0 choice. Legacy folders are left as they were."""
    c = choices_of(w)
    chosen = c.get("runtime")
    runtime = brief_val(w, "runtime") or (chosen.get("value") if isinstance(chosen, dict) else None)
    m = re.match(r"\s*(\d+(?:\.\d+)?)", str(runtime or ""))
    return bool(m) and float(m.group(1)) > LONG_SECONDS and c.get("legacy") is not True


def chapters_of(w):
    """script.md as [(title, [line numbers])] from its '## title' headings; lines before the first one have title None."""
    p, found = w / "02_script/script.md", []
    for l in read_lines(p) if p.exists() else []:
        head, num = re.match(r"\s*##\s+(\S.*)$", l), re.match(r"\s*(\d+)\.\s", l)
        if head:
            found.append((head.group(1).strip(), []))
        elif num:
            if not found:
                found.append((None, []))
            found[-1][1].append(int(num.group(1)))
    return found


def over_180(w):
    try:
        return float(brief_val(w, "runtime") or 0) > 180
    except ValueError:
        return False  # the brief gate reports an unreadable runtime


def lang_of(w):
    """(code, problem). Reads 'language: th|en|zh' from 00_brief/brief.md; default th."""
    p = w / "00_brief/brief.md"
    if p.exists():
        m = re.search(r"^\W*language\W*[:=|]\s*\W*?([A-Za-z]+|\u0e44\u0e17\u0e22|\u4e2d\u6587)", p.read_text(encoding="utf-8-sig"), re.I | re.M)
        if m:
            code = LANGS.get(m.group(1).lower())
            return (code, None) if code else ("th", f"brief language '{m.group(1)}' must be th, en or zh")
    return "th", None


# ---------- stage 1: facts ----------
def facts(w):
    f = w / "01_news/facts.md"
    ids, bad = set(), []
    for l in read_lines(f):
        m = re.match(r"\s*\|?\s*(F\d+)\s*\|", l)
        if not m:
            continue
        ids.add(m.group(1))
        cols = [c.strip() for c in l.strip().strip("|").split("|")]
        source = cols[2] if len(cols) > 2 else l
        if re.match(r"internal:\s*\S", source, re.I):  # a company claim with no public page
            if not (len(cols) > 4 and cols[4]):
                bad.append(f"{m.group(1)} is internal and has no owner sign-off in column 5")
        elif not re.search(r"https?://", source):
            bad.append(f"{m.group(1)} no url (or internal:<document> with a sign-off)")
        if not (len(cols) > 3 and re.search(r"\d{4}", cols[3])):
            bad.append(f"{m.group(1)} no date in column 4")
    if not ids:
        bad.append("no fact rows (format: F1 | fact | url | date)")
    report("facts", bad, f"{len(ids)} facts (2+ sources for key facts: check by hand)")
    return ids


# ---------- stage 2: script ----------
CHOICES = ("topic", "audience", "kpi", "cta",
           "language", "engine", "format", "runtime", "style", "voice", "sound", "asset_source", "run_mode", "captions")


def choices_of(w):
    """The recorded stage 0 choices, or {} when the file is missing or unreadable."""
    try:
        d = json.loads((w / "00_brief/choices.json").read_text(encoding="utf-8-sig"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


CAPTIONS = ("burn", "sidecar", "none")  # in the picture, an SRT file only, or no subtitles at all


def captions_of(w):
    """What the user chose for subtitles; the style card wins, then choices.json, else burn."""
    try:
        v = json.loads((w / "00_brief/style.json").read_text(encoding="utf-8-sig")).get("captions")
    except (OSError, ValueError, AttributeError):
        v = None
    if v is None:
        c = choices_of(w).get("captions")
        v = c.get("value") if isinstance(c, dict) else None
    v = str(v or "").strip().lower()
    return v if v in CAPTIONS else "burn"


def house_text():
    p = Path(__file__).resolve().parent.parent / "references" / "house-standard.md"
    return p.read_text(encoding="utf-8-sig") if p.exists() else ""


def brief(w):
    """Every stage 0 choice must come from the user. A default or a guess fails."""
    d = choices_of(w)
    if d.get("legacy") is True:
        out(True, "brief", "older folder (legacy): choices were not recorded")
        return
    if not d:
        out(False, "brief", "00_brief/choices.json is missing or unreadable: ask the user the stage 0 questions before any other work")
        return
    bad = [p for p in (choice_problem(d, k) for k in CHOICES) if p]
    bad += brief_problems(w, d)
    topic = d.get("topic")
    if isinstance(topic, dict) and str(topic.get("value", "")).strip().lower() in ("none", "n/a", "-", "test"):
        bad.append("topic must say what the video is about")
    out(not bad, "brief", "; ".join(bad) if bad else "every stage 0 choice came from the user")


def choice_problem(d, k):
    """Why entry k of choices.json does not count as the user's own choice, or None."""
    c = d.get(k)
    v = c.get("value") if isinstance(c, dict) else None
    if v is None or isinstance(v, (bool, list, dict)) or not str(v).strip():
        return f"{k} not chosen"
    if c.get("from") not in ("dialog", "chat", "request"):
        return f"{k} was not chosen by the user (from must be dialog, chat or request)"
    if c["from"] == "request" and not str(c.get("words") or "").strip():
        return f"{k}: from request needs the user's own words"
    return None


def script(w, fact_ids):
    f = w / "02_script/script.md"
    nums, bad, moods = [], [], []
    for l in read_lines(f):
        if not l.strip() or l.lstrip().startswith("#"):
            continue
        m = re.match(r"\s*(\d+)\.\s+.+?\s*\[(F\d+(?:\s*,\s*F\d+)*)\]\s*(?:\{([^{}]+)\})?\s*$", l)
        if not m:
            n = re.match(r"\s*(\d+)\.", l)
            num = n.group(1) if n else "?"
            bad.append(f"line {num} must end with [F1] {{emotion}}, in that order, nothing after" if re.search(r"\[F\d|\{", l)
                       else f"line {num} has no fact id (format: 1. text [F1] {{emotion}})")
            if n:
                nums.append(int(n.group(1)))
            continue
        nums.append(int(m.group(1)))
        if m.group(3) and re.search(r"[^\W\d_]", m.group(3)):
            moods.append(m.group(3).strip().lower())
        elif choices_of(w).get("legacy") is not True:
            bad.append(f"line {m.group(1)} has no emotion (format: 1. text [F1] {{tense}})")
        for fid in re.split(r"\s*,\s*", m.group(2)):
            if fact_ids and fid not in fact_ids:
                bad.append(f"line {m.group(1)} cites unknown {fid}")
    if not nums:
        bad.append("no numbered script lines")
    if not fact_ids:
        bad.append("01_news/facts.md missing or has no fact rows: citations cannot be checked")
    if nums != list(range(1, len(nums) + 1)):
        bad.append("line numbers not 1..N in order")
    if len(moods) >= 6 and len({re.split(r"[\s,;/.|\uff0c\u3001\uff1b]+", x.strip())[0] for x in moods}) < 3:
        bad.append("flat delivery: use at least 3 different emotions across the script")
    lang, problem = lang_of(w)
    if problem:
        bad.append(problem)
    cls = re.compile(SCRIPT_CLASS[lang])
    for l in read_lines(f):
        m = re.match(r"\s*(\d+)\.\s+(.*?)\s*(?:\[F[^\]]*\])?\s*(?:\{[^{}]*\})?\s*$", l)
        if m:
            letters = len(re.findall(r"[A-Za-z\u0e00-\u0e7f\u4e00-\u9fff]", m.group(2)))
            if letters >= 5 and len(cls.findall(m.group(2))) / letters < 0.3:
                bad.append(f"line {m.group(1)} is not written in {lang}")
    if is_long(w):
        chapters = chapters_of(w)
        if chapters and chapters[0][0] is None:
            bad.append(f"line {chapters[0][1][0]} comes before the first chapter heading ('## title')")
        named = [c for c in chapters if c[0] is not None]
        if len(named) < CHAPTERS_MIN:
            bad.append(f"a video over {LONG_SECONDS}s needs {CHAPTERS_MIN} or more chapter headings ('## title') in script.md, found {len(named)}")
        empty = [title for title, ls in named if not ls]
        if empty:
            bad.append(f"chapter '{empty[0]}' has no script lines")
    report("script", bad, f"{len(nums)} lines, language {lang}")
    return nums


# ---------- stage 2b: storyboard ----------
def _box(v):
    """[x, y, w, h] as fractions of the frame with a positive size, or None."""
    ok = isinstance(v, list) and len(v) == 4 and all(type(n) in (int, float) and 0 <= n <= 1 for n in v)
    return v if ok and v[2] > 0 and v[3] > 0 else None


def min_subject_area(w, kind):
    """H2: smallest subject box by frame shape; a wide scene may keep its subject small."""
    if kind == "wide":
        return 0.08
    m = re.search(r"(\d+)\s*[xX\u00d7]\s*(\d+)", brief_val(w, "format") or "")
    return 0.15 if m and int(m.group(1)) > int(m.group(2)) else 0.2  # unknown shape: the strictest


HOST_REASONS = ("opening", "summary", "teaching", "about_host", "presenter_format")


def subject_problems(s, min_area):
    """H2: the scene's subject is named, placed and large enough; a host beside it is at most half its size."""
    no, sub, bad, eps = s.get("no"), s.get("subject"), [], 1e-9
    sub = sub if isinstance(sub, dict) else {}
    if not str(sub.get("what") or "").strip():
        bad.append(f"scene {no} has no subject.what")
    box = _box(sub.get("box"))
    if not box:
        bad.append(f"scene {no} has no subject.box [x,y,w,h] with numbers 0-1")
    elif box[0] + box[2] > 1.005 or box[1] + box[3] > 1.005:
        bad.append(f"scene {no} subject.box runs off the frame")
    elif not str(s.get("subject_exception") or "").strip():
        cx, cy, area = box[0] + box[2] / 2, box[1] + box[3] / 2, box[2] * box[3]
        if not (0.25 - eps <= cx <= 0.75 + eps and 0.25 - eps <= cy <= 0.7 + eps):
            bad.append(f"scene {no} subject.box centre ({cx:.2f}, {cy:.2f}) outside x 0.25-0.75, y 0.25-0.7")
        if area < min_area - eps:
            bad.append(f"scene {no} subject.box area {area:.3f} is under {min_area}")
    if s.get("host_box") is not None:
        if s.get("host_reason") not in HOST_REASONS:
            bad.append(f"scene {no} has host_box but host_reason is not one of {', '.join(HOST_REASONS)}")
        host = _box(s["host_box"])
        if not host:
            bad.append(f"scene {no} host_box must be [x,y,w,h] with numbers 0-1")
        elif box and host[2] * host[3] > box[2] * box[3] / 2 + eps:
            bad.append(f"scene {no} host_box area {host[2] * host[3]:.3f} is over half of subject.box {box[2] * box[3]:.3f}")
    return bad


SHOTS = ("wide", "medium", "close", "detail")


def frame_problems(scenes):
    """references/composition.md: every scene says its shot, layout and light; no third scene in a row with one shot size."""
    bad, before = [], []
    for sc in sorted(scenes, key=lambda x: x.get("no", 0) if isinstance(x.get("no"), int) else 0):
        no, f = sc.get("no"), sc.get("frame")
        f = f if isinstance(f, dict) else {}
        shot = str(f.get("shot") or "").strip().lower()
        lack = [k for k in ("layout", "light") if len(str(f.get(k) or "").strip()) < 3]
        if shot not in SHOTS:
            lack.insert(0, f"shot ({', '.join(SHOTS)})")
        if lack:
            bad.append(f"scene {no} frame lacks {', '.join(lack)} (references/composition.md)")
        elif before[-2:] == [shot, shot] and not str(f.get("repeat_reason") or "").strip():
            bad.append(f"scene {no} is the third '{shot}' shot in a row: change the shot size, or give frame.repeat_reason")
        before.append(shot)
    return bad


TEXT_ROLES = ("headline", "label", "pop", "sign")
HEADLINE_SECONDS, POP_SECONDS, POP_MAX = 5.0, 2.0, 2


def text_problems(w, scenes):
    """H7 up to 180 s: headline and secondary label in the opening scene only, gone within 5 s; after it only
    subtitles, with at most two pop words. "sign" is text drawn as part of the picture, never large."""
    if over_180(w):
        return []
    try:
        dur = json.loads((w / "04_voice/durations.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        dur = {}
    bad, pops = [], 0
    for i, s in enumerate(sorted(scenes, key=lambda x: x.get("no") if type(x.get("no")) is int else 0)):
        no, st, seen = s.get("no"), s.get("screen_text") or [], []
        length = sum(float(dur.get(f"{n:02d}", 0)) for n in s.get("lines", []) if type(n) is int)
        for t in st if isinstance(st, list) else []:
            role = str(t.get("role") or "").lower() if isinstance(t, dict) else ""
            if role not in TEXT_ROLES:
                bad.append(f"scene {no} screen_text needs role: {', '.join(TEXT_ROLES)} (H7)")
                continue
            if role == "sign":
                if t.get("large"):
                    bad.append(f"scene {no} a sign is text inside the picture, never large (H7)")
                continue
            if role == "pop":
                pops += 1
                if not i:
                    bad.append(f"scene {no}: no pop word in the opening, it has the headline (H7)")
                if t.get("reason") not in ("peak", "takeaway"):
                    bad.append(f"scene {no} pop word needs reason: peak or takeaway (H7)")
            elif i:
                bad.append(f"scene {no} has a {role}: only the opening scene may (H7)")
                continue
            elif role in seen:
                bad.append(f"scene {no} has two {role}s: one at most (H7)")
            seen.append(role)
            try:
                at, hold = float(t["at"]), float(t["for"])
            except (KeyError, TypeError, ValueError):
                bad.append(f"scene {no} {role} needs at and for, in seconds (H7)")
                continue
            if not (at >= 0 and hold > 0):
                bad.append(f"scene {no} {role} has a time that cannot be shown (at {at}, for {hold})")
            elif role == "pop" and hold > POP_SECONDS:
                bad.append(f"scene {no} pop word lasts {hold:g}s: about 1.5 s, {POP_SECONDS:g} at most (H7)")
            elif role != "pop" and at + hold > HEADLINE_SECONDS + 0.001:
                bad.append(f"scene {no} {role} is still up at {at + hold:g}s: gone by {HEADLINE_SECONDS:g}s (H7)")
            elif length and at + hold > length + 0.05:
                bad.append(f"scene {no} {role} runs past the end of the scene ({length:.1f}s) (H7)")
    if pops > POP_MAX:
        bad.append(f"{pops} pop words: at most {POP_MAX} in a clip (H7)")
    return bad


def scene_caps(w, scenes):
    """Long videos: scenes whose voice is over the cap, once durations.json exists."""
    f = w / "04_voice/durations.json"
    if not (is_long(w) and f.exists()):
        return []
    dur = {int(k): float(v) for k, v in json.loads(f.read_text(encoding="utf-8-sig")).items()}
    found = []
    for sc in scenes:
        secs = sum(dur.get(n, 0) for n in sc.get("lines", []))
        if secs > SCENE_MAX_LONG:
            found.append(f"scene {sc.get('no')} holds {secs:.0f}s of voice (over {SCENE_MAX_LONG:g}s): split it in the storyboard")
    return found


def board(w, lines):
    f = w / "02_script/storyboard.json"
    data = json.loads(f.read_text(encoding="utf-8-sig"))
    scenes = data["scenes"] if isinstance(data, dict) else data
    bad, seen, used = [], {}, set()
    if not scenes:
        bad.append("storyboard has no scenes")
    if not lines:
        bad.append("no script lines (02_script/script.md missing or empty): line coverage cannot be checked")
    legacy = choices_of(w).get("legacy") is True
    for s in scenes:
        no, kind = s.get("no"), s.get("type", "normal")
        if type(no) is not int or no in used:
            bad.append(f"scene number {no!r} must be a whole number used once")
        else:
            used.add(no)
        if not legacy:
            bad += subject_problems(s, min_subject_area(w, kind))
        if kind not in MIN:
            bad.append(f"scene {no} type '{kind}' not normal/wide/closeup")
            continue
        if not str(s.get("hero", "")).strip():
            bad.append(f"scene {no} has no hero")
        L = s.get("layers", {})
        L = L if isinstance(L, dict) else {}
        counts = {}
        for k in ("far", "mid", "near", "fx"):
            items = L.get(k, [])
            named = [x for x in items if isinstance(x, str) and x.strip()] if isinstance(items, list) else []
            if not isinstance(items, list) or len(named) != len(items):
                bad.append(f"scene {no} layer {k} must be a list of named items (no empty text)")
            counts[k] = len(named)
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
    bad += scene_caps(w, scenes)
    if choices_of(w).get("legacy") is not True:
        bad += frame_problems(scenes) + text_problems(w, scenes)
    report("board", bad, f"{len(scenes)} scenes meet detail minimums")
    return scenes


# ---------- stage 3: reading ----------
def reading(w, lines):
    f = w / "03_reading/reading.md"
    lang = lang_of(w)[0]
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
        if not text.strip() or text.lstrip().startswith("|"):
            bad.append(f"{tag} has no text")
        if re.search(r"[{}]|\[F\d", text):
            bad.append(f"{tag} has an emotion tag or fact id")
        if lang == "th":
            if re.search(r"[0-9\u0e50-\u0e59]", text):
                bad.append(f"{tag} has digits")
            if re.search(r"[A-Za-z]", text):
                bad.append(f"{tag} has Latin letters")
            if m.group(2) and len(text.strip()) > 80:
                bad.append(f"{tag} phrase over 80 chars")
        elif lang == "en":
            if re.search(r"[0-9]", text):
                bad.append(f"{tag} has digits (write numbers as words)")
            if re.search(r"[\u0e00-\u0e7f\u4e00-\u9fff]", text):
                bad.append(f"{tag} has Thai or Chinese characters")
        else:
            if re.search(r"[A-Za-z]", text):
                bad.append(f"{tag} has Latin letters (write names and acronyms in Chinese characters)")
            if re.search(r"[\u0e00-\u0e7f]", text):
                bad.append(f"{tag} has Thai letters")
    if not have:
        bad.append("no reading rows")
    if not lines:
        bad.append("no script lines (02_script/script.md missing or empty): coverage cannot be checked")
    for n in lines:
        if n not in have:
            bad.append(f"line {n} missing")
    report("reading", bad, f"{len(have)} lines clean ({lang})")


# ---------- stage 4: voice ----------
def read_reading(w):
    """{line no: spoken text without separators} from 03_reading/reading.md (per line `NN:` or per phrase `NN.P:`)."""
    f = w / "03_reading/reading.md"
    res = {}
    if f.exists():
        for l in f.read_text(encoding="utf-8-sig").splitlines():
            m = re.match(r"\s*(\d+)(?:\.\d+)?\s*:\s*(.*?)\s*(?:\|.*)?$", l)
            if m and not l.lstrip().startswith("#"):
                res[int(m.group(1))] = res.get(int(m.group(1)), "") + m.group(2)
    return res


def letters(s):
    return re.sub(r"[^\w]|[\d_]", "", s)


def asr_tail(ref, asr, lang="th"):
    """Extra or missing words at the end of a clip. ASR often writes numbers as digits, so only the last letters are compared."""
    r, a = letters(ref).lower(), letters(asr).lower()
    if not r:
        return "has no reading text to compare with"
    for k in ((6, 4, 3) if len(r) >= 3 else (len(r),)):
        suf = r[-k:]
        if len(suf) < k:
            continue
        i = a.rfind(suf)
        if i >= 0:
            extra = len(a) - (i + k)
            return f"has {extra} extra letters after the last words (stray sound or hallucinated words): regenerate or trim" if extra > ASR_EXTRA_TAIL_CHARS else None
    end = re.sub(r"[^\w%]+$", "", asr.strip())
    if lang == "en":
        if re.search(r"[0-9%]$", end):
            return None  # ASR wrote the last number in digits: cannot compare with the spoken words
    elif re.search(r"[0-9A-Za-z%]$", end) and (re.search(SCRIPT_CLASS[lang], asr) or not re.search(r"[A-Za-z]", asr)):
        return None  # th/zh: a final number or name written in digits or Latin letters
    return "ending not found in the ASR transcript (last words cut off or misread): listen and regenerate"


def voice(w, lines):
    d = json.loads((w / "04_voice/durations.json").read_text(encoding="utf-8-sig"))
    dur = {int(k): float(v) for k, v in d.items()}
    bad = []
    if not dur:
        bad.append("durations.json has no clips")
    if not lines:
        bad.append("no script lines (02_script/script.md missing or empty): cannot check that every line has a clip")
    clips = {}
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
        a = pcm(p)
        clips[n] = (envelope(a), real)
        if not a:
            bad.append(f"line {n} has no audio")
        if len(a) > 4800:
            import math
            k = 1600  # last 100 ms at 16 kHz
            ends = len(a)
            while ends > 4800 and abs(a[ends - 1]) <= 2:
                ends -= 1
            if len(a) - ends < 800:  # under 50 ms of exact zeros is a normal fade, not a pause padded after the line (pause column)
                ends = len(a)
            body = 20 * math.log10(max(math.sqrt(sum(x * x for x in a[:ends]) / ends) / 32768, 1e-9))
            tail = 20 * math.log10(max(math.sqrt(sum(x * x for x in a[ends - k:ends]) / k) / 32768, 1e-9))
            if tail > body - TAIL_BELOW_BODY_DB:
                bad.append(f"line {n} ends while speech is still loud (last 100 ms is {body - tail:.0f} dB under speech, needs {TAIL_BELOW_BODY_DB:.0f}): "
                           "word cut off, keep a 150 ms natural tail")
    if choices_of(w).get("legacy") is not True and dur:
        joined = w / "04_voice/voice_all.wav"
        if not joined.exists():
            bad.append("04_voice/voice_all.wav missing (the line clips joined in order; the engine reads it)")
        elif abs(duration(joined) - sum(dur.values())) > 0.2:
            bad.append(f"voice_all.wav is {duration(joined):.2f}s, the clips add up to {sum(dur.values()):.2f}s: join them again")
        else:
            whole, at = pcm(joined), 0.0
            for n in sorted(clips):
                env, length = clips[n]
                part = envelope(whole[int(round(at * 16000)):int(round((at + length) * 16000))])
                at += length
                if differs(env, part):
                    bad.append(f"voice_all.wav does not play line {n} at its place: join the clips in number order (9, 10, 11 not 10, 100, 11)")
                    break
    asr = w / "04_voice/asr.json"
    ref = read_reading(w)
    skipped, confirmed = "", set()
    if asr.exists():
        tr = json.loads(asr.read_text(encoding="utf-8-sig"))
        skipped = str(tr.get("_skipped") or "").strip()
        confirmed = {int(x) for x in tr.get("_confirmed", [])}  # line ends the user listened to and accepted
    if skipped:
        pass  # the user could not run an ASR model; the final report must say line ends were not machine-checked
    elif asr.exists():
        if not ref:
            bad.append("03_reading/reading.md missing or empty: ASR tails cannot be checked")
        for n in sorted(set(lines) | set(ref)) if ref else []:
            if n in confirmed:
                continue
            key = f"{n:02d}"
            if key not in tr and str(n) not in tr:
                bad.append(f"line {n} has no ASR transcript")
                continue
            msg = asr_tail(ref.get(n, ""), str(tr.get(key, tr.get(str(n)))), lang_of(w)[0])
            if msg:
                bad.append(f"line {n} {msg}")
    else:
        bad.append("04_voice/asr.json missing: transcribe every clip and save {\"01\": \"text\", ...} (checks extra or missing words at line ends)")
    rt = brief_val(w, "runtime")
    if rt:
        mm = re.match(r"(\d+(?:\.\d+)?)", rt)
        if not mm:
            bad.append(f"brief runtime '{rt}' must start with seconds, like 60")
        else:
            total, goal = sum(dur.values()), float(mm.group(1))
            if abs(total - goal) > 0.15 * goal:
                bad.append(f"total voice length {total:.0f}s is not within 15% of runtime {goal:g}s: fix the script length now, before drawing scenes")
    if choices_of(w).get("legacy") is not True:
        reading_now, now = reading_of(w), {}
        for n in sorted(dur):
            p = w / f"04_voice/line_{n:02d}.wav"
            if p.exists() and n in reading_now:
                now[f"{n:02d}"] = [digest("\n".join(reading_now[n])), output_of(p)]
        if now:
            for name in made_from(w / "04_voice/made_from.json", now):
                bad.append(f"line {int(name)}: its reading text changed after the clip was made: make the clip again")
    if choices_of(w).get("legacy") is not True and rt and not is_long(w) and sum(dur.values()) > LONG_SECONDS * 1.05:
        bad.append(f"the voice is {sum(dur.values()):.0f}s: over {LONG_SECONDS}s is a long video, so shorten it or set the runtime with the user")
    board_file = w / "02_script/storyboard.json"
    if is_long(w) and board_file.exists():
        data = json.loads(board_file.read_text(encoding="utf-8-sig"))
        for s in data["scenes"] if isinstance(data, dict) else data:
            secs = sum(dur.get(n, 0) for n in s.get("lines", []))
            if secs > SCENE_MAX_LONG:
                bad.append(f"scene {s.get('no')} holds {secs:.0f}s of voice (over {SCENE_MAX_LONG:g}s): split it in the storyboard")
    report("voice", bad, f"{len(dur)} clips ok, ends checked, ASR skipped ({skipped}): listen to every line end" if skipped
           else f"{len(dur)} clips ok, ends and ASR tails checked (listen to joins and names by hand)"
           + (f"; accepted by ear, not by ASR: lines {sorted(confirmed)}" if confirmed else ""))
    return dur


# ---------- stage 6: scene ----------
def scene(w, scenes, dur):
    bad, fmt = [], {}
    if not scenes:
        bad.append("storyboard has no scenes")
    if not dur:
        bad.append("04_voice/durations.json missing or empty: scene length cannot be checked")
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
        still = frozen_seconds(p, d)
        if still:
            bad.append(f"scene {no} picture does not move for {still:.1f}s (at least 3 things must move in every scene)")
    if choices_of(w).get("legacy") is not True:
        now = {}
        for sc in scenes:
            p = w / f"06_scene/scene_{sc['no']:02d}.mp4"
            if p.exists():
                drawn = {k: sc.get(k) for k in ("lines", "hero", "subject", "host_box", "acting", "expression", "screen_text", "layers", "frame", "camera")}
                drawn.update({k: sc[k] for k in ("gimmick", "location", "events") if k in sc})  # 3D builds; absent keys keep old records valid
                now[f"{sc['no']:02d}"] = [digest(json.dumps(drawn, sort_keys=True, ensure_ascii=False)), output_of(p)]
        if now:
            for name in made_from(w / "06_scene/made_from.json", now):
                bad.append(f"scene {int(name)}: its storyboard entry changed after it was rendered: render it again")
    if len(set(fmt.values())) > 1:
        bad.append("scenes differ in codec/size/fps: " + str(sorted(set(fmt.values()))[:2]))
    if choices_of(w).get("legacy") is not True:
        low = [f"{no} ({fw}x{fh})" for no, (_, fw, fh, _) in fmt.items() if min(fw, fh) < MIN_SIDE]
        if low:
            bad.append(f"scenes below 1080p (H6): {', '.join(low[:3])}")
    want = brief_val(w, "format")
    if want:
        m = re.match(r"(\d+)\s*x\s*(\d+)\s*@\s*(\d+(?:\.\d+)?)", want)
        if not m:
            bad.append(f"brief format '{want}' must look like 1920x1080@30")
        else:
            for no, (_, fw, fh, fr) in fmt.items():
                n, d2 = (fr.split("/") + ["1"])[:2]
                fps = float(n) / float(d2 or 1)
                if (fw, fh) != (int(m.group(1)), int(m.group(2))) or abs(fps - float(m.group(3))) > 0.05:
                    bad.append(f"scene {no} is {fw}x{fh}@{fps:g}, brief says {want}")
                    break
    if choices_of(w).get("legacy") is not True and dur:
        import importlib.util
        spec = importlib.util.spec_from_file_location("collide", Path(__file__).with_name("collide.py"))
        collide = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(collide)
        hits = collide.check(w, scenes, dur)[0]
        if hits:
            bad.append("H27: " + "; ".join(hits[:6]) + (f" (and {len(hits) - 6} more: run collide.py)" if len(hits) > 6 else ""))
    report("scene", bad, f"{len(scenes)} scenes match voice length, one format")


# ---------- stage 7: sub ----------
def disp_len(s):
    return sum(1 for c in s if c not in THAI_MARKS)


def ts(t):
    h, m, s, ms = re.match(r"(\d+):(\d+):(\d+)[,.](\d+)", t).groups()
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms.ljust(3, "0")[:3]) / 1000


def sub(w, scenes=(), dur=None, maxchars=None):
    lang = lang_of(w)[0]
    legacy, fmt = choices_of(w).get("legacy") is True, format_of(w)
    tall = bool(fmt) and fmt[1] > fmt[0] and not legacy
    maxchars = maxchars or ((SUB_MAX_TALL_SHORT if captions_of(w) == "burn" and not over_180(w) else SUB_MAX_TALL) if tall else SUB_MAX)[lang]
    txt = (w / "07_sub/subs.srt").read_text(encoding="utf-8-sig")
    bad, prev_end, n, spans = [], 0.0, 0, []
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
        spans.append((s, e))
        body = rows[2:]
        if any(re.search(r"\[F\d+|\{[^{}]*\}", r) for r in body):
            bad.append(f"cue {rows[0]} shows a fact id or emotion tag")
        if len(body) > 2:
            bad.append(f"cue {rows[0]} has {len(body)} lines")
        for r in body:
            if disp_len(r) > maxchars:
                bad.append(f"cue {rows[0]} line {disp_len(r)} chars > {maxchars}")
    if not spans:
        bad.append("no cues")
    elif not dur:
        bad.append("04_voice/durations.json missing or empty: cue timing cannot be checked")
    elif not legacy and scenes:
        starts, _, total = timeline(w, scenes, dur)
        if prev_end > total + 0.5:
            bad.append(f"last cue ends at {prev_end:.1f}s but the video is {total:.1f}s: timing does not match the voice on the scene timeline")
        for k in sorted(dur):
            t = starts.get(k)
            if t is None:
                continue
            if not any(a <= t + 1.0 and b >= t + min(0.4, dur[k] / 2) for a, b in spans):
                bad.append(f"line {k} has no cue while it is spoken (starts at {t:.1f}s: scene start plus the voice before it in that scene)")
            elif any(a < t - 1.2 and b > t + 1.2 for a, b in spans):
                bad.append(f"a cue runs from the line before into line {k} at {t:.1f}s: the subtitle timing has drifted")
    else:
        # A line starts after the voice before it, plus up to 0.3 s of padding for each earlier scene.
        order = {line: i for i, s in enumerate(scenes) for line in s.get("lines", [])}
        total, t = sum(dur.values()), 0.0
        if prev_end > total + 0.3 * max(len(scenes), 1) + 0.5:
            bad.append(f"last cue ends at {prev_end:.1f}s but the voice is {total:.1f}s: timing does not match the voice")
        for k in sorted(dur):
            hi = t + dur[k] + 0.3 * order.get(k, 0) + 0.1
            if not any(min(b, hi) - max(a, t - 0.1) >= 0.2 for a, b in spans):
                bad.append(f"line {k} has no cue while it is spoken (about {t:.1f}s)")
            t += dur[k]
    report("sub", bad, f"{n} cues (max {maxchars} display chars for {lang}; word breaks: check by hand)")


# ---------- stage 7b: sound ----------
def sound(w, scenes):
    cues = json.loads((w / "07_sound/cues.json").read_text(encoding="utf-8-sig"))
    sdur = {}
    for s in scenes:
        p = w / f"06_scene/scene_{s['no']:02d}.mp4"
        sdur[s["no"]] = duration(p) if p.exists() else float(s.get("duration") or 0)
    lic_path = w / "licence.md"
    lic = lic_path.read_text(encoding="utf-8-sig") if lic_path.exists() else None
    bad, covered = [], set()
    if lic is None:
        bad.append("licence.md missing")
    if not scenes:
        bad.append("storyboard has no scenes: cue coverage cannot be checked")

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


def envelope(a, step=1600):
    """Loudness of each 100 ms, so two recordings of the same words can be compared whatever their level."""
    return [sum(abs(x) for x in a[i:i + step:8]) for i in range(0, len(a) - step + 1, step)]


def differs(a, b):
    n = min(len(a), len(b))
    if n < 3:
        return False
    ma, mb = sum(a[:n]) / n or 1, sum(b[:n]) / n or 1
    return sum(abs(x / ma - y / mb) for x, y in zip(a[:n], b[:n])) / n > 0.35


def pcm(path, sr=16000):
    """Mono 16-bit samples as an array('h') via ffmpeg (stdlib only)."""
    from array import array
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                       capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg could not read {Path(path).name}")
    a = array("h")
    a.frombytes(r.stdout[: len(r.stdout) // 2 * 2])
    return a


def win_db(a, sr=16000, win=0.4):
    """RMS in dBFS per window."""
    import math
    n = int(sr * win)
    res = []
    for i in range(0, len(a) - n + 1, n):
        s = sum(x * x for x in a[i:i + n]) / n
        res.append(20 * math.log10(max(math.sqrt(s) / 32768, 1e-9)))
    return res


def cue_used(w, kind):
    f = w / "07_sound/cues.json"
    try:
        return bool(json.loads(f.read_text(encoding="utf-8-sig")).get(kind))
    except Exception:
        return False


def stem_levels(st, total):
    """Compare each non-voice stem to the voice, in windows where speech plays. Returns (problems, summary).
    total is the length of final.mp4: a stem much shorter than it would leave part of the mix unchecked."""
    bad, parts = [], []

    def samples(name):
        a = pcm(st / f"{name}.wav")
        if len(a) / 16000 < total - 2.0:
            bad.append(f"{name}.wav is {len(a) / 16000:.1f}s but final.mp4 is {total:.1f}s: write every stem at full length")
        return a

    v = win_db(samples("voice"))
    spoken = sorted(x for x in v if x > STEM_MIN_VOICE_DB)
    if not spoken:
        return bad + ["voice.wav has no speech (silent or too quiet): stem levels cannot be checked"], ""
    ref = spoken[len(spoken) // 2]  # median speech level; word tails and pauses far below it are skipped
    gate_v = ref - SPEECH_WINDOW_DB
    for name, limit in (("sfx", SFX_BELOW_VOICE_DB), ("music", BED_BELOW_VOICE_DB), ("ambience", BED_BELOW_VOICE_DB)):
        f = st / f"{name}.wav"
        if not f.exists():
            if name == "sfx":
                bad.append("08_mix/stems/sfx.wav missing")
            elif cue_used(st.parent.parent, name):
                bad.append(f"08_mix/stems/{name}.wav missing: cues.json uses {name}, so its level against the voice cannot be checked")
            continue
        s = win_db(samples(name))
        n = min(len(v), len(s))
        over = [(i, s[i] - v[i]) for i in range(n) if v[i] > gate_v and s[i] > -60 and s[i] - v[i] > -limit]
        worst = max((d for _, d in over), default=-99.0)
        if over:
            need = worst + limit
            bad.append(f"{name} is within {limit:.0f} dB of the voice in {len(over)} speech windows "
                       f"(first at {over[0][0] * 0.4:.1f}s, worst {worst:+.1f} dB): lower {name} by at least {need:.0f} dB or duck it harder")
        parts.append(f"{name} ok")
    return bad, ", ".join(parts)


def stem_peak(path):
    m = re.search(r"max_volume:\s*(-?[\d.]+) dB", run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"]))
    return float(m.group(1)) if m else None


# ---------- stage 8: mix ----------
def mix(w, scenes=()):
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
    if choices_of(w).get("legacy") is not True:
        size = video_size(p)
        if not size:
            bad.append("final.mp4 has no video stream")
        elif min(size) < MIN_SIDE:
            bad.append(f"final.mp4 is {size[0]}x{size[1]}, below 1080p (H6)")
        want = format_of(w)
        if size and want:
            v = next(x for x in probe(p)["streams"] if x["codec_type"] == "video")
            n, d2 = (v["r_frame_rate"].split("/") + ["1"])[:2]
            fps = float(n) / float(d2 or 1)
            if tuple(size) != want[:2] or abs(fps - want[2]) > 0.05:
                bad.append(f"final.mp4 is {size[0]}x{size[1]}@{fps:g}, the brief says {brief_val(w, 'format')}")
        parts_on_disk = [w / f"06_scene/scene_{sc['no']:02d}.mp4" for sc in scenes]
        length = duration(p)
        if parts_on_disk and all(x.exists() for x in parts_on_disk):
            expected = sum(duration(x) for x in parts_on_disk)
            if abs(length - expected) > 0.5 + 0.01 * len(parts_on_disk):
                bad.append(f"final.mp4 is {length:.1f}s, its {len(parts_on_disk)} scenes add up to {expected:.1f}s: join them again")
        if "short" in (brief_val(w, "platform") or "").lower() and length > 180:
            bad.append(f"final.mp4 is {length:.0f}s: YouTube Shorts takes 180 s at most")
    st = w / "08_mix/stems"
    if (st / "voice.wav").exists():
        b2, parts = stem_levels(st, duration(p))
        bad += b2
        msg += f"; under speech: {parts}" if parts else ""
    else:
        bad.append("08_mix/stems/voice.wav missing: write the stems (voice, sfx, music, ambience) so levels can be checked")
    report("mix", bad, msg)


# ---------- approvals, stage 10: publish ----------
def _cell(v):
    return (v or "").strip().strip("|").strip()


def approvals(w):
    """When the brief names an approver: A (script) always, B once a second scene is rendered. The style proof answer when it is on.
    Run it after approval A at stage 2 and again before rendering the other scenes."""
    m = json.loads((w / "manifest.json").read_text(encoding="utf-8-sig"))
    ap = _cell(brief_val(w, "approver")).lower()
    bad, parts = [], []
    named = bool(ap) and not re.match(r"(none|no\b|n/a|-|\u0e44\u0e21\u0e48|\u65e0|\u6ca1\u6709)", ap)
    scenes = list((w / "06_scene").glob("scene_*.mp4")) if (w / "06_scene").exists() else []
    if named:
        rec = m.get("approvals") or {}
        need = ("A", "B") if len(scenes) > 1 or (w / "08_mix/final.mp4").exists() else ("A",)
        for k in need:
            r = rec.get(k) or rec.get(k.lower())
            if not isinstance(r, dict) or not r.get("who") or not r.get("when"):
                bad.append(f"approval {k} not recorded in manifest.json approvals (needs who and when)")
        parts.append(f"{' and '.join(need)} recorded" if not bad else "")
    else:
        parts.append("no approver named")
    proof = _cell(brief_val(w, "style proof stop")).lower()
    off = bool(re.match(r"(off|no\b|\u0e1b\u0e34\u0e14|\u5173)", proof))
    if off and choices_of(w).get("legacy") is not True and choice_problem(choices_of(w), "style_proof_stop"):
        bad.append("the brief turns the style proof stop off, but choices.json has no style_proof_stop choice from the user")
    if scenes and not off:
        sp = m.get("style_proof") or {}
        if not (isinstance(sp, dict) and sp.get("answer") and sp.get("who") and sp.get("when")):
            bad.append("style proof answer not recorded in manifest.json style_proof (answer, who, when)")
        else:
            parts.append("style proof recorded")
    started = (w / "02_script/storyboard.json").exists() or (w / "04_voice/durations.json").exists()
    if choices_of(w).get("legacy") is not True:
        sp = m.get("script_proof")
        if _cell(brief_val(w, "script stop")).lower().startswith("on") and started:
            if not (isinstance(sp, dict) and sp.get("answer") and sp.get("who") and sp.get("when")):
                bad.append("script proof answer not recorded in manifest.json script_proof (answer, who, when): show the script and facts before making voice")
        said = [p.read_text(encoding="utf-8-sig") for p in (w / "01_news/facts.md", w / "02_script/script.md") if p.exists()]
        records = {"A": (m.get("approvals") or {}).get("A") or (m.get("approvals") or {}).get("a"), "script_proof": sp}
        now = {k: [digest("\n".join(said)), digest(json.dumps(r, sort_keys=True, ensure_ascii=False))] for k, r in records.items() if r and said}
        if now:
            for name in made_from(w / "00_brief/approved.json", now):
                bad.append(f"facts or script changed after {name} was given: show them again and record the new answer with its date and time (like 2026-12-30 14:05)")
    if is_long(w):
        stop = _cell(brief_val(w, "chapter proof stop")).lower()
        skip = bool(re.match(r"(off|no\b|\u0e1b\u0e34\u0e14|\u5173)", stop))
        if skip and choice_problem(choices_of(w), "chapter_proof_stop"):
            bad.append("the brief turns the chapter proof stop off, but choices.json has no chapter_proof_stop choice from the user")
        later = {n for _, ls in [c for c in chapters_of(w) if c[0] is not None][1:] for n in ls}
        board_file = w / "02_script/storyboard.json"
        data = json.loads(board_file.read_text(encoding="utf-8-sig")) if board_file.exists() else []
        drawn = (w / "08_mix/final.mp4").exists() or any(
            later & set(s.get("lines", [])) and (w / f"06_scene/scene_{s['no']:02d}.mp4").exists()
            for s in (data["scenes"] if isinstance(data, dict) else data))
        if drawn and not skip:
            cp = m.get("chapter_proof")
            proof_file = w / "06_scene/chapter_proof.mp4"
            if not (isinstance(cp, dict) and cp.get("answer") and cp.get("who") and cp.get("when")):
                bad.append("chapter proof answer not recorded in manifest.json chapter_proof (answer, who, when): show chapter 1 before drawing the rest")
            elif not proof_file.exists():
                bad.append("06_scene/chapter_proof.mp4 missing (chapter 1 as the user saw it)")
            else:
                size = video_size(proof_file)
                if not size or min(size) < MIN_SIDE:
                    bad.append("06_scene/chapter_proof.mp4 is below 1080p (H6) or not a video")
                elif format_of(w) and tuple(size) != format_of(w)[:2]:
                    bad.append(f"06_scene/chapter_proof.mp4 is {size[0]}x{size[1]}, the brief says {brief_val(w, 'format')}")
                else:
                    named = [c for c in chapters_of(w) if c[0] is not None]
                    dfile = w / "04_voice/durations.json"
                    said = json.loads(dfile.read_text(encoding="utf-8-sig")) if dfile.exists() else {}
                    need = sum(float(v) for k, v in said.items() if named and int(k) in named[0][1])
                    if duration(proof_file) < need - 1.0:
                        bad.append(f"06_scene/chapter_proof.mp4 is {duration(proof_file):.0f}s, chapter 1 has {need:.0f}s of voice: put the whole chapter in it")
            if not bad:
                parts.append("chapter proof recorded")
    report("approvals", bad, "; ".join(x for x in parts if x))


def has_fail(text):
    """A FAIL verdict in a QA report; a count like '0 FAIL' or 'FAIL: 0' is not one."""
    return bool(re.search(r"\bFAIL\b", re.sub(r"(?i)\b(?:0|no|zero)\s+fail\w*|\bfail\w*\s*[:=]\s*0\b", "", text)))


def publish(w, scenes=(), dur=None):
    """10_publish/publish.md: title, description, disclosure, thumbnail, SRT, UTM on links, full licence log."""
    pd = w / "10_publish"
    txt = (pd / "publish.md").read_text(encoding="utf-8-sig")
    low = txt.lower()
    bad = []
    heads = {h.strip().lower(): body for h, body in re.findall(r"(?m)^##\s+(.+?)\s*$\n((?:.*\n?)*?)(?=^##\s|\Z)", txt)}
    for h in ("title", "description", "disclosure"):
        if not (heads.get(h) or "").strip():
            bad.append(f"publish.md has no '## {h.capitalize()}' section with text")
    dis = heads.get("disclosure", "") + "\n" + heads.get("description", "")
    ai = r"(?<![a-z])a\.?i\.?(?![a-z])|synthetic|synthesi[sz]ed|generated|computer|\u0e40\u0e2d\u0e44\u0e2d|\u0e2a\u0e31\u0e07\u0e40\u0e04\u0e23\u0e32\u0e30\u0e2b\u0e4c|\u0e1b\u0e31\u0e0d\u0e0d\u0e32\u0e1b\u0e23\u0e30\u0e14\u0e34\u0e29\u0e10\u0e4c|\u4eba\u5de5\u667a\u80fd|\u5408\u6210"
    spoke = r"voice|narrat|speech|\u0e40\u0e2a\u0e35\u0e22\u0e07|\u0e1e\u0e32\u0e01\u0e22\u0e4c|\u58f0|\u97f3"
    tts = r"text.to.speech|(?<![a-z])tts(?![a-z])"
    if not any((re.search(ai, l, re.I) and re.search(spoke, l, re.I)) or re.search(tts, l, re.I) for l in dis.splitlines()):
        bad.append("no AI-voice disclosure: one line in Disclosure or Description must say the voice is AI-generated")
    thumbs = [t for t in pd.glob("thumbnail.*") if t.stat().st_size > 0]
    if not thumbs:
        bad.append("10_publish/thumbnail.* missing or empty")
    elif choices_of(w).get("legacy") is not True:
        size = video_size(thumbs[0])
        if not size or min(size) < MIN_SIDE:
            bad.append(f"{thumbs[0].name} is below 1080p (H6) or not an image")
        else:
            want = format_of(w)
            if want and (size[0] > size[1]) != (want[0] > want[1]):
                bad.append(f"{thumbs[0].name} is {size[0]}x{size[1]}: give it the same shape as the video")
            if "youtube" in (brief_val(w, "platform") or "").lower() and thumbs[0].stat().st_size > 2_000_000:
                bad.append(f"{thumbs[0].name} is over 2 MB (YouTube's limit)")
    if "youtube" in (brief_val(w, "platform") or "").lower():
        title = (heads.get("title") or "").strip()
        if len(title) > 100:
            bad.append(f"title is {len(title)} characters (YouTube takes 100)")
        size_bytes = len((heads.get("description") or "").strip().encode("utf-8"))
        if size_bytes > 5000:
            bad.append(f"description is {size_bytes} bytes (YouTube takes 5000; a Thai letter is 3)")
    if captions_of(w) != "none" and not (pd / "subs.srt").exists():
        bad.append("10_publish/subs.srt missing")
    urls = re.findall(r"https?://\S+", heads.get("description", ""))
    cited = "".join((w / f).read_text(encoding="utf-8-sig") for f in ("01_news/facts.md", "licence.md") if (w / f).exists())
    plain = [u for u in urls if "utm_" not in u and u.rstrip(").,") not in cited]
    if plain:
        bad.append(f"{len(plain)} Description link(s) without utm_ parameters")
    if is_long(w):
        blocks, block = [], []
        for l in heads.get("description", "").splitlines() + ["end"]:
            t = re.match(r"\s*(?:(\d+):)?(\d{1,2}):([0-5]\d)[ \t]+\S", l)
            if t:
                block.append(int(t.group(1) or 0) * 3600 + int(t.group(2)) * 60 + int(t.group(3)))
            elif block and l.strip():
                blocks.append(block)
                block = []
        stamps = next((b for b in blocks if b[0] == 0), max(blocks, key=len, default=[]))
        want = len([c for c in chapters_of(w) if c[0] is not None])
        if len(stamps) < CHAPTERS_MIN or (want and len(stamps) != want):
            bad.append(f"Description needs a chapter list, one '0:00 Title' line per script chapter ({want}), found {len(stamps)}")
        elif stamps[0] != 0 or any(b - a < CHAPTER_GAP for a, b in zip(stamps, stamps[1:])):
            bad.append(f"chapter times must start at 0:00 and be {CHAPTER_GAP}s or more apart")
        elif scenes and dur and want:
            line_at = timeline(w, scenes, dur)[0]
            real = [line_at.get(ls[0]) for title, ls in chapters_of(w) if title is not None and ls]
            off = [(a, b) for a, b in zip(stamps, real) if b is not None and abs(a - b) > 2]
            if off:
                a, b = off[0]
                bad.append(f"chapter time {a // 60}:{a % 60:02d} does not match the video: that chapter starts at {int(b) // 60}:{int(b) % 60:02d}")
    qa_file = w / "09_qa/qa_report.md"
    if qa_file.exists() and has_fail(qa_file.read_text(encoding="utf-8-sig")):
        bad.append("09_qa/qa_report.md still has a FAIL line")
    lic = w / "licence.md"
    if not lic.exists() or not lic.read_text(encoding="utf-8-sig").strip():
        bad.append("licence.md missing or empty")
    else:
        lt = lic.read_text(encoding="utf-8-sig")
        if not re.search(r"(?i)voice|\u0e40\u0e2a\u0e35\u0e22\u0e07\u0e1e\u0e39\u0e14|\u0e40\u0e2a\u0e35\u0e22\u0e07\u0e1e\u0e32\u0e01\u0e22\u0e4c|\u914d\u97f3|voxcpm|niwat|premwadee|eleven ?labs|edge-tts|google (cloud )?tts|azure (tts|speech)|text.to.speech|(?<![a-z])tts(?![a-z])", lt):
            bad.append("licence.md has no voice entry")
        cues = w / "07_sound/cues.json"
        if cues.exists():
            try:
                c = json.loads(cues.read_text(encoding="utf-8-sig"))
                files = {x.get("file") for k in ("music", "ambience", "sfx") for x in c.get(k, []) if isinstance(x, dict) and x.get("file")}
                miss = sorted(f for f in files if f not in lt)
                if miss:
                    bad.append(f"licence.md misses {len(miss)} sound files, first {miss[0]}")
            except Exception:
                bad.append("07_sound/cues.json unreadable for the licence check")
    std = house_text()
    if std and choices_of(w).get("legacy") is not True:
        ids = re.findall(r"(?m)^\|\s*(H\d+)\s*\|", std)
        qa = w / "09_qa/qa_report.md"
        report_text = qa.read_text(encoding="utf-8-sig") if qa.exists() else ""
        missing = []
        for i in ids:
            found = re.findall(rf"(?m)^[\s|>*-]*{i}\b[^A-Za-z\n]*(PASS|FAIL|N/A)\b(?!\s*/)(.*)$", report_text)
            if not found or not all(st == "PASS" or (st == "N/A" and re.search(r"\w", rest)) for st, rest in found):
                missing.append(i)
        if missing:
            bad.append(f"09_qa/qa_report.md: house rule {', '.join(missing)} not PASS (one line each, 'H1 PASS: evidence'; N/A needs a reason)")
    report("publish", bad, "pack complete, licence log covers voice and every sound file, house rules reported")


# ---------- helpers: flat area, contact sheet ----------
def flat_info(img, grid="16x9", std=6.0):
    import numpy as np
    from PIL import Image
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
    box = None
    if worst[1]:
        ys, xs = [c[0] for c in worst[1]], [c[1] for c in worst[1]]
        box = f"x {min(xs)/gx:.2f}-{(max(xs)+1)/gx:.2f}, y {min(ys)/gy:.2f}-{(max(ys)+1)/gy:.2f}"
    return worst[0] / (gx * gy), box


def flat(img, grid="16x9", std=6.0):
    try:
        import numpy, PIL  # noqa: F401
    except ImportError:
        return out(False, "flat", "needs Pillow and numpy")
    frac, box = flat_info(img, grid, std)
    if frac >= 1 / 8:
        out(False, "flat", f"empty area {frac:.0%} of frame at {box}: look at this crop")
    else:
        out(True, "flat", f"largest flat area {frac:.0%} (limit 12%)")


def hex_rgb(h):
    return tuple(int(h[k:k + 2], 16) for k in (1, 3, 5))


def palette_frac(img, palette, dist=PALETTE_DIST):
    import numpy as np
    from PIL import Image
    pic = Image.open(img).convert("RGB")
    a = np.asarray(pic.resize((108, 192) if pic.height > pic.width else (192, 108)), dtype=float).reshape(-1, 3)
    P = np.array([hex_rgb(c) for c in palette], dtype=float)
    d = np.sqrt(((a[:, None, :] - P[None, :, :]) ** 2).sum(axis=2)).min(axis=1)
    return float((d <= dist).mean())


def rel_lum(rgb):
    def f(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (f(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def text_contrast(img, box):
    """WCAG ratio between the two dominant tones in a box (Otsu split on brightness). Returns (ratio, why_not)."""
    import numpy as np
    from PIL import Image
    im = Image.open(img).convert("RGB")
    W, H = im.size
    x, y, bw, bh = box
    if max(box) <= 1.0:
        x, y, bw, bh = x * W, y * H, bw * W, bh * H
    a = np.asarray(im.crop((int(x), int(y), int(x + bw), int(y + bh))), dtype=float)
    if a.size == 0:
        return None, "box is outside the image"
    px = a.reshape(-1, 3)
    g = px.mean(axis=1)
    hist, _ = np.histogram(g, bins=256, range=(0, 255))
    total, sum_all, wb, sb, best, thr = g.size, (np.arange(256) * hist).sum(), 0, 0.0, 0.0, 127
    for k in range(256):
        wb += hist[k]
        wf = total - wb
        if wb == 0:
            continue
        if wf == 0:
            break
        sb += k * hist[k]
        v = wb * wf * (sb / wb - (sum_all - sb) / wf) ** 2
        if v > best:
            best, thr = v, k
    hi, lo = px[g > thr], px[g <= thr]
    if len(hi) < 0.005 * total or len(lo) < 0.005 * total:
        return None, "no text-like contrast in the box (text missing or box wrong)"
    l1, l2 = sorted((rel_lum(hi.mean(axis=0)), rel_lum(lo.mean(axis=0))), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05), ""


# ---------- stage 2b/6: look (style card, characters, previews) ----------
def style_card(w):
    p = w / "00_brief/style.json"
    if not p.exists():
        return None, ["00_brief/style.json missing (style card: references/look.md)"]
    try:
        s = json.loads(p.read_text(encoding="utf-8-sig"))
    except ValueError as e:
        return None, [f"style.json is not valid JSON ({e})"]
    bad = [f"style.json missing '{k}'" for k in ("engine", "style", "line", "texture") if not str(s.get(k, "")).strip()]
    pal = s.get("palette", [])
    if len(pal) < 4 or not all(isinstance(c, str) and HEX.match(c) for c in pal):
        bad.append("style.json palette needs 4+ colours written like #A5AF9D")
    for k, ok in (("text_on_screen", TEXT_RULES), ("sample_assets", SAMPLE_ASSETS), ("asset_source", ASSET_SOURCES)):
        if s.get(k) not in ok:
            bad.append(f"style.json {k} must be one of {'/'.join(ok)}")
    if s.get("captions", "burn") not in CAPTIONS:
        bad.append("style.json captions must be burn, sidecar or none")
    c = choices_of(w).get("captions")
    said = str(c.get("value", "") if isinstance(c, dict) else "").strip().lower()
    if said in CAPTIONS and s.get("captions", "burn") != said:
        bad.append(f"style.json captions is '{s.get('captions', 'burn')}' but the user chose '{said}'")
    if "flat_std" in s and not isinstance(s["flat_std"], (int, float)):
        bad.append("style.json flat_std must be a number (default 6; use about 3 for fine paper grain)")
    if s.get("sample_assets") in ("generated", "mixed") and s.get("asset_source") == "code" and s.get("lower_quality_accepted") is not True:
        bad.append("style sample uses generated art but scenes are drawn in code: the user must accept lower quality (lower_quality_accepted) or choose another asset source")
    return s, bad


def characters(w):
    p = w / "00_brief/characters.json"
    if not p.exists():
        return {}, []  # allowed when no hero recurs; look() checks that
    try:
        data = json.loads(p.read_text(encoding="utf-8-sig"))
    except ValueError as e:
        return {}, [f"characters.json is not valid JSON ({e})"]
    bad, by_name = [], {}
    for c in data.get("characters", []):
        name = str(c.get("name", "")).strip()
        if not name:
            bad.append("a character has no name")
            continue
        by_name[name.lower()] = c
        parts, kind, hero = c.get("parts", []), c.get("kind"), bool(c.get("hero"))
        zs = [x.get("z") for x in parts]
        if not all(isinstance(z, int) for z in zs) or len(set(zs)) != len(zs):
            bad.append(f"{name}: every part needs its own whole-number z (back to front)")
        need = 30 if hero and kind in ("person", "animal") else 15
        if len(parts) < need:
            bad.append(f"{name}: {len(parts)} parts, needs {need}")
        if hero and kind in ("person", "animal") and len(c.get("expressions", [])) < 5:
            bad.append(f"{name}: hero needs 5+ expressions")
        if kind == "person" and not str(c.get("head_to_body", "")).strip():
            bad.append(f"{name}: no head_to_body ratio")
        for x in parts:
            if re.search(r"hair|beard", str(x.get("name", "")).lower()) and not re.search(r"behind|in front", str(x.get("note", "")).lower()):
                bad.append(f"{name}: part '{x.get('name')}' must say in its note whether it sits behind or in front of the body")
    return by_name, bad


def txt_of(t):
    return t if isinstance(t, str) else str(t.get("text", ""))


def outside_frame(box, size, shorts, reels=False):
    """Why a text box [x, y, w, h] (pixels or fractions) is cut off, or under the buttons of a vertical player."""
    try:
        x, y, bw, bh = (float(v) for v in box)
    except (TypeError, ValueError):
        return None  # the contrast check reports a box it cannot read
    if max(x, y, bw, bh) > 1.5:
        x, y, bw, bh = x / size[0], y / size[1], bw / size[0], bh / size[1]
    if x < -0.005 or y < -0.005 or x + bw > 1.005 or y + bh > 1.005:
        return "runs off the frame"
    if shorts and reels and (y < 0.14 or y + bh > 0.65 or x < 0.06 or x + bw > 0.94):
        return "is under the Reels controls (keep headlines out of the top 14%, bottom 35%, sides 6%)"
    if shorts and not reels and (y < 0.10 or y + bh > 0.78 or x + bw > 0.88):
        return "is where the vertical player puts its buttons and captions (keep headlines out of the top 10%, bottom 22%, right 12%)"
    return None


def look(w, scenes):
    style, bad = style_card(w)
    chars, b = characters(w)
    bad += b
    if not scenes:
        sp = w / "02_script/storyboard.json"
        if sp.exists():
            d = json.loads(sp.read_text(encoding="utf-8-sig"))
            scenes = d["scenes"] if isinstance(d, dict) else d
    rule = style.get("text_on_screen") if style else None
    if not (w / "00_brief/characters.json").exists():
        seen = {}
        for s in scenes:
            h = str(s.get("hero", "")).strip().lower()
            if h:
                seen[h] = seen.get(h, 0) + 1
        rec = sorted(h for h, n in seen.items() if n > 1)
        if rec:
            bad.append(f"hero '{rec[0]}' recurs in {seen[rec[0]]} scenes but 00_brief/characters.json is missing (references/look.md, character sheet)")
    for s in scenes:
        no = s.get("no")
        if not str(s.get("acting", "")).strip():
            bad.append(f"scene {no} has no acting (hero pose or action)")
        c = chars.get(str(s.get("hero", "")).strip().lower())
        ex = str(s.get("expression", "")).strip()
        if c and c.get("expressions") and ex not in c["expressions"]:
            bad.append(f"scene {no} expression '{ex}' is not on {c['name']}'s sheet")
        st = s.get("screen_text", [])
        if not isinstance(st, list):
            bad.append(f"scene {no} screen_text must be a list")
            continue
        if rule == "none" and st:
            bad.append(f"scene {no} has readable text but the style allows none (screens and signs too: use pictograms)")
        if rule == "short" and (len(st) > 1 or any(disp_len(txt_of(x)) > 40 for x in st)):
            bad.append(f"scene {no} text over the style's limit (one phrase, 40 chars)")
    prev, started = {}, False
    for s in scenes:
        no = s.get("no")
        img, mp4 = w / f"06_scene/preview_{no:02d}.png", w / f"06_scene/scene_{no:02d}.mp4"
        if img.exists():
            prev[no] = img
        elif mp4.exists():
            bad.append(f"scene {no} has no preview_{no:02d}.png")
        started = started or img.exists() or mp4.exists()
    if started and any(c.get("hero") for c in chars.values()) and not (w / "00_brief/character_sheet.png").exists():
        bad.append("00_brief/character_sheet.png missing (every hero, all expressions, on one image)")
    if prev:
        try:
            import numpy, PIL  # noqa: F401
        except ImportError:
            bad.append("previews need Pillow and numpy to be checked")
            prev = {}
    pal_ok = style and len(style.get("palette", [])) >= 4 and all(isinstance(c, str) and HEX.match(c) for c in style["palette"])
    for s in scenes:
        no, img = s.get("no"), prev.get(s.get("no"))
        if not img:
            continue
        legacy = choices_of(w).get("legacy") is True
        size = video_size(img)
        if not legacy:
            want = format_of(w)
            if not size or min(size) < MIN_SIDE:
                bad.append(f"scene {no} preview is below 1080p (H6)")
            elif want and tuple(size) != want[:2]:
                bad.append(f"scene {no} preview is {size[0]}x{size[1]}, the brief says {want[0]}x{want[1]}")
        tall = bool(size) and size[1] > size[0]
        if pal_ok:
            f = palette_frac(img, style["palette"])
            if f < PALETTE_MIN:
                bad.append(f"scene {no} only {f:.0%} of pixels near the style palette (min {PALETTE_MIN:.0%})")
        for x in s.get("screen_text", []) if isinstance(s.get("screen_text"), list) else []:
            box = x.get("box") if isinstance(x, dict) else None
            if not box:
                bad.append(f"scene {no} screen_text has no box [x,y,w,h]")
                continue
            if not legacy and size:
                out_of = outside_frame(box, size, tall and bool(x.get("large")), "reel" in (brief_val(w, "platform") or "").lower())
                if out_of:
                    bad.append(f"scene {no} text {out_of}")
            r, why = text_contrast(img, box)
            need = CONTRAST_LARGE if x.get("large") else CONTRAST_MIN
            if r is None:
                bad.append(f"scene {no} text box: {why}")
            elif r < need:
                bad.append(f"scene {no} text contrast {r:.1f}:1, needs {need}:1")
        fstd = style.get("flat_std", 6) if style and isinstance(style.get("flat_std", 6), (int, float)) else 6
        fr, box = flat_info(img, grid="9x16" if tall and not legacy else "16x9", std=float(fstd))
        if fr >= 1 / 8:
            bad.append(f"scene {no} empty area {fr:.0%} at {box}")
    report("look", bad, f"style card, {len(chars)} characters, {len(prev)} previews (palette, text contrast, empty areas). Match to the style sample: by eye at the style proof")


def sheet(video, outdir, every=2, cols=3, rows=3, width=480, start=0.0, end=None):
    Path(outdir).mkdir(parents=True, exist_ok=True)
    if not Path(video).is_file():
        return out(False, "sheet", f"{video} not found")
    for old in Path(outdir).glob("sheet_[0-9][0-9]*.png"):  # our own output: a shorter render must not leave old frames to be reviewed
        old.unlink()
    cut = ["-ss", str(start)] + (["-to", str(end)] if end else [])
    vf = f"fps=1/{every},scale={width}:-1,tile={cols}x{rows}"
    run(["ffmpeg", "-y", "-hide_banner", *cut, "-i", str(video), "-vf", vf, str(Path(outdir) / "sheet_%02d.png")])
    n = len(list(Path(outdir).glob("sheet_[0-9][0-9]*.png")))
    out(n > 0, "sheet", f"{n} sheets in {outdir} ({cols}x{rows} frames each, one frame per {every}s)")


# ---------- main ----------
def opt(args, name, default):
    return args[args.index(name) + 1] if name in args else default


NODE_MIN = {"shorts": 20}  # Node major version an engine needs, when its docs name one
KEYS = {"google": ("GOOGLE_TTS_API_KEY",), "gemini": ("GOOGLE_TTS_API_KEY",), "eleven": ("ELEVENLABS_API_KEY",),
        "azure": ("AZURE_SPEECH_KEY", "AZURE_SPEECH_REGION")}
# A finished output older than one of these inputs was not rebuilt after a loop-back.
STALE = {"script": ["01_news/facts.md"], "reading": ["02_script/script.md"], "sub": ["04_voice/durations.json"],
         "mix": ["04_voice/durations.json", "06_scene/scene_*.mp4", "07_sub/subs.srt", "07_sound/cues.json"],
         "qa": ["08_mix/final.mp4"], "publish": ["09_qa/qa_report.md"]}


def has_env(name):
    """True when the variable is set (never printed). A key saved after the app started is only in the registry on Windows."""
    if os.environ.get(name):
        return True
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            return bool(winreg.QueryValueEx(k, name)[0])
    except (ImportError, OSError):
        return False


def has_font(pattern):
    home, win = Path.home(), os.environ.get("WINDIR", "")
    roots = [Path(win) / "Fonts" if win else None, Path(os.environ.get("LOCALAPPDATA") or home) / "Microsoft/Windows/Fonts",
             home / ".fonts", home / ".local/share/fonts", home / "Library/Fonts",
             Path("/Library/Fonts"), Path("/usr/share/fonts"), Path("/usr/local/share/fonts")]
    return any(re.search(pattern, f.name, re.I) for r in roots if r and r.is_dir() for f in r.rglob("*"))


def preflight(w):
    """Everything a run needs, checked before the long part starts, so installs are asked for once."""
    d = choices_of(w)

    def chosen(k):
        c = d.get(k)
        return str(c.get("value", "")).lower() if isinstance(c, dict) else ""

    engine, voice_name, lang = chosen("engine"), chosen("voice"), lang_of(w)[0]
    missing, notes = [], []

    def module(*names):
        return any(importlib.util.find_spec(n) for n in names)

    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            missing.append(f"{tool} on PATH")
    for name, pip in (("PIL", "Pillow"), ("numpy", "numpy")):
        if not module(name):
            missing.append(f"Python package {pip}")
    if shutil.which("ffmpeg") and chosen("captions") not in ("sidecar", "none") and not re.search(r"\sass\s", run(["ffmpeg", "-hide_banner", "-filters"])):
        missing.append("an ffmpeg build with libass (to burn subtitles)")
    if not engine:
        notes.append("engine not chosen yet, engine tools not checked")
    elif "cpp" in engine:
        for tool in ("clang++", "bash"):
            if not shutil.which(tool):
                missing.append(f"{tool} on PATH (references/engine-cpp-3d.md)")
    else:
        if not shutil.which("node"):
            missing.append("Node.js on PATH")
        else:
            major = int((re.match(r"v(\d+)", run(["node", "--version"]).strip()) or [0, 0])[1])
            need = next((v for k, v in NODE_MIN.items() if k in engine), 0)
            if major < need:
                missing.append(f"Node.js {need} or newer (found {major})")
    hf = module("transformers") and module("torch")
    if lang == "th" and not hf:
        missing.append("Python packages transformers and torch (Thai ASR model biodatlab/whisper-th-small-combined)")
    elif lang != "th" and not (hf or module("faster_whisper", "whisper")):
        missing.append("Python packages for ASR: transformers and torch (openai/whisper-small), or faster-whisper")
    if not brief_val(w, "font"):
        for code, pattern, font in (("th", r"sarabun", "Sarabun"), ("zh", r"noto.?sans.?(cjk|sc)", "Noto Sans SC")):
            if lang == code and not has_font(pattern):
                missing.append(f"font {font} (or name the brand font in a 'font:' line of brief.md)")
    if "edge" in voice_name and not module("edge_tts"):
        missing.append("Python package edge-tts")
    if "voxcpm" in voice_name and not module("voxcpm"):
        missing.append("Python package voxcpm (references/voxcpm2.md)")
    for key, names in KEYS.items():
        if key in voice_name and "edge" not in voice_name:
            gone = [n for n in names if not has_env(n)]
            if gone and not (key in ("google", "gemini") and has_env("GOOGLE_APPLICATION_CREDENTIALS")):
                missing.append(f"environment variable {', '.join(gone)} (references/voice-choose.md)")
            break
    if not voice_name:
        notes.append("voice not chosen yet, voice tools not checked")
    note = f" ({'; '.join(notes)})" if notes else ""
    report("preflight", [f"missing {m}" for m in missing], f"tools, packages, font and key present{note}")


def stale_input(w, name):
    """The newest input that is newer than this stage's output, or None."""
    output = {"script": "02_script/script.md", "reading": "03_reading/reading.md", "sub": "07_sub/subs.srt", "mix": "08_mix/final.mp4", "qa": "09_qa/qa_report.md", "publish": "10_publish/publish.md"}.get(name)
    if not output or not (w / output).exists():
        return None
    inputs = [p for pattern in STALE[name] for p in w.glob(pattern)]
    newest = max(inputs, key=lambda p: p.stat().st_mtime, default=None)
    if newest and newest.stat().st_mtime > (w / output).stat().st_mtime + 1:
        return newest.relative_to(w).as_posix()
    return None


def status(w):
    """List which stage outputs exist. Files are the truth, not manifest.json. Run the gates for pass/fail."""
    w = Path(w)
    rows = [("0", "brief", ["00_brief/brief.md", "00_brief/style.json", "00_brief/choices.json"]), ("1", "facts", ["01_news/facts.md"]),
            ("2", "script", ["02_script/script.md"]), ("3", "reading", ["03_reading/reading.md"]), ("4", "voice", "clips"),
            ("2b", "storyboard", ["02_script/storyboard.json"]),
            ("5", "map", None), ("6", "scene", "scenes"), ("7", "sub", ["07_sub/subs.srt"]),
            ("7b", "sound", ["07_sound/cues.json"]), ("8", "mix", ["08_mix/final.mp4"]),
            ("9", "qa", ["09_qa/qa_report.md"]), ("10", "publish", ["10_publish/publish.md"])]
    nxt = None
    for no, name, need in rows:
        if need is None:
            have = any((w / "05_map").glob("*.png")) if (w / "05_map").exists() else False
            print(f"{no:>3} {name:<10} {'done' if have else 'none (skip if the script names no places)'}")
            continue
        if need == "clips":
            sc = w / "02_script/script.md"
            nums = [int(x) for x in re.findall(r"(?m)^\s*(\d+)\.\s", sc.read_text(encoding="utf-8-sig"))] if sc.exists() else []
            total = len(nums) or None
            n = sum((w / "04_voice" / f"line_{i:02d}.wav").exists() for i in nums)
            ok = (w / "04_voice/durations.json").exists() and total is not None and n >= total
            print(f"{no:>3} {name:<10} {'done' if ok else 'todo'} ({n}/{total if total is not None else '?'} line clips)")
        elif need == "scenes":
            total, nos = None, []
            sb = w / "02_script/storyboard.json"
            if sb.exists():
                try:
                    d = json.loads(sb.read_text(encoding="utf-8-sig"))
                    nos = [int(x["no"]) for x in (d["scenes"] if isinstance(d, dict) else d)]
                    total = len(nos)
                except Exception:
                    pass
            n = sum((w / "06_scene" / f"scene_{i:02d}.mp4").exists() for i in nos)
            ok = total is not None and n >= total
            print(f"{no:>3} {name:<10} {'done' if ok else 'todo'} ({n}/{total if total is not None else '?'} scene files)")
        else:
            ok = all((w / f).exists() for f in need)
            if ok and name == "qa":
                ok = not has_fail((w / need[0]).read_text(encoding="utf-8-sig"))
            newer = stale_input(w, name) if name in STALE else None
            ok = ok and not newer
            print(f"{no:>3} {name:<10} {'done' if ok else 'todo'}" + (f" (stale: {newer} is newer, do this stage again)" if newer else ""))
        if not ok and nxt is None:
            nxt = f"{no} {name}"
    print(f"NEXT: {nxt or 'none, all outputs exist (run the gates, then stage 9 and 10 checks)'}")
    if (w / "handoff.md").exists():
        print("HANDOFF: handoff.md exists, read it before continuing")


def quiet(fn, *a):
    """Run a check for its return value only: no printing, no pass/fail recorded."""
    n, old = len(results), sys.stdout
    sys.stdout = io.StringIO()
    try:
        return fn(*a)
    finally:
        sys.stdout = old
        del results[n:]


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    if argv[1] in ("status", "preflight"):
        if len(argv) < 3 or not Path(argv[2]).is_dir():
            print(f"usage: gate.py {argv[1]} <work folder that exists>")
            return 2
        if argv[1] == "status":
            status(argv[2])
            return 0
        preflight(Path(argv[2]))
        return 0 if all(results) else 1
    elif argv[1] == "flat":
        flat(argv[2], opt(argv, "--grid", "16x9"), float(opt(argv, "--std", 6)))
    elif argv[1] == "palette":
        st = json.loads(Path(argv[3]).read_text(encoding="utf-8-sig"))
        f = palette_frac(argv[2], st["palette"])
        out(f >= PALETTE_MIN, "palette", f"{f:.0%} of pixels near the style palette (min {PALETTE_MIN:.0%})")
    elif argv[1] == "contrast":
        r, why = text_contrast(argv[2], [float(v) for v in argv[3].split(",")])
        need = CONTRAST_LARGE if "--large" in argv else CONTRAST_MIN
        out(r is not None and r >= need, "contrast", why if r is None else f"{r:.1f}:1 (needs {need}:1)")
    elif argv[1] == "sheet":
        sheet(argv[2], argv[3], float(opt(argv, "--every", 2)), int(opt(argv, "--cols", 3)), int(opt(argv, "--rows", 3)), int(opt(argv, "--width", 480)),
              float(opt(argv, "--from", 0)), opt(argv, "--to", None))
        return 0 if all(results) else 1
    else:
        w = Path(argv[1])
        order = ["brief", "facts", "script", "reading", "voice", "board", "look", "scene", "sub", "sound", "mix", "approvals", "publish"]
        alias = {"0": "brief", "1": "facts", "2": "script", "2b": "board", "3": "reading", "4": "voice", "6": "scene", "7": "sub", "7b": "sound", "8": "mix", "10": "publish"}
        want = [alias.get(x, x) for x in argv[2:]]
        unknown = [x for x in want if x not in order]
        if unknown:
            print(f"unknown stage '{unknown[0]}': use {' '.join(order)} (or 1 2 2b 3 4 6 7 7b 8 10)")
            return 2
        explicit = bool(want)
        want = want or order
        if explicit and "brief" not in want:
            want = ["brief"] + want  # no stage runs on choices the user never made
        sb = "02_script/storyboard.json"
        need = {"brief": [], "facts": ["01_news/facts.md"], "script": ["02_script/script.md"], "board": [sb], "look": [],
                "reading": ["03_reading/reading.md"], "voice": ["04_voice/durations.json"], "scene": ["06_scene", sb],
                "sub": ["07_sub/subs.srt"], "sound": ["07_sound/cues.json", sb], "mix": ["08_mix/final.mp4"],
                "approvals": ["manifest.json"], "publish": ["10_publish/publish.md"]}
        cache = {}

        def get(name):
            """Inputs of a stage, read from the files without printing or counting results, so one stage can run alone."""
            if name in cache:
                return cache[name]
            val = {"ids": set(), "nums": [], "scenes": [], "dur": {}}[name]
            try:
                if name == "ids" and (w / need["facts"][0]).exists():
                    val = quiet(facts, w)
                elif name == "nums" and (w / need["script"][0]).exists():
                    val = quiet(script, w, get("ids"))
                elif name == "scenes" and (w / sb).exists():
                    val = quiet(board, w, get("nums"))
                elif name == "dur" and (w / need["voice"][0]).exists():
                    val = {int(k): float(v) for k, v in json.loads((w / need["voice"][0]).read_text(encoding="utf-8-sig")).items()}
            except Exception:
                pass
            cache[name] = val if val is not None else {"ids": set(), "nums": [], "scenes": [], "dur": {}}[name]
            return cache[name]

        for st in order:
            if st not in want:
                continue
            missing = next((f for f in need[st] if not (w / f).exists()), None)
            if missing:
                if explicit:
                    out(False, st, f"{missing} not found: this stage is not done yet")
                else:
                    print(f"SKIP {st}: {missing} not found")
                continue
            try:
                if st == "brief":
                    if explicit or (w / "00_brief").exists():
                        brief(w)
                elif st == "facts": cache["ids"] = facts(w)
                elif st == "script": cache["nums"] = script(w, get("ids"))
                elif st == "board": cache["scenes"] = board(w, get("nums"))
                elif st == "look": look(w, get("scenes"))
                elif st == "reading": reading(w, get("nums"))
                elif st == "voice": cache["dur"] = voice(w, get("nums"))
                elif st == "scene": scene(w, get("scenes"), get("dur"))
                elif st == "sub": sub(w, get("scenes"), get("dur"))
                elif st == "sound": sound(w, get("scenes"))
                elif st == "mix": mix(w, get("scenes"))
                elif st == "approvals": approvals(w)
                elif st == "publish": publish(w, get("scenes"), get("dur"))
            except Exception as e:  # keep going, report once
                out(False, st, f"error {type(e).__name__}: {e}")
    if not results:
        print("GATE: nothing checked (every stage output is missing)")
        return 1
    ok = sum(results)
    print(f"GATE: {ok} pass, {len(results) - ok} fail")
    return 0 if ok == len(results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
