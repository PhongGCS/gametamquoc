"""Ghép thử người cưỡi lên ngựa: hông hero (64,106) trong ô 128 đặt đúng điểm yên SADDLE của ngựa (ô 160×128).
Thứ tự vẽ: ngựa -> người (hàng ride_idle / ride_walk) -> lớp phủ _fg (down: đầu ngựa, up: mông + đuôi).
  python art/mount/tools/ride_preview.py <code> <sheet_dir> <hero_code> <out.png> [--nofg]
Ghi thêm <out>_<dir>.gif (ride_walk, 3x)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

SADDLE = (80, 58)
HIP = (64, 106)
code, A, hero, out = sys.argv[1], Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4])
nofg = "--nofg" in sys.argv
HS = Path(__file__).resolve().parents[2] / "buoc2/sprites"
TOP = 56                       # chừa chỗ phía trên ô ngựa cho người
W, H = 160, 128 + TOP
rows = []
for d in ("down", "up", "side"):
    horse = Image.open(A / f"{code}_{d}.png").convert("RGBA")
    fgp = A / f"{code}_{d}_fg.png"
    fg = Image.open(fgp).convert("RGBA") if fgp.exists() and not nofg else None
    hs = Image.open(HS / f"{hero}_{d}.png").convert("RGBA")
    frames = []
    for ri, (anim, n, hrow) in enumerate((("idle", 4, 7), ("walk", 6, 8))):
        for f in range(n):
            c = Image.new("RGBA", (W, H), (125, 179, 90, 255))
            c.alpha_composite(horse.crop((f * 160, ri * 128, (f + 1) * 160, (ri + 1) * 128)), (0, TOP))
            c.alpha_composite(hs.crop((f * 128, hrow * 128, (f + 1) * 128, (hrow + 1) * 128)),
                              (SADDLE[0] - HIP[0], TOP + SADDLE[1] - HIP[1]))
            if fg is not None:
                c.alpha_composite(fg.crop((f * 160, ri * 128, (f + 1) * 160, (ri + 1) * 128)), (0, TOP))
            frames.append((anim, c))
    rows.append((d, frames))
    gif = [c.resize((W * 3, H * 3), Image.NEAREST).convert("RGB") for a, c in frames if a == "walk"]
    gif[0].save(out.with_name(out.stem + f"_{d}.gif"), save_all=True, append_images=gif[1:], duration=100, loop=0)
sheet = Image.new("RGBA", (10 * W, 3 * H), (125, 179, 90, 255))
for r, (d, frames) in enumerate(rows):
    for i, (a, c) in enumerate(frames):
        sheet.paste(c, (i * W, r * H))
sheet = sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST)
dr = ImageDraw.Draw(sheet)
for r, (d, _) in enumerate(rows):
    dr.text((6, r * H * 2 + 4), f"{d}  idle x4 | walk x6", fill=(255, 255, 255, 255))
sheet.save(out)
