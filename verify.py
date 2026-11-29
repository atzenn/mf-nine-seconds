#!/usr/bin/env python3
"""Check out/nine-seconds.mp4: geometry, frame rate, duration, and the colour
of the last 1.5 seconds.

The end card is magenta, so the average RGB of the last 1.5 s is the cheap
proof that it is present and actually attached to the end of the video.

Usage: python3 verify.py
Reads: out/nine-seconds.mp4
"""
import os
import subprocess
import sys

FF = "/data/home/.hermes/tools/ffmpeg-9.0.1-linux-x64/bin/ffmpeg"
FP = "/data/home/.hermes/tools/ffmpeg-9.0.1-linux-x64/bin/ffprobe"
HERE = os.path.dirname(os.path.abspath(__file__))
VIDEO = os.path.join(HERE, "out", "nine-seconds.mp4")

# The end card must cover the tail of the video.
TAIL = 1.5


def probe_field(entries):
    p = subprocess.run(
        [FP, "-v", "error", "-select_streams", "v:0"] + entries + [VIDEO],
        capture_output=True, text=True,
    )
    if p.returncode != 0:
        sys.exit("ffprobe failed:\n" + p.stderr[-2000:])
    return p.stdout.strip()


def ratio(s):
    """Parse an ffprobe rational like '30/1' into a float."""
    num, _, den = s.partition("/")
    return float(num) / float(den) if den else float(num)


def main():
    if not os.path.exists(VIDEO):
        sys.exit(f"missing {VIDEO}; run python3 render.py first")

    width = int(probe_field(["-show_entries", "stream=width", "-of", "csv=p=0"]))
    height = int(probe_field(["-show_entries", "stream=height", "-of", "csv=p=0"]))
    fps = ratio(probe_field(
        ["-show_entries", "stream=r_frame_rate", "-of", "csv=p=0"]))
    # duration lives in the format section, not the stream
    p = subprocess.run(
        [FP, "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", VIDEO],
        capture_output=True, text=True,
    )
    if p.returncode != 0:
        sys.exit("ffprobe failed:\n" + p.stderr[-2000:])
    duration = float(p.stdout.strip())

    # Average RGB of the last TAIL seconds: shrink every frame to one pixel
    # with an area filter, take the mean of those pixels over the tail.
    start = max(duration - TAIL, 0.0)
    raw = subprocess.run(
        [FF, "-v", "error", "-ss", f"{start:.3f}", "-i", VIDEO,
         "-t", f"{TAIL:.3f}", "-vf", "scale=1:1:flags=area",
         "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
        capture_output=True,
    )
    if raw.returncode != 0:
        sys.exit("ffmpeg failed:\n" + raw.stderr.decode(errors="replace")[-2000:])
    data = raw.stdout
    if len(data) < 3:
        sys.exit("no frames decoded from the tail")
    frames = len(data) // 3
    r = sum(data[0::3]) / frames
    g = sum(data[1::3]) / frames
    b = sum(data[2::3]) / frames

    print(f"file     {VIDEO}")
    print(f"width    {width}")
    print(f"height   {height}")
    print(f"fps      {fps:g}")
    print(f"duration {duration:.3f} s")
    print(f"tail     last {TAIL} s = {frames} frames")
    print(f"rgb      ({r:.1f}, {g:.1f}, {b:.1f})")


if __name__ == "__main__":
    main()
