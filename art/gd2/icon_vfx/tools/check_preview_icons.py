"""art/gd2/icon_vfx/tools/check_preview_icons.py — kiểm tra §10 icon GĐ2 (cỡ, màu §6, magenta, đốm rời, chạm mép)
+ ảnh duyệt trên ô túi đồ giả lập item_slot.gd (nền gỗ, viền độ hiếm, icon thụt 6 px) ở 100% / 200% / 50%."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
from make_icons_gd2 import ICONS, OUT, NV  # noqa: E402
import make_icons as MI  # noqa: E402

pal = {tuple(int(x) for x in c) for c in MI.PAL}
res = {}
for i in ICONS:
    a = np.asarray(Image.open(OUT / f"icon_{i}.png").convert("RGBA")).astype(int)
    m = a[..., 3] > 0
    off = sum(1 for p in map(tuple, a[m][:, :3]) if p not in pal)
    mg = int(((a[..., 0] > 200) & (a[..., 2] > 200) & (a[..., 1] < 90) & m).sum())
    lab, n = ndimage.label(a[..., 3] > 40)
    sizes = sorted(ndimage.sum(np.ones_like(lab), lab, range(1, n + 1)), reverse=True)
    edge = int(max(a[0, :, 3].max(), a[-1, :, 3].max(), a[:, 0, 3].max(), a[:, -1, 3].max()))
    ys, xs = np.nonzero(m)
    res[i] = dict(size=list(a.shape[:2]), off_palette=off, magenta=mg, pieces=n,
                  specks_lt12=[int(s) for s in sizes[1:] if s < 12], edge_alpha=edge,
                  bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())])
    print(i, res[i])
(NV / "preview").mkdir(exist_ok=True)
(NV / "preview" / "icons_checks.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))

BG, WOOD, OL = (0x1E, 0x16, 0x12), (0x5A, 0x3A, 0x22), (0x2A, 0x1A, 0x12)


def sheet(scale, name, cols=6):
    s = round(64 * scale)
    pad = round(6 * scale)
    box = s + 2 * pad
    cell = box + 16
    rows = (len(ICONS) + cols - 1) // cols
    im = Image.new("RGB", (cols * cell + 8, rows * (cell + 14) + 8), BG)
    d = ImageDraw.Draw(im)
    for k, (i, (_, _, rar)) in enumerate(ICONS.items()):
        x, y = 8 + (k % cols) * cell, 8 + (k // cols) * (cell + 14)
        d.rectangle((x, y, x + box - 1, y + box - 1), fill=OL)
        d.rectangle((x + 2, y + 2, x + box - 3, y + box - 3), fill=WOOD)
        d.rectangle((x + 3, y + 3, x + box - 4, y + box - 4), outline=MI.hexrgb(MI.RARITY[rar]), width=2)
        ic = Image.open(OUT / f"icon_{i}.png").convert("RGBA")
        if scale != 1:
            ic = ic.resize((s, s), Image.NEAREST if scale > 1 else Image.LANCZOS)
        im.paste(ic, (x + pad, y + pad), ic)
        d.text((x, y + box + 2), i[:16], fill=(0xE8, 0xE4, 0xD8))
    im.save(NV / "preview" / name)


sheet(1, "icons_100.png")
sheet(2, "icons_200.png")
sheet(0.5, "icons_50.png")

# mảnh thần binh đổi màu (modulate) theo 5 độ hiếm — kiểm tra màu trung tính đổi được
ic = Image.open(OUT / "icon_manh_than_binh.png").convert("RGBA")
a = np.asarray(ic).astype(float)
im = Image.new("RGB", (6 * 140 + 8, 150), BG)
for k, c in enumerate(["#FFFFFF"] + list(MI.RARITY.values())):
    t = a.copy()
    t[..., :3] *= np.array(MI.hexrgb(c)) / 255
    t = Image.fromarray(t.astype(np.uint8), "RGBA").resize((128, 128), Image.NEAREST)
    im.paste(t, (8 + k * 140, 8), t)
im.save(NV / "preview" / "manh_than_binh_modulate.png")
