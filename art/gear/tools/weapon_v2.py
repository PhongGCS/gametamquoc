"""
gear/tools/weapon_v2.py — vũ khí đợt 2 từ lưới GPT Image:
  pole_v2.png (7 cột × 2 hàng): Đại Đao P0–P6 (lưỡi cong bản to) / Trường Thương P0–P6 (mũi mảnh, tua đỏ)
  p0_v2.png   (4 cột × 1 hàng): Quạt giấy / Gậy gỗ (Pháp Trượng) / Cung tre / Nỏ gỗ — vũ khí P0 của người mới

  uv run --with pillow --with numpy python art/gear/tools/weapon_v2.py [out_dir]

Mỗi vũ khí co vào ô 32×112 cùng chiều cao + đáy + giữa ngang với sprite P1 cũ cùng loại (điểm cầm trong sprites.json
tính theo tỉ lệ chiều cao nên vẫn khớp tay). Thêm meta sprites.json cho bản p0 (chép từ p1, tier 0).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from hat_v2 import key, cut_hat  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SPR = ROOT / "client/assets/sprites"
RAW = ROOT / "art/gear/source/raw"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else SPR
W, H = 32, 112


def fit(a, ref_name):
    ref = np.asarray(Image.open(SPR / f"{ref_name}.png").convert("RGBA"))
    ys, xs = np.nonzero(ref[..., 3] > 0)
    top, bot = ys.min(), ys.max()
    h = bot - top + 1
    s = h / a.shape[0]
    w = max(1, round(a.shape[1] * s))
    if w > W - 2:  # quá rộng (cung, nỏ): co theo bề ngang
        s = (W - 2) / a.shape[1]
        w = W - 2
        h = max(1, round(a.shape[0] * s))
    im = np.asarray(Image.fromarray(a).resize((w, h), Image.LANCZOS)).copy()
    im[..., 3] = np.where(im[..., 3] > 110, 255, 0)
    out = np.zeros((H, W, 4), np.uint8)
    ox = (W - w) // 2
    oy = bot + 1 - h
    out[oy:oy + h, ox:ox + w] = im
    return out


def cells(fn, cols, rows):
    g = Image.open(RAW / fn)
    cw, ch = g.width / cols, g.height / rows
    for r in range(rows):
        for c in range(cols):
            yield r, c, cut_hat(key(g.crop((int(c * cw), int(r * ch), int((c + 1) * cw), int((r + 1) * ch)))), 0.3)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    meta = json.load(open(SPR / "sprites.json"))
    made = []
    for r, c, a in cells("pole_v2.png", 7, 2):
        t = ["dao", "thuong"][r]
        Image.fromarray(fit(a, f"weapon_{t}_p1")).save(OUT / f"weapon_{t}_p{c}.png")
        made.append(f"weapon_{t}_p{c}")
    for _, c, a in cells("p0_v2.png", 4, 1):
        t = ["quat", "truong", "cung", "no"][c]
        Image.fromarray(fit(a, f"weapon_{t}_p1")).save(OUT / f"weapon_{t}_p0.png")
        made.append(f"weapon_{t}_p0")
    for t in ["dao", "thuong", "quat", "truong", "cung", "no"]:
        m = dict(meta.get(f"weapon_{t}_p1", {}))
        if m:
            m["tier"] = 0
            meta[f"weapon_{t}_p0"] = m
    if OUT == SPR:
        json.dump(meta, open(SPR / "sprites.json", "w"), ensure_ascii=False, indent=2)
    print(len(made), "vũ khí:", " ".join(made))


if __name__ == "__main__":
    main()
