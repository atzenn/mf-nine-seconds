#!/usr/bin/env python3
"""Render "Nine seconds before the deadline" for the make.fun bounty.

Story: a contest board counts down its last seconds. Entries keep arriving as
tiny ticks on the right edge. The clock locks. The scoreboard settles. The last
entry lands with 9 seconds left and takes the last paid place.

Everything is drawn with ffmpeg filters from generated text, plus the two brand
files from the press pack. No stock footage, no downloads.

Usage: python3 render.py
Writes: out/nine-seconds.mp4
"""
import os
import subprocess
import sys

FF = "/data/home/.hermes/tools/ffmpeg-9.0.1-linux-x64/bin/ffmpeg"
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
OUT = os.path.join(HERE, "out")
CARD = os.path.join(ASSETS, "makefun-card-9x16.mp4")
BADGE = os.path.join(ASSETS, "makefun-badge-9x16.png")

# The card leaves its code field empty; the bounty rules require the entrant's
# own referral code in that field. Measured on a rendered frame: the white
# rounded box sits at x 160..917, y 1182..1360 of a 1080x1920 frame.
REFERRAL = "nfz8h4zy"
FIELD_X = 190        # a little inside the box, clear of the blinking caret
# drawtext's y is the top of the em box, and the glyph ink sits below that, so the
# text reads high if y is the box top. Measured on the rendered card: at y=1228 the
# ink landed at 1228..1301, centre 1264, while the box centre is 1270. +6 puts the
# ink centre on the box centre.
FIELD_Y = 1234
FIELD_SIZE = 76

W, H = 1080, 1920
FPS = 30
PARK = 12.0          # seconds of animation before the end card
CARD_LEN = 3.0       # the card is 3.0 s
FREEZE = 0.4         # hold the final animation frame before the end card

# Nine seconds of a clock, then one second of the lock.
CLOCK_START = 12     # counts 12 .. 0
CLOCK_SECS = 2.0     # each digit holds this long

# Fonts available in the image; fall back to the first that exists.
FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
]


def font():
    for f in FONT_CANDIDATES:
        if os.path.exists(f):
            return f
    sys.exit("no DejaVu font found; install fonts-dejavu")


def run(args):
    p = subprocess.run(args, capture_output=True, text=True)
    if p.returncode != 0:
        print("COMMAND FAILED:")
        print(" ".join(args)[:400])
        print(p.stderr[-2500:])
        sys.exit(1)
    return p


def esc(t):
    """Escape text for drawtext."""
    return (t.replace("\\", "\\\\").replace(":", "\\:")
             .replace("'", "\u2019").replace("%", "\\%"))


