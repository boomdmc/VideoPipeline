"""Make a 9:16 project from lines of a long video's work folder. See references/cutdown.md.

usage: python cutdown.py <long work> <new work> <first line> <last line> --words "<the user's words>"
"""
import json, math, re, shutil, subprocess, sys
from pathlib import Path


def read(p):
    return p.read_text(encoding="utf-8-sig")


def write(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def writej(p, data):
    write(p, json.dumps(data, ensure_ascii=False, indent=1))


def stop(msg):
    print("FAIL cutdown: " + msg)
    sys.exit(1)


def main(argv):
    if len(argv) < 7 or argv[5] != "--words" or not argv[6].strip():
        print(__doc__)
        return 2
    src, new, first, last, words = Path(argv[1]), Path(argv[2]), int(argv[3]), int(argv[4]), argv[6]
    if new.exists() and any(new.iterdir()):
        stop(f"{new} is not empty")
    keep = list(range(first, last + 1))
    if not keep:
        stop("the last line comes before the first")
    number = {n: i for i, n in enumerate(keep, 1)}
    dur = {int(k): float(v) for k, v in json.loads(read(src / "04_voice/durations.json")).items()}
    missing = [n for n in keep if n not in dur or not (src / f"04_voice/line_{n:02d}.wav").exists()]
    if missing:
        stop(f"line {missing[0]} has no voice clip in {src}")
    total = sum(dur[n] for n in keep)
    if total > 180:
        stop(f"lines {first}-{last} are {total:.0f}s; a short takes 180 s at most")

    data = json.loads(read(src / "02_script/storyboard.json"))
    scenes = sorted(data["scenes"] if isinstance(data, dict) else data, key=lambda s: s["no"])
    inside = []
    for s in scenes:
        hit = [n for n in s.get("lines", []) if n in number]
        if hit and len(hit) != len(s["lines"]):
            stop(f"scene {s['no']} holds lines {s['lines']}: start and end on scene boundaries")
        if hit:
            s = {k: v for k, v in s.items() if k not in ("host_box", "host_reason", "subject_exception", "frame")}
            s["subject"] = {"what": (s.get("subject") or {}).get("what", "")}  # the box is composed again for 9:16
            s["screen_text"], s["no"], s["lines"] = [], len(inside) + 1, [number[n] for n in s["lines"]]
            inside.append(s)

    said = {}
    for l in read(src / "02_script/script.md").splitlines():
        m = re.match(r"\s*(\d+)\.\s+(.*)$", l)
        if m:
            said[int(m.group(1))] = m.group(2)
    rows = []
    for l in read(src / "03_reading/reading.md").splitlines():
        m = re.match(r"\s*(\d+)((?:\.\d+)?\s*:.*)$", l)
        if m and int(m.group(1)) in number:
            rows.append(f"{number[int(m.group(1))]:02d}{m.group(2)}")
    gone = [n for n in keep if n not in said or not any(r.startswith(f"{number[n]:02d}") for r in rows)]
    if gone:
        stop(f"line {gone[0]} is missing from script.md or reading.md in {src}")
    choices = json.loads(read(src / "00_brief/choices.json"))  # every input is read before the first write
    brief = read(src / "00_brief/brief.md")
    fps = re.search(r"(?mi)^\W*format\W*[:=|].*?@\s*([\d.]+)", brief)
    runtime, fmt = str(max(1, math.floor(total + 0.5))), f"1080x1920@{fps.group(1) if fps else '30'}"
    lines = [l for l in brief.splitlines() if not re.match(r"(?i)^\W*(runtime|format|platform|chapter proof stop)\W*[:=|]", l)]
    write(new / "00_brief/brief.md", "\n".join(lines + [f"runtime: {runtime}", f"format: {fmt}", "platform: YouTube Shorts",
                                                        f"cut from: {src.name}, lines {first}-{last}"]) + "\n")
    for key, value in (("runtime", runtime), ("format", fmt)):
        choices[key] = {"value": value, "from": "request", "words": words}
    writej(new / "00_brief/choices.json", choices)
    for rel in ("00_brief/style.json", "00_brief/characters.json", "00_brief/character_sheet.png", "01_news/facts.md", "licence.md"):
        if (src / rel).exists():
            (new / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(src / rel, new / rel)

    write(new / "02_script/script.md", "".join(f"{number[n]}. {said[n]}\n" for n in keep))
    write(new / "03_reading/reading.md", "\n".join(rows) + "\n")
    (new / "04_voice").mkdir(parents=True, exist_ok=True)
    for n in keep:
        shutil.copy(src / f"04_voice/line_{n:02d}.wav", new / f"04_voice/line_{number[n]:02d}.wav")
    writej(new / "04_voice/durations.json", {f"{number[n]:02d}": dur[n] for n in keep})
    asr_file = src / "04_voice/asr.json"
    if asr_file.exists():
        asr = json.loads(read(asr_file))
        out = {f"{number[int(k)]:02d}": v for k, v in asr.items() if k.isdigit() and int(k) in number}
        if asr.get("_confirmed"):
            out["_confirmed"] = [f"{number[int(k)]:02d}" for k in asr["_confirmed"] if int(k) in number]
        if "_skipped" in asr:
            out["_skipped"] = asr["_skipped"]
        writej(new / "04_voice/asr.json", out)
    args = ["ffmpeg", "-y", "-v", "error"]
    for n in keep:
        args += ["-i", str(new / f"04_voice/line_{number[n]:02d}.wav")]
    args += ["-filter_complex", f"concat=n={len(keep)}:v=0:a=1", str(new / "04_voice/voice_all.wav")]
    subprocess.run(args, check=True)
    writej(new / "02_script/storyboard.json", {"scenes": inside})
    writej(new / "manifest.json", {})
    print(f"PASS cutdown: {len(keep)} lines, {len(inside)} scenes, {total:.0f}s, {fmt} in {new}. Next: references/cutdown.md step 3")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as e:
        stop(f"cannot read the long project: {type(e).__name__}: {e}")
