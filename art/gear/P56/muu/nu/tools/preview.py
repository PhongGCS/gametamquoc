"""
gear/D/muu_nu/tools/preview.py — ảnh duyệt + GIF + ảnh chồng cũ/mới + kiểm tra §10 cho giáp P1 muu_nu.

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/D/muu_nu/tools/preview.py
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

B = Path(__file__).resolve().parents[1]
A = Path(__file__).resolve().parents[5]
CL = A.parent / "client/assets/sprites"
sys.path.insert(0, str(A / "tools"))
from process_sprite import palette_from_style_guide  # noqa: E402

HERO, TIER, KL = "muu_nu", __import__("os").environ["TIER"], "muu"
DIRS = ("down", "side", "up")
ROWS = [("idle", 4, 10), ("walk", 6, 10), ("attack", 6, 12), ("cast", 6, 12), ("hurt", 2, 10), ("die", 6, 10),
        ("gather", 4, 10), ("ride_idle", 4, 10), ("ride_walk", 6, 10)]
RI = {r[0]: i for i, r in enumerate(ROWS)}
GRASS = (125, 179, 90, 255)
PAL = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
S = B / "sprites"
G = B / "work/godot"


def L(p):
    return Image.open(p).convert("RGBA")


def cell(im, an, f):
    r = RI[an]
    return im.crop((f * 128, r * 128, f * 128 + 128, r * 128 + 128))


def on_grass(*layers, k=2):
    c = Image.new("RGBA", (128, 128), GRASS)
    for l in layers:
        c.alpha_composite(l)
    return c.resize((128 * k, 128 * k), Image.NEAREST)


def main():
    code = f"hero_{HERO}_{TIER}"
    picks = [("idle", 0), ("walk", 2), ("attack", 4), ("cast", 3), ("die", 5), ("ride_walk", 2)]
    W = 256 * (len(picks) + 1)
    canvas = Image.new("RGBA", (W, 256 * 4 + 60), (240, 236, 226, 255))
    d_ = ImageDraw.Draw(canvas)
    d_.text((6, 4), "old idle#0 | " + " | ".join(f"{a}#{f}" for a, f in picks) + f"  ({TIER.upper()} + mu + quat {TIER})",
            fill=(40, 30, 20, 255))
    for i, d in enumerate(DIRS):
        fan = L(G / f"{code}fan/{code}fan_{d}.png")
        old = L(CL / f"hero_{HERO}_{d}.png")
        canvas.alpha_composite(on_grass(cell(old, "idle", 0)), (0, 20 + 256 * i))
        for j, (an, f) in enumerate(picks):
            canvas.alpha_composite(on_grass(cell(fan, an, f)), (256 * (j + 1), 20 + 256 * i))
        d_.text((4, 22 + 256 * i), d, fill=(255, 255, 255, 255))
    # hàng lớp (down idle#0): giáp | +khăn | +tóc gốc | khăn riêng | tóc riêng | fg (attack#4)
    base, helm = L(S / f"{code}_down.png"), L(S / f"helm_{KL}_{TIER}_nu_down.png")
    hair, fg = L(CL / f"hair_{HERO}_down.png"), L(S / f"{code}_fg_down.png")
    tiles = [on_grass(cell(base, "idle", 0)), on_grass(cell(base, "idle", 0), cell(helm, "idle", 0)),
             on_grass(cell(base, "idle", 0), cell(hair, "idle", 0)), on_grass(cell(helm, "idle", 0)),
             on_grass(cell(hair, "idle", 0)), on_grass(cell(fg, "attack", 4))]
    y = 20 + 256 * 3 + 20
    d_.text((6, y - 16), "layers (down idle#0): armor | armor+wrap | armor+hair | wrap only | hair only | fg attack#4",
            fill=(40, 30, 20, 255))
    for j, t in enumerate(tiles):
        canvas.alpha_composite(t, (256 * j, y))
    canvas.save(B / f"preview_{TIER}_{HERO}.png")

    # ảnh chồng cũ / mới: viền sheet cũ (đỏ) lên sheet mới (giáp + khăn, không vũ khí), vạch y=119, chấm pivot
    picks2 = [("idle", 0), ("walk", 3), ("attack", 4), ("die", 5)]
    ov = Image.new("RGBA", (384 * 4, 384 * 3 + 20), (240, 236, 226, 255))
    od = ImageDraw.Draw(ov)
    od.text((6, 4), "red = old sheet outline; white line y=119; blue dot = pivot (64,119)", fill=(40, 30, 20, 255))
    stats = []
    for i, d in enumerate(DIRS):
        old = L(CL / f"hero_{HERO}_{d}.png")
        base, helm = L(S / f"{code}_{d}.png"), L(S / f"helm_{KL}_{TIER}_nu_{d}.png")
        for j, (an, f) in enumerate(picks2):
            new = Image.new("RGBA", (128, 128))
            new.alpha_composite(cell(base, an, f))
            new.alpha_composite(cell(helm, an, f))
            oa = np.asarray(cell(old, an, f))[..., 3] > 0
            edge = oa & ~ndimage.binary_erosion(oa)
            t = np.asarray(on_grass(new, k=1)).copy()
            t[edge] = (230, 30, 30, 255)
            ti = Image.fromarray(t).resize((384, 384), Image.NEAREST)
            dd = ImageDraw.Draw(ti)
            dd.line([(0, 119 * 3 + 1), (384, 119 * 3 + 1)], fill=(255, 255, 255, 255))
            dd.ellipse([64 * 3 - 4, 119 * 3 - 3, 64 * 3 + 4, 119 * 3 + 5], fill=(40, 80, 255, 255))
            ov.alpha_composite(ti, (384 * j, 20 + 384 * i))
            na = np.asarray(new)[..., 3] > 0
            bo = np.zeros_like(na)
            bo[70:] = True
            iou = (na & oa & bo).sum() / max(((na | oa) & bo).sum(), 1)
            cy_o, cx_o = np.argwhere(oa & bo).mean(0)
            cy_n, cx_n = np.argwhere(na & bo).mean(0)
            stats.append((d, an, f, iou, float(np.hypot(cy_o - cy_n, cx_o - cx_n))))
    ov.save(B / f"preview_overlay_{TIER}.png")
    for s in stats:
        print(f"chồng {s[0]} {s[1]}#{s[2]}: IoU thân {s[3]:.3f}, lệch tâm thân {s[4]:.2f} px")

    # GIF chạy lặp (bản xem trước cầm quạt) + không khăn (giáp + tóc gốc) hàng walk
    gd = B / "preview"
    gd.mkdir(exist_ok=True)
    for d in DIRS:
        fan = L(G / f"{code}fan/{code}fan_{d}.png")
        for an, n, fps in ROWS:
            fr = [on_grass(cell(fan, an, f), k=3).convert("RGB") for f in range(n)]
            fr[0].save(gd / f"{code}_{d}_{an}.gif", save_all=True, append_images=fr[1:], duration=1000 // fps, loop=0)
        base, hair = L(S / f"{code}_{d}.png"), L(CL / f"hair_{HERO}_{d}.png")
        fr = [on_grass(cell(base, "walk", f), cell(hair, "walk", f), k=3).convert("RGB") for f in range(6)]
        fr[0].save(gd / f"{code}_nohelm_{d}_walk.gif", save_all=True, append_images=fr[1:], duration=100, loop=0)

    # §10
    for p in sorted(S.glob("*.png")):
        im = np.asarray(L(p))
        op = im[..., 3] > 0
        bad = sum(1 for c in map(tuple, im[op][:, :3]) if c not in PAL)
        k = 2 if "@2x" in p.name else 1
        C = 128 * k
        touch = False
        for r in range(im.shape[0] // C):
            for c in range(im.shape[1] // C):
                a = op[r * C:(r + 1) * C, c * C:(c + 1) * C]
                if a[0].any() or a[-1].any() or a[:, 0].any() or a[:, -1].any():
                    touch = True
        print(f"{p.name}: màu ngoài §6 = {bad}, chạm mép ô: {'CÓ' if touch else 'không'}")


if __name__ == "__main__":
    main()
