"""House rule H22: bring a finished mix to -14 LUFS with one constant gain and a peak limiter.

usage: python loudness.py <mix in> <mix out .wav>

Nothing here turns the level up or down by itself during playback (no loudnorm, no dynaudnorm).
"""
import re
import subprocess
import sys
from pathlib import Path

TARGET, CEILING, MAX_PEAK = -14.0, -2.0, -1.5  # LUFS, limiter ceiling in dB, true peak (AAC adds some; the gate wants under -1)


def stop(why):
    print(f"FAIL loudness: {why}")
    sys.exit(1)


def ffmpeg(*args):
    p = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-nostats", *map(str, args)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode:
        stop((p.stderr.strip().splitlines() or ["ffmpeg failed"])[-1])
    return p.stderr


def measure(path):
    """(integrated LUFS, true peak dB)."""
    summary = ffmpeg("-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-").rsplit("Summary:", 1)[-1]
    i = re.search(r"I:\s*(-?[\d.]+) LUFS", summary)
    peak = re.search(r"Peak:\s*(-?[\d.]+|-inf) dBFS", summary)
    if not i or not peak or float(i.group(1)) <= -70:
        stop(f"{path} is silent or cannot be measured")
    return float(i.group(1)), float(peak.group(1))


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    src, dst = Path(argv[1]), Path(argv[2])
    if not src.is_file():
        stop(f"{src} not found")
    if src.resolve() == dst.resolve():
        stop("the output must be a new file")
    before, _ = measure(src)
    gain, ceiling = TARGET - before, CEILING
    for _ in range(15):
        # 4x sample rate so the limiter sees the peaks between samples; level=false stops its own make-up gain
        ffmpeg("-i", src, "-vn", "-af", f"volume={gain:.2f}dB,aresample=192000,"
               f"alimiter=limit={10 ** (ceiling / 20):.4f}:attack=5:release=50:level=false,aresample=48000",
               "-c:a", "pcm_s16le", dst)
        after, peak = measure(dst)
        if abs(after - TARGET) <= 0.5 and peak <= MAX_PEAK:
            print(f"PASS loudness: {after:.1f} LUFS, true peak {peak:.1f} dB (gain {gain:+.1f} dB, limiter {ceiling:.1f} dB)")
            return 0
        gain += TARGET - after if abs(after - TARGET) > 0.5 else 0
        ceiling -= 0.5 if peak > MAX_PEAK else 0
    stop(f"reached {after:.1f} LUFS, true peak {peak:.1f} dB: the peaks are too high for this level, lower the loudest peaks (voice or effects) and mix again")


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except OSError as e:
        stop(f"{type(e).__name__}: {e}")
