"""
gear/P56/cape/tools/preview56.py — ảnh duyệt áo choàng P4 | P5 | P6 ghép trên 6 hero × 3 hướng (giáp + mũ P4 của client).

  uv run --python 3.12 --with pillow --with numpy python gear/P56/cape/tools/preview56.py

Thứ tự vẽ như client (gear_draw.gd + entity_view.gd): [ngựa] → down/side: áo → giáp → mũ → [ngựa fg];
up: giáp → áo → mũ → [ngựa fg]. Cưỡi: ngựa ngua_nau, hông hero (64,106) đặt lên yên (80,58) — như entity_view.
Cột mỗi phẩm: idle#0, walk#2, die#5, ride_walk#2 (+ngựa). Hàng: hero × hướng.
Ghi preview_capes_p56.png + preview/cape_<hero>_p6_<dir>_ride.gif (2 hero).
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

A = Path(__file__).resolve().parents[4]           # art/
CL = A.parent / "client/assets/sprites"
C = A / "gear/P56/cape"
HEROES = ["chien_nam", "chien_nu", "muu_nam", "muu_nu", "cung_nam", "cung_nu"]
DIRS = ("down", "side", "up")
ROWS = ["idle", "walk", "attack", "cast", "hurt", "die", "gather", "ride_idle", "ride_walk"]
SHOTS = [("idle", 0), ("walk", 2), ("die", 5), ("ride_walk", 2)]
T = 192                                            # ô xem 1x (đủ chỗ ngựa 160)
O = (96, 180)                                      # gốc chân trong ô xem
BG = (125, 179, 90, 255)
data = json.loads((A / "gear/cape_anchor.json").read_text())


def cape_path(n, d):
    return (A / "gear/cape/sprites" if n <= 4 else C / "sprites") / f"cape_p{n}_{d}@2x.png"


def place(img2, fr, anchor2, size):
    L = np.array(fr["m"], float).reshape(2, 2)
    M = np.eye(3)
    M[:2, :2] = L
    M[:2, 2] = [fr["x"] * 2, fr["y"] * 2]
    M = M @ np.array([[1, 0, -anchor2[0]], [0, 1, -anchor2[1]], [0, 0, 1]])
    inv = np.linalg.inv(M)
    pm = np.asarray(img2).astype(np.float32)
    pm[..., :3] *= pm[..., 3:4] / 255
    ch = [np.asarray(Image.fromarray(pm[..., i], "F").transform((size, size), Image.AFFINE, tuple(inv[:2].flatten()),
                                                                 resample=Image.BILINEAR)) for i in range(4)]
    o = np.dstack(ch)
    a = o[..., 3:4]
    o[..., :3] = np.where(a > 0, o[..., :3] * 255 / np.maximum(a, 1e-6), 0)
    o[..., 3] = np.where(o[..., 3] > 110, 255, 0)
    return Image.fromarray(o.clip(0, 255).astype(np.uint8))


_c = {}


def img2x(p):
    if p not in _c:
        im = Image.open(p).convert("RGBA")
        _c[p] = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    return _c[p]


def compose(hero, d, an, f, tier):
    cls, g = hero.split("_")
    sheet = img2x(CL / f"hero_{hero}_p4_{d}.png")
    hp = CL / (f"helm_{cls}_p4_nu_{d}.png" if g == "nu" else f"helm_{cls}_p4_{d}.png")
    head = img2x(hp)
    box = (f * 256, ROWS.index(an) * 256, f * 256 + 256, ROWS.index(an) * 256 + 256)
    fr = data["heroes"][hero][d][an][f]
    an_ = data["image"]["anchor"][d]
    cape = place(Image.open(cape_path(tier, d)).convert("RGBA"), fr, (an_[0] * 2, an_[1] * 2), 256)
    ride = an.startswith("ride")
    out = Image.new("RGBA", (T * 2, T * 2), BG)
    hx, hy = O[0] - 64, O[1] - 120 + (-48 if ride else 0)
    hpos = (hx * 2, hy * 2)
    if ride:
        horse = img2x(CL / f"mount_ngua_nau_{d}.png")
        hb = (2 * 320, 256, 3 * 320, 512)            # walk = hàng 1, frame 2 (ô 160×128 → @2x 320×256)
        out.alpha_composite(horse.crop(hb), ((O[0] - 80) * 2, (O[1] - 120) * 2))
    layer = Image.new("RGBA", (256, 256))
    if d != "up":
        layer.alpha_composite(cape)
    layer.alpha_composite(sheet.crop(box))
    if d == "up":
        layer.alpha_composite(cape)
    layer.alpha_composite(head.crop(box))
    out.alpha_composite(layer, hpos)
    if ride and (CL / f"mount_ngua_nau_{d}_fg.png").exists():
        out.alpha_composite(img2x(CL / f"mount_ngua_nau_{d}_fg.png").crop(hb), ((O[0] - 80) * 2, (O[1] - 120) * 2))
    return out


def main():
    tiers = (4, 5, 6)
    W = len(tiers) * len(SHOTS) * T
    Hh = len(HEROES) * len(DIRS) * T
    cv = Image.new("RGB", (W, Hh + 24), (40, 40, 40))
    dr = ImageDraw.Draw(cv)
    for k, n in enumerate(tiers):
        dr.text((k * len(SHOTS) * T + 8, 6), f"P{n}  (idle / walk / die / ride_walk)", fill=(255, 255, 255))
    r = 0
    for hero in HEROES:
        for d in DIRS:
            for k, n in enumerate(tiers):
                for j, (an, f) in enumerate(SHOTS):
                    t = compose(hero, d, an, f, n).resize((T, T), Image.NEAREST).convert("RGB")
                    cv.paste(t, ((k * len(SHOTS) + j) * T, 24 + r * T))
            dr.text((4, 24 + r * T + 4), f"{hero} {d}", fill=(0, 0, 0))
            r += 1
    for k in range(1, len(tiers)):
        dr.line([(k * len(SHOTS) * T, 0), (k * len(SHOTS) * T, Hh + 24)], fill=(255, 255, 255), width=2)
    cv.save(C / "preview_capes_p56.png")
    (C / "preview").mkdir(exist_ok=True)
    for hero in ("chien_nam", "muu_nu"):
        for d in DIRS:
            for an in ("walk", "ride_walk"):
                fr = [compose(hero, d, an, f, 6).resize((T * 2, T * 2), Image.NEAREST).convert("RGB") for f in range(6)]
                fr[0].save(C / f"preview/cape_{hero}_p6_{d}_{an}.gif", save_all=True, append_images=fr[1:], duration=100, loop=0)
    print("đã ghi preview_capes_p56.png + GIF")


if __name__ == "__main__":
    main()
