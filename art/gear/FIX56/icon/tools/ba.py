"""FIX56/icon/tools/ba.py <nhóm> — ảnh trước|sau (1x thật + phóng 3x, nền cỏ) + kiểm §10 cho icon trong out/.
nhóm: belt | glove | armor  -> before_after_belt.png / before_after_glove_p56.png / before_after_armor_helmet_p56.png"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

H = Path(__file__).resolve().parents[1]
ART = H.parents[2]
sys.path.insert(0, str(ART / "tools"))
from process_sprite import palette_from_style_guide  # noqa: E402
PAL = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
K = ("chien", "muu", "cung")
G = {"belt": ("before_after_belt.png", [f"icon_belt_{k}_p{p}" for k in K for p in range(1, 7)]),
     "glove": ("before_after_glove_p56.png", [f"icon_glove_{k}_p{p}" for k in K for p in (5, 6)]),
     "armor": ("before_after_armor_helmet_p56.png", [f"icon_{s}_{k}_p{p}" for s in ("armor", "helmet") for k in K for p in (5, 6)])}


def check(path):
    im = np.asarray(Image.open(path).convert("RGBA"))
    op = im[..., 3] > 0
    bad = []
    off = sum(1 for c in map(tuple, im[op][:, :3]) if c not in PAL)
    if off:
        bad.append(f"ngoài §6 {off}")
    if im.shape[:2] != (64, 64):
        bad.append(f"cỡ {im.shape[:2]}")
    if op[0].any() or op[-1].any() or op[:, 0].any() or op[:, -1].any():
        bad.append("chạm mép")
    lab, n = ndimage.label(op)
    if n > 1:
        sz = ndimage.sum(op, lab, range(1, n + 1))
        if (sz < 12).any():
            bad.append(f"đốm rời {int((sz < 12).sum())}")
    ys, xs = np.nonzero(op)
    return bad, (np.ptp(ys) + 1, np.ptp(xs) + 1)


def grass(w, h):
    y, x = np.mgrid[:h, :w]
    a = np.where(((x // 8 + y // 8) % 2) == 0, 0, 1)[..., None]
    g = np.array([96, 140, 62]) * (1 - a) + np.array([88, 130, 56]) * a
    return Image.fromarray(g.astype(np.uint8), "RGB")


def main(g):
    fn, names = G[g]
    names = [n for n in names if (H / "out" / f"{n}.png").exists()]
    CW = 64 + 8 + 192 + 16
    LW = 150
    W, Hh = LW + 2 * CW, 24 + len(names) * 204
    sheet = grass(W, Hh)
    d = ImageDraw.Draw(sheet)
    d.text((LW + 10, 6), "TRUOC (1x | 3x)", fill=(255, 255, 255))
    d.text((LW + CW + 10, 6), "SAU (1x | 3x)", fill=(255, 255, 255))
    allbad = []
    for i, n in enumerate(names):
        y = 24 + i * 204
        bad, sz = check(H / "out" / f"{n}.png")
        allbad += [f"{n}: {b}" for b in bad]
        d.text((6, y + 90), f"{n}\n{sz[0]}x{sz[1]}", fill=(255, 255, 255))
        for c, src in enumerate((H / "before" / f"{n}.png", H / "out" / f"{n}.png")):
            im = Image.open(src).convert("RGBA")
            x = LW + c * CW
            sheet.paste(im, (x + 4, y + 70), im)
            big = im.resize((192, 192), Image.NEAREST)
            sheet.paste(big, (x + 76, y + 4), big)
    sheet.save(H / fn)
    print(fn, len(names), "icon;", "§10 OK" if not allbad else "LỖI:\n  " + "\n  ".join(allbad))


if __name__ == "__main__":
    main(sys.argv[1])
