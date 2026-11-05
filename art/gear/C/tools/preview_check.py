"""
gear/C/tools/preview_check.py — ảnh duyệt + kiểm tra §10 cho icon trang bị.

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/C/tools/preview_check.py
Ra gear/C/preview_icons.png: hàng = món/hệ, cột = P1..P4, nền gỗ tối như ô túi đồ, ×2.
Kiểm: 0 màu ngoài §6, không chạm mép, không sót magenta, không đốm rời, cỡ món (cạnh dài) đồng đều.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
ART = HERE.parents[2]
sys.path.insert(0, str(ART / "tools"))
from process_sprite import palette_from_style_guide  # noqa: E402

PAL = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
OUT = HERE.parent / "out"
ROWS = [(f"{s}_{k}", f"icon_{s}_{k}_p{{}}") for s in ("boots", "ring", "glove", "belt") for k in ("chien", "muu", "cung")]
ROWS += [("neck", "icon_neck_p{}"), ("jade", "icon_jade_p{}")]
Z, CW, LW = 2, 64 * 2 + 12, 120


def main():
    W, H = LW + 4 * CW, 24 + len(ROWS) * CW
    sheet = Image.new("RGB", (W, H), (40, 28, 20))
    d = ImageDraw.Draw(sheet)
    for t in range(4):
        d.text((LW + t * CW + 50, 6), f"P{t + 1}", fill=(240, 220, 180))
    bad = []
    sizes = []
    for r, (label, pat) in enumerate(ROWS):
        y = 24 + r * CW
        d.text((6, y + 60), label, fill=(240, 220, 180))
        for t in range(4):
            name = pat.format(t + 1)
            for suf in ("", "@2x"):
                im = np.asarray(Image.open(OUT / f"{name}{suf}.png").convert("RGBA"))
                op = im[..., 3] > 0
                off = sum(1 for c in map(tuple, im[op][:, :3]) if c not in PAL)
                mag = ((im[..., 0] > 200) & (im[..., 2] > 200) & (im[..., 1] < 90) & op).sum()
                if off or mag:
                    bad.append(f"{name}{suf}: ngoài §6 {off}, magenta {mag}")
            im = np.asarray(Image.open(OUT / f"{name}.png").convert("RGBA"))
            a = im[..., 3] > 0
            if a[0].any() or a[-1].any() or a[:, 0].any() or a[:, -1].any():
                bad.append(f"{name}: chạm mép")
            lab, n = ndimage.label(a)
            if n > 1:
                sz = ndimage.sum(a, lab, range(1, n + 1))
                if (sz < 12).any():
                    bad.append(f"{name}: đốm rời {int((sz < 12).sum())}")
            ys, xs = np.nonzero(a)
            sizes.append((max(np.ptp(ys), np.ptp(xs)) + 1, name))
            x = LW + t * CW + 6
            d.rectangle([x - 2, y + 2, x + 64 * Z + 2, y + 64 * Z + 6], fill=(92, 62, 40), outline=(20, 12, 8))
            sheet.paste(Image.open(OUT / f"{name}.png").resize((64 * Z, 64 * Z), Image.NEAREST), (x, y + 4),
                        Image.open(OUT / f"{name}.png").resize((64 * Z, 64 * Z), Image.NEAREST))
    sheet.save(HERE.parent / "preview_icons.png")
    s = [v for v, _ in sizes]
    print(f"{len(sizes)} icon; cạnh dài món {min(s)}–{max(s)} px (TB {np.mean(s):.1f}); nhỏ nhất {min(sizes)}, "
          f"lớn nhất {max(sizes)}")
    print("LỖI:" if bad else "§10 OK: 0 màu ngoài bảng, 0 magenta, không chạm mép, không đốm rời", *bad, sep="\n  ")


if __name__ == "__main__":
    main()
