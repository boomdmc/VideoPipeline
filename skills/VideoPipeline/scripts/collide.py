"""House rule H27: find props that pass into each other in a 3D scene.

usage: python collide.py <work folder>

Reads 06_scene/boxes_NN.json (bounding box of every part of every named prop, every 0.1 s),
and 06_scene/contacts.json (intended contacts, each with a reason). See references/collision-check.md.
2D characters and cables are not covered: look at those by eye.
"""
import json
import math
import sys
from pathlib import Path

LIMIT, STEP = 0.015, 0.1  # scene units, seconds


def depth(a, b):
    """How far one of two boxes [x0, y0, z0, x1, y1, z1] must move to stop overlapping (0 or less: they do not)."""
    return min(min(a[i + 3] - b[i], b[i + 3] - a[i]) for i in range(3))


def around(parts):
    return [min(p[i] for p in parts) for i in range(3)] + [max(p[i + 3] for p in parts) for i in range(3)]


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def scene_check(w, no, length, contacts):
    """(problems, samples, allowed pairs, skipped names) for one scene."""
    path = w / f"06_scene/boxes_{no:02d}.json"
    if not path.is_file():
        return [f"scene {no}: 06_scene/{path.name} is missing (export the boxes and run collide.py)"], 0, [], []
    try:
        data = load(path)
        frames = sorted(data["frames"], key=lambda f: float(f["t"]))
        sources = data["sources"]
        times = [float(f["t"]) for f in frames]
        bad, skipped = [], set()
        if not sources:
            bad.append(f"scene {no}: list the scene code files in \"sources\", so a later change is seen")
        for s in sources:
            src = Path(s) if Path(s).is_absolute() else w / s
            if not src.is_file():
                bad.append(f"scene {no}: source {s} not found")
            elif src.stat().st_mtime > path.stat().st_mtime + 1:
                bad.append(f"scene {no}: {s} changed after the boxes were exported: export and check again")
        gaps = [b - a for a, b in zip(times, times[1:])]
        if not times or times[0] > STEP / 2 or max(gaps, default=0) > STEP + 0.005 or times[-1] < length - STEP - 0.005:
            bad.append(f"scene {no}: samples must run every {STEP} s from 0 to the end ({length:.1f} s)")
        unnamed = max((int(f.get("unnamed", 0)) for f in frames), default=0)
        if unnamed:
            bad.append(f"scene {no}: {unnamed} part(s) have no name, so they were not checked")
        worst = {}  # pair -> [depth, first time, last time]
        for f, t in zip(frames, times):
            skipped.update(f.get("skipped", []))
            props = []
            for name, parts in f["objects"].items():
                if not str(name).strip() or any(len(p) != 6 or not all(math.isfinite(v) for v in p) for p in parts):
                    raise ValueError(f"bad box for prop {name!r} at {t} s")
                if parts:
                    props.append((name, parts, around(parts)))
            for i, (a, pa, ba) in enumerate(props):
                for b, pb, bb in props[i + 1:]:
                    if depth(ba, bb) <= LIMIT:
                        continue
                    d = max(depth(x, y) for x in pa for y in pb)
                    if d > LIMIT:
                        key = tuple(sorted((a, b)))
                        old = worst.get(key, [0, t, t])
                        worst[key] = [max(old[0], d), old[1], t]
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        return [f"scene {no}: cannot read {path.name} ({type(e).__name__}: {e})"], 0, [], []
    allowed = []
    for (a, b), (d, first, last) in sorted(worst.items(), key=lambda x: -x[1][0]):
        ok = next((c for c in contacts if c.get("scene") in (no, "all") and {c.get("a"), c.get("b")} == {a, b}
                   and str(c.get("reason") or "").strip() and d <= float(c.get("max_depth", d))), None)
        if ok:
            allowed.append(f"{a} / {b} {d:.3f}: {ok['reason']}")
        else:
            bad.append(f"scene {no}: {a} and {b} overlap {d:.3f} at {first:.1f}-{last:.1f} s")
    return bad, len(times), allowed, sorted(skipped)


def check(w, scenes, dur):
    """(problems, report lines) for every 3D scene: all of them with a 3D engine, else those with a gimmick or exported boxes."""
    try:
        contacts = load(w / "06_scene/contacts.json") if (w / "06_scene/contacts.json").is_file() else []
        if not isinstance(contacts, list) or not all(isinstance(x, dict) and isinstance(x.get("max_depth", 0), (int, float)) for x in contacts):
            raise ValueError("it must be a list of entries, max_depth a number or left out")
    except (OSError, ValueError) as e:
        return [f"06_scene/contacts.json unreadable ({e})"], []
    bad, lines = [], []
    try:
        engine = load(w / "00_brief/choices.json").get("engine")
        engine = str(engine.get("value") if isinstance(engine, dict) else "").lower()
    except (OSError, ValueError, AttributeError):
        engine = ""
    all_3d = "shorts" in engine or "cpp" in engine  # these engines make every scene in 3D
    for s in scenes:
        no = s.get("no")
        if type(no) is not int or not (all_3d or s.get("gimmick") or (w / f"06_scene/boxes_{no:02d}.json").is_file()):
            continue
        secs = {int(k): float(v) for k, v in dur.items() if str(k).isdigit()}  # gate.py passes int keys, the file has "01"
        length = sum(secs.get(n, 0) for n in s.get("lines", []))
        b, n, allowed, skipped = scene_check(w, no, length, contacts)
        bad += b
        lines.append(f"scene {no}: {'FAIL' if b else 'PASS'}, {n} samples"
                     + "".join(f"\n  intended contact: {x}" for x in allowed)
                     + (f"\n  look by eye (not checked): {', '.join(skipped)}" if skipped else ""))
    return bad, lines


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    w = Path(argv[1])
    try:
        d = load(w / "02_script/storyboard.json")
        scenes = d["scenes"] if isinstance(d, dict) else d
        dur = load(w / "04_voice/durations.json")
    except (OSError, ValueError, KeyError) as e:
        print(f"FAIL collide: storyboard.json and durations.json are needed ({e})")
        return 1
    bad, lines = check(w, scenes, dur)
    if not lines:
        print("FAIL collide: no 3D scene found (no gimmick in the storyboard and no boxes_NN.json)")
        return 1
    (w / "06_scene").mkdir(exist_ok=True)
    (w / "06_scene/collision_report.md").write_text("\n".join(lines + bad) + "\n", encoding="utf-8")
    for x in bad[:20]:
        print(x)
    print(f"{'FAIL' if bad else 'PASS'} collide: {len(lines)} scenes, {len(bad)} problems (06_scene/collision_report.md)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
