"""House rule H7 for clips up to 180 s: turn 07_sub/subs.srt into 07_sub/subs.ass.

usage: python subs_ass.py <work folder> [--font file.ttf] [--color RRGGBB]

One black, slightly transparent, rounded box per cue, as wide as the longest line plus 28 px a side.
Letters are 60 px on a 1080 px short side, shrunk to no less than 56 px when a line would not fit.
Words listed in 07_sub/keywords.txt (one per line) take the second colour.
"""
import json
import re
import shutil
import struct
import sys
from pathlib import Path

SIZE, MIN_SIZE, PAD_X, PAD_Y, RADIUS = 60, 56, 28, 14, 24
FONTS = {"zh": ("NotoSansSC-Bold.ttf", "NotoSansSC-Regular.ttf", "msyhbd.ttc"), "": ("Sarabun-Bold.ttf",)}
FOLDERS = [Path.home() / "AppData/Local/Microsoft/Windows/Fonts", Path("C:/Windows/Fonts"),
           Path.home() / "Library/Fonts", Path("/Library/Fonts"), Path.home() / ".fonts", Path("/usr/share/fonts")]


def stop(why):
    print(f"FAIL subs_ass: {why}")
    sys.exit(1)


def brief(work, key):
    text = (work / "00_brief/brief.md").read_text(encoding="utf-8-sig")
    m = re.search(rf"(?mi)^\W*{key}[^\w\n]*[:=|][^\S\n]*(\S.*)$", text)
    return m.group(1).strip().strip("*`_| ").rstrip(". ") if m else ""


def find_font(lang):
    for name in FONTS.get(lang, FONTS[""]):
        for folder in FOLDERS:
            if folder.is_dir():
                for hit in folder.rglob(name):
                    return hit
    stop(f"no {' or '.join(FONTS.get(lang, FONTS['']))} found: pass --font <file>")


def line_factor(path):
    """libass sizes text by the font's line box: ASS Fontsize = letter size x (winAscent + winDescent) / unitsPerEm."""
    data = path.read_bytes()
    start = struct.unpack(">I", data[12:16])[0] if data[:4] == b"ttcf" else 0
    tables = {}
    for i in range(struct.unpack(">H", data[start + 4:start + 6])[0]):
        rec = data[start + 12 + 16 * i:start + 28 + 16 * i]
        tables[rec[:4]] = struct.unpack(">I", rec[8:12])[0]
    units = struct.unpack(">H", data[tables[b"head"] + 18:tables[b"head"] + 20])[0]
    up, down = struct.unpack(">HH", data[tables[b"OS/2"] + 74:tables[b"OS/2"] + 78])
    return (up + down) / units


