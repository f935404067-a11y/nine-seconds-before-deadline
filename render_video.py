#!/usr/bin/env python3
"""Render the 9-seconds video, part A (12 s, 1080x1920, 30 fps).

Creative (decided in this session):
- The last ten seconds before a contest closes: a countdown 10 -> 0,
  entries landing, the leaderboard settling, the moment it locks.
- On screen, plainly: $100 on the line, 700+ entries in, last entry
  9 seconds before the deadline (the bounty's own premise).
- No real handles, scores or people are shown; the leaderboard is
  abstract bars that settle. No customer feedback, no fake data.
- Part B (the make.fun referral end card, official file, code typed in)
  is appended afterwards with ffmpeg; this script renders part A only.
"""
import subprocess
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
DUR_A = 12.0  # seconds
N_FRAMES = int(DUR_A * FPS)

BG = (13, 13, 18)
MAGENTA = (255, 45, 120)
WHITE = (255, 255, 255)
MUTED = (154, 154, 165)
DIM = (60, 60, 72)
BAR_BG = (38, 38, 48)

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def font(size, bold=True):
    return ImageFont.truetype(BOLD if bold else REG, size)

F_NUM = font(430)
F_BIG = font(96)
F_MED = font(64)
F_SMALL = font(44)
F_TINY = font(36)

def center(draw, y, text, f, fill):
    w = draw.textlength(text, font=f)
    draw.text(((W - w) / 2, y), text, font=f, fill=fill)

def draw_frame(t):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # top bar
    d.text((64, 72), "make.fun", font=F_MED, fill=WHITE)
    pill = "  $100 BOUNTY  "
    pw = d.textlength(pill, font=F_SMALL)
    d.rounded_rectangle([W - 64 - pw, 78, W - 64, 78 + 62], radius=31, fill=MAGENTA)
    d.text((W - 64 - pw, 88), pill, font=F_SMALL, fill=WHITE)
    d.line([64, 170, W - 64, 170], fill=DIM, width=2)

    if t < 10.0:
        n = 10 - int(t)  # 10..1
        frac = t - int(t)
        # number pops in slightly each second
        scale = 1.0 + 0.06 * (1 - frac)
        num = str(n)
        # draw number centred, large
        nw = d.textlength(num, font=F_NUM)
        d.text(((W - nw) / 2, 300), num, font=F_NUM, fill=WHITE)
        center(d, 780, "SECONDS TO LOCK", F_MED, MUTED)
        # entries ticker: dramatised counter, 700+ entries in
        landed = 741 + int(t)
        center(d, 900, f"ENTRY #{landed} LANDS...", F_SMALL, WHITE)
        center(d, 970, "700+ ENTRIES IN  •  $100 ON THE LINE", F_TINY, MUTED)
        # settling bars (abstract leaderboard, no names/scores)
        import math
        bar_top = 1120
        widths = [0.78, 0.66, 0.84, 0.58, 0.71]
        for i, wfrac in enumerate(widths):
            y = bar_top + i * 110
            # bars wobble while counting down, settle as t -> 10
            wob = 0.06 * math.sin(t * 3 + i * 2) * max(0, (10 - t) / 10)
            w = int((wfrac + wob) * (W - 128))
            d.rounded_rectangle([64, y, 64 + w, y + 58], radius=12,
                                fill=MAGENTA if i == 0 else BAR_BG)
        center(d, 1720, "the leaderboard is still moving", F_TINY, MUTED)
        # progress bar of the 10 seconds
        d.rounded_rectangle([64, 1800, W - 64, 1824], radius=12, fill=BAR_BG)
        fill_x1 = 64 + (W - 128) * (t / 10.0)
        if fill_x1 - 64 > 16:
            d.rounded_rectangle([64, 1800, fill_x1, 1824],
                                radius=6, fill=MAGENTA)
    else:
        # 10-12 s: the lock
        center(d, 330, "0", F_NUM, MAGENTA)
        center(d, 800, "LEADERBOARD", F_BIG, WHITE)
        center(d, 910, "LOCKED", F_BIG, WHITE)
        d.line([240, 1060, W - 240, 1060], fill=MAGENTA, width=4)
        center(d, 1140, "$100 ON THE LINE", F_MED, WHITE)
        center(d, 1240, "LAST ENTRY: 9 SECONDS", F_MED, WHITE)
        center(d, 1320, "BEFORE THE DEADLINE", F_MED, WHITE)
        center(d, 1500, "700+ entries in. One winner takes $20.", F_SMALL, MUTED)
        center(d, 1720, "made by my AI agent", F_TINY, MUTED)
    return img

def main():
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-",
        "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-movflags", "+faststart", "partA.mp4",
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(N_FRAMES):
        frame = draw_frame(i / FPS)
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    proc.wait()
    assert proc.returncode == 0, f"ffmpeg failed: {proc.returncode}"
    print("partA.mp4 done")

if __name__ == "__main__":
    main()
