"""
gear/P56/icon/tools/preview_p56.py — ảnh duyệt preview_icons_p56.png (hàng = món/hệ, cột P4 | P5 | P6, nền ô túi đồ, ×2)
+ kiểm §10 cho icon P5/P6 trong out/: 0 màu ngoài §6 (1x, @2x), 0 magenta, không chạm mép, không đốm rời, cỡ món.
P4 lấy từ client/assets/sprites (nếu chưa có — giáp/mũ P4 — để ô trống).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
ART = HERE.parents[3]
sys.path.insert(0, str(ART / "tools"))
from process_sprite import palette_from_style_guide  # noqa: E402

PAL = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
OUT = HERE.parent / "out"
SP = ART.parent / "client/assets/sprites"
K = ("chien", "muu", "cung")
ROWS = [(f"{s}_{k}", f"icon_{s}_{k}_p{{}}") for s in ("boots", "ring", "glove", "belt") for k in K]
ROWS += [("neck", "icon_neck_p{}"), ("jade", "icon_jade_p{}")]
ROWS += [(f"{s}_{k}", f"icon_{s}_{k}_p{{}}") for s in ("armor", "helmet") for k in K]
Z, CW, LW = 2, 64 * 2 + 12, 110


def check(name, bad, sizes):
    for suf in ("", "@2x"):
        im = np.asarray(Image.open(OUT / f"{name}{suf}.png").convert("RGBA"))
        op = im[..., 3] > 0
        off = sum(1 for c in map(tuple, im[op][:, :3]) if c not in PAL)
        mag = ((im[..., 0] > 200) & (im[..., 2] > 200) & (im[..., 1] < 90) & op).sum()
        if off or mag:
            bad.append(f"{name}{suf}: ngoài §6 {off}, magenta {mag}")
    im = np.asarray(Image.open(OUT / f"{name}.png").convert("RGBA"))
    a = im[..., 3] > 0
    if im.shape[:2] != (64, 64):
        bad.append(f"{name}: cỡ {im.shape[:2]}")
    if a[0].any() or a[-1].any() or a[:, 0].any() or a[:, -1].any():
        bad.append(f"{name}: chạm mép")
    lab, n = ndimage.label(a)
    if n > 1:
        sz = ndimage.sum(a, lab, range(1, n + 1))
        if (sz < 12).any():
            bad.append(f"{name}: đốm rời {int((sz < 12).sum())}")
    ys, xs = np.nonzero(a)
    sizes.append((max(np.ptp(ys), np.ptp(xs)) + 1, name))


def main():
    rows = [r for r in ROWS if (OUT / (r[1].format(5) + ".png")).exists()]
    W, H = LW + 3 * CW, 24 + len(rows) * CW
    sheet = Image.new("RGB", (W, H), (40, 28, 20))
    d = ImageDraw.Draw(sheet)
    for t, lab in enumerate(("P4", "P5 Long Van", "P6 Thien Tuong")):
        d.text((LW + t * CW + 20, 6), lab, fill=(240, 220, 180))
    bad, sizes = [], []
    for r, (label, pat) in enumerate(rows):
        y = 24 + r * CW
        d.text((6, y + 60), label, fill=(240, 220, 180))
        for t, p in enumerate((4, 5, 6)):
            name = pat.format(p)
            src = SP / f"{name}.png" if p == 4 else OUT / f"{name}.png"
            if p == 4 and not src.exists():      # giáp/mũ P4 chưa có icon riêng -> icon dự phòng server dùng (gear.rs)
                src = SP / ("icon_giap_sat.png" if "armor" in name else "icon_mu_sat.png")
            x = LW + t * CW + 6
            d.rectangle([x - 2, y + 2, x + 64 * Z + 2, y + 64 * Z + 6], fill=(92, 62, 40), outline=(20, 12, 8))
            if not src.exists():
                d.text((x + 40, y + 60), "(chua co)", fill=(160, 140, 120))
                continue
            if p > 4:
                check(name, bad, sizes)
            ic = Image.open(src).convert("RGBA").resize((64 * Z, 64 * Z), Image.NEAREST)
            sheet.paste(ic, (x, y + 4), ic)
    sheet.save(HERE.parent / "preview_icons_p56.png")
    s = [v for v, _ in sizes]
    print(f"{len(sizes)} icon P5/P6; cạnh dài món {min(s)}–{max(s)} px (TB {np.mean(s):.1f}); nhỏ nhất {min(sizes)}, "
          f"lớn nhất {max(sizes)}")
    print("LỖI:" if bad else "§10 OK: 0 màu ngoài bảng, 0 magenta, không chạm mép, không đốm rời", *bad, sep="\n  ")


if __name__ == "__main__":
    main()