def stamp(seconds):
    cs = int(round(seconds * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def cues(path):
    out = []
    for block in re.split(r"\n\s*\n", path.read_text(encoding="utf-8-sig").replace("\r\n", "\n").strip()):
        rows = block.strip().split("\n")
        times = re.findall(r"(\d+):(\d+):(\d+)[,.](\d+)", rows[1] if len(rows) > 2 else "")
        if len(times) != 2:
            stop(f"unreadable cue: {rows[0]!r}")
        a, b = (int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000 for h, m, s, ms in times)
        out.append((rows[0].strip(), a, b, [re.sub(r"<[^>]+>|\{[^}]*\}", "", r).strip() for r in rows[2:]]))
    return out


def rounded(w, h, r):
    k = r * 0.45  # control point distance for a quarter circle
    pts = [f"m {r} 0 l {w - r} 0", f"b {w - k:.0f} 0 {w} {k:.0f} {w} {r}", f"l {w} {h - r}",
           f"b {w} {h - k:.0f} {w - k:.0f} {h} {w - r} {h}", f"l {r} {h}", f"b {k:.0f} {h} 0 {h - k:.0f} 0 {h - r}",
           f"l 0 {r}", f"b 0 {k:.0f} {k:.0f} 0 {r} 0"]
    return " ".join(pts)


def main(argv):
    args = list(argv[1:])
    opts = {}
    for name in ("--font", "--color"):
        if name in args:
            i = args.index(name)
            if i + 1 >= len(args):
                stop(f"{name} needs a value")
            opts[name] = args[i + 1]
            del args[i:i + 2]
    if len(args) != 1:
        print(__doc__)
        return 2
    work = Path(args[0])
    try:
        from PIL import ImageFont
    except ImportError:
        stop("Pillow is needed (pip install pillow)")
    runtime = re.match(r"\d+(?:\.\d+)?", brief(work, "runtime"))  # "200" and "200 s" alike
    if runtime and float(runtime.group()) > 180:
        stop("over 180 s keeps the preset in references/scene-rules.md ## Frames")
    card = work / "00_brief/style.json"
    captions = json.loads(card.read_text(encoding="utf-8-sig")).get("captions", "burn") if card.is_file() else "burn"
    if captions != "burn":
        stop(f"the style card says captions: {captions}, so nothing is burned into the picture")
    size = re.search(r"(\d+)\s*[x×]\s*(\d+)", brief(work, "format"))
    if not size:
        stop("brief.md has no format: WIDTHxHEIGHT@fps")
    width, height = int(size.group(1)), int(size.group(2))
    k = min(width, height) / 1080
    if height > width:
        left, right, bottom = (80, 80, 690) if "reel" in brief(work, "platform").lower() else (80, 140, 440)
        left, right, bottom = left * width / 1080, right * width / 1080, bottom * height / 1920
    else:
        left, right, bottom = 120 * k, 120 * k, 60 * k
    lang = brief(work, "language").lower()[:2]
    font = Path(opts["--font"]) if "--font" in opts else find_font("zh" if lang in ("zh", "ch", "中文") else "")
    if not font.is_file():
        stop(f"font {font} not found")
    color = opts.get("--color", "FFD23F").lstrip("#")
    if not re.fullmatch(r"[0-9A-Fa-f]{6}", color):
        stop("--color must be RRGGBB")
    second = f"&H{color[4:6]}{color[2:4]}{color[0:2]}&".upper()
    keyfile = work / "07_sub/keywords.txt"
    keys = [l.strip() for l in keyfile.read_text(encoding="utf-8-sig").splitlines() if l.strip()] if keyfile.is_file() else []
    mark = re.compile("|".join(re.escape(x) for x in sorted(keys, key=len, reverse=True))) if keys else None

    srt = work / "07_sub/subs.srt"
    if not srt.is_file():
        stop("07_sub/subs.srt is missing")
    probe = ImageFont.truetype(str(font), 100)
    factor, family = line_factor(font), probe.getname()[0]
    pad_x, pad_y, radius = PAD_X * k, PAD_Y * k, RADIUS * k
    room = width - left - right
    center = left + room / 2
    events, smallest = [], round(SIZE * k)
    for number, a, b, lines in cues(srt):
        if not lines or len(lines) > 2:
            stop(f"cue {number} has {len(lines)} lines: 1 or 2")
        for px in range(round(SIZE * k), round(MIN_SIZE * k) - 1, -1):
            f = ImageFont.truetype(str(font), px)
            text_w = max(f.getlength(l) for l in lines)
            if text_w + 2 * pad_x <= room:
                break
        else:
            stop(f"cue {number} is too wide even at {round(MIN_SIZE * k)} px: break the line or shorten it")
        smallest = min(smallest, px)
        line_h = px * factor
        box_w, box_h = round(text_w + 2 * pad_x), round(line_h * len(lines) + 2 * pad_y)
        x, y = round(center - box_w / 2), round(height - bottom - box_h)
        shown = [mark.sub(lambda m: f"{{\\c{second}}}{m.group(0)}{{\\c&HFFFFFF&}}", l) if mark else l for l in lines]
        when = f"{stamp(a)},{stamp(b)}"
        events.append(f"Dialogue: 0,{when},Box,,0,0,0,,{{\\an7\\pos({x},{y})\\p1}}{rounded(box_w, box_h, round(radius))}{{\\p0}}")
        events.append(f"Dialogue: 1,{when},Text,,0,0,0,,{{\\an5\\pos({round(center)},{round(y + box_h / 2)})\\fs{line_h:.1f}}}" + "\\N".join(shown))
    if not events:
        stop("subs.srt has no cues")

    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Box,{family},20,&H40000000,&H40000000,&H40000000,&H40000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Text,{family},{round(SIZE * k * factor)},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,{-1 if re.search("bold|bd", font.stem, re.I) else 0},0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    (work / "07_sub/subs.ass").write_text(head + "\n".join(events) + "\n", encoding="utf-8")
    fonts = work / "07_sub/fonts"
    fonts.mkdir(exist_ok=True)
    shutil.copy(font, fonts / font.name)
    print(f"PASS subs_ass: {len(events) // 2} cues, {smallest} px or more, 07_sub/subs.ass")
    print('burn from the work folder with: -vf "ass=07_sub/subs.ass:fontsdir=07_sub/fonts"')
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except (OSError, ValueError, KeyError, struct.error) as e:
        stop(f"{type(e).__name__}: {e}")