def build():
    os.makedirs(OUT, exist_ok=True)
    f = font()

    # --- layered filter graph ---
    # background: near-black with a slow magenta glow that grows as the clock runs out
    bg = (
        f"color=c=0x0B0410:s={W}x{H}:r={FPS}:d={PARK}"
    )

    # the countdown digits, one drawtext per second, each shown for CLOCK_SECS
    digits = []
    for k, n in enumerate(range(CLOCK_START, 0, -1)):
        t0 = k * CLOCK_SECS
        t1 = t0 + CLOCK_SECS
        # the last three seconds pulse: bigger size, brighter
        hot = n <= 3
        size = 620 if not hot else 720
        col = "white" if not hot else "0xFF3BD1"
        digits.append(
            f"drawtext=fontfile={f}:text='{n}':fontcolor={col}:fontsize={size}"
            f":x=(w-text_w)/2:y=(h-text_h)/2-120"
            f":enable='between(t,{t0:.2f},{t1:.2f})'"
            f":alpha='if(lt(t-{t0:.2f},0.18),(t-{t0:.2f})/0.18,1)'"
        )

    lock_t = CLOCK_START * CLOCK_SECS     # 24.0 s: the clock hits zero

    # headline above the clock, from the first frame
    head = (
        f"drawtext=fontfile={f}:text='{esc(chr(0x24) + '100 BOUNTY')}':fontcolor=0xFF3BD1"
        f":fontsize=68:x=(w-text_w)/2:y=250"
    )
    sub = (
        f"drawtext=fontfile={f}:text='{esc('nine seconds before the deadline')}'"
        f":fontcolor=0xE8DDEA:fontsize=52:x=(w-text_w)/2:y=350"
    )

    # live status line under the clock
    status_a = (
        f"drawtext=fontfile={f}:text='{esc('entries landing')}':fontcolor=0xB9A8C4"
        f":fontsize=54:x=(w-text_w)/2:y=h*0.72"
        f":enable='between(t,0,{lock_t - 1:.2f})'"
    )
    status_b = (
        f"drawtext=fontfile={f}:text='{esc('LEADERBOARD LOCKED')}':fontcolor=0xFF3BD1"
        f":fontsize=58:x=(w-text_w)/2:y=h*0.72"
        f":enable='gte(t,{lock_t:.2f})'"
        f":alpha='min((t-{lock_t:.2f})/0.3,1)'"
    )
    # the final line: what the last entry was
    last1 = (
        f"drawtext=fontfile={f}:text='{esc('last entry: the one that landed')}'"
        f":fontcolor=white:fontsize=48:x=(w-text_w)/2:y=h*0.80"
        f":enable='gte(t,{lock_t + 1.2:.2f})'"
    )
    last2 = (
        f"drawtext=fontfile={f}:text='{esc('with nine seconds left')}'"
        f":fontcolor=0xFF3BD1:fontsize=52:x=(w-text_w)/2:y=h*0.845"
        f":enable='gte(t,{lock_t + 1.2:.2f})'"
    )
    stake = (
        f"drawtext=fontfile={f}:text='{esc('50 paid places, $100')}'"
        f":fontcolor=0xB9A8C4:fontsize=46:x=(w-text_w)/2:y=h*0.895"
        f":enable='gte(t,{lock_t + 2.0:.2f})'"
    )

    chain = ",".join(
        [head, sub] + digits + [status_a, status_b, last1, last2, stake]
    )
    # a magenta wash that deepens as zero approaches
    wash = (
        f"color=c=0xFF3BD1:s={W}x{H}:r={FPS}:d={PARK}"
        f",format=rgba,colorchannelmixer=aa=0.10"
    )

    park = os.path.join(OUT, "park.mp4")
    run([FF, "-y", "-v", "error",
         "-f", "lavfi", "-i", bg,
         "-f", "lavfi", "-i", wash,
         "-filter_complex",
         f"[0:v]{chain}[bg];[bg][1:v]overlay=shortest=1:format=auto,"
         f"format=yuv420p[v]",
         "-map", "[v]", "-t", str(PARK), "-r", str(FPS),
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", park])

    # badge over the animation only, gone when the card arrives
    # The last animation frame is held for FREEZE seconds with tpad so the cut
    # into the end card is less abrupt; the freeze is part of the animation, so
    # it still carries the badge and ends before the card is appended.
    park_b = os.path.join(OUT, "park_badge.mp4")
    run([FF, "-y", "-v", "error", "-i", park, "-loop", "1", "-i", BADGE,
         "-filter_complex",
         f"[1:v]scale={int(W*0.18)}:-1[bd];"
         f"[0:v][bd]overlay=W-w-40:60:enable='lt(t,{PARK})',"
         f"tpad=stop_mode=clone:stop_duration={FREEZE},format=yuv420p[v]",
         "-map", "[v]", "-t", str(PARK + FREEZE), "-r", str(FPS),
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", park_b])

    # The card leaves its code field empty; the bounty rules require the entrant's
    # own referral code in that field. Burn the code into the card on its own,
    # then concat: applying drawtext to the joined file would print the code over
    # the animation as well.
    card_code = os.path.join(OUT, "card_code.mp4")
    code = (
        f"drawtext=fontfile={f}:text='{esc(REFERRAL)}':fontcolor=0x111111"
        f":fontsize={FIELD_SIZE}:x={FIELD_X}:y={FIELD_Y}"
    )
    run([FF, "-y", "-v", "error", "-i", CARD,
         "-vf", f"{code},format=yuv420p",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20",
         "-pix_fmt", "yuv420p", "-r", str(FPS), card_code])

    # concat the animation with the card that now carries the code
    final = os.path.join(OUT, "nine-seconds.mp4")
    txt = os.path.join(OUT, "concat.txt")
    with open(txt, "w") as fh:
        fh.write(f"file '{park_b}'\n")
        fh.write(f"file '{card_code}'\n")
    run([FF, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", txt,
         "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-pix_fmt", "yuv420p", "-r", str(FPS),
         "-movflags", "+faststart", final])
    return final


if __name__ == "__main__":
    p = build()
    print(p, os.path.getsize(p), "bytes")
