"""Cut the moments where nothing moves (no pointer, no page change) out of a GIF/video.

Static stretches longer than --min-freeze are shortened to --hold seconds (the first and last
stretch use --start-hold / --end-hold so the clip still opens and closes readably).

    python -m tools.recording.trim_static docs/img/predict/*.gif            # in place
    python -m tools.recording.trim_static a.gif --dry-run                  # only report
    python -m tools.recording.trim_static a.gif -o trimmed.gif --hold 0.4

The recorder applies the same step automatically (config.yaml: gif.trim_static).
Detection uses ffmpeg (max per-pixel change between frames); no Python dependencies.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULTS = {"threshold": 30.0, "min_freeze": 0.7, "hold": 0.5, "start_hold": 0.3, "end_hold": 1.0}


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True).stdout.strip()
    return float(out)


def detect_freezes(path, threshold, min_freeze, fps=12):
    """Return ([(start, end)] of static stretches, total duration).

    A frame is "static" when no pixel changed by more than `threshold` (0-255) since the previous
    frame. The maximum (not the mean) is used so a moving pointer or one typed character counts as
    movement even though it touches a tiny part of the screen.
    """
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-map", "0:v:0", "-vf",
         f"fps={fps},tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YMAX:file=-",
         "-f", "null", "-"], capture_output=True, text=True)
    frames = re.findall(r"pts_time:([\d.]+)\s*\n?\s*lavfi.signalstats.YMAX=([\d.]+)", r.stdout)
    dt, total = 1.0 / fps, duration(path)
    runs, start, last = [], None, None
    for t, ymax in ((float(t), float(y)) for t, y in frames):
        if t == 0:      # first frame has nothing to compare with
            continue
        if ymax <= threshold:
            start = t - dt if start is None else start
            last = t
        elif start is not None:
            runs.append((start, last))
            start = None
    if start is not None:
        runs.append((start, last))
    return [(s, e) for s, e in runs if e - s >= min_freeze], total


def cuts(path, **opt):
    """Time ranges to remove, computed from the freezes."""
    o = {**DEFAULTS, **opt}
    freezes, total = detect_freezes(path, o["threshold"], o["min_freeze"])
    out = []
    for s, e in freezes:
        hold = o["start_hold"] if s < 0.05 else o["end_hold"] if e > total - 0.15 else o["hold"]
        if e - s > hold + 0.1:
            out.append((round(s + hold, 3), round(e, 3)))
    return out, total


def select_filter(ranges, fps):
    """ffmpeg filter chain that drops the ranges and closes the gaps (constant frame rate)."""
    if not ranges:
        return f"fps={fps}"
    drop = "+".join(f"between(t,{a},{b})" for a, b in ranges)
    return f"fps={fps},select='not({drop})',setpts=N/({fps}*TB)"


def trim_to_gif(src, dst, fps=12, width=None, **opt):
    ranges, total = cuts(src, **opt)
    flt = select_filter(ranges, fps) + (f",scale={width}:-1:flags=lanczos" if width else "")
    pal = tempfile.mktemp(suffix=".png")
    run = lambda *a: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)
    run("-i", str(src), "-vf", f"{flt},palettegen=stats_mode=diff:max_colors=96", pal)
    run("-i", str(src), "-i", pal, "-lavfi",
        f"{flt}[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle", str(dst))
    os.unlink(pal)
    return ranges, total


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("-o", "--output", help="output file (single input only); default: in place")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--fps", type=int, default=12)
    for k, v in DEFAULTS.items():
        ap.add_argument(f"--{k.replace('_', '-')}", type=float, default=v)
    a = ap.parse_args()
    opt = {k: getattr(a, k) for k in DEFAULTS}
    if a.output and len(a.files) > 1:
        sys.exit("-o needs a single input")
    for f in a.files:
        ranges, total = cuts(f, **opt)
        saved = sum(e - s for s, e in ranges)
        print(f"{f}: {total:.1f}s -> {total - saved:.1f}s (cut {saved:.1f}s in {len(ranges)} stretch(es))")
        if a.dry_run or not ranges:
            continue
        dst = Path(a.output or f)
        tmp = dst.with_suffix(".trim.gif")
        trim_to_gif(f, tmp, fps=a.fps, **opt)
        os.replace(tmp, dst)


if __name__ == "__main__":
    main()
