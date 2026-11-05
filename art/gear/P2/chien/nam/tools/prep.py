"""
gear/tools/prep_p3.py — chuẩn bị ảnh gốc giáp P3 cho rig (Mãnh Tướng nam).

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/tools/prep_p3.py <phẩm> <dir>...

1. Tách nền magenta ảnh Meshy (gear/source/raw/chien_nam_<p>_<dir>_v1.png).
2. Căn theo ảnh gốc rig hiện tại (buoc2/work/rgba/chien_nam_<dir>_rig_v1.png): dò tỉ lệ + dịch chuyển cho phần
   THÂN (dưới cổ) trùng nhiều nhất (IoU alpha), rồi biến đổi ảnh mới về đúng khung ảnh gốc
   -> mọi đa giác / điểm xoay trong art/rig/specs/hero_chien_nam.py dùng nguyên được.
Ra: gear/work/rgba/chien_nam_<p>_<dir>_v1.png (896×1200, RGBA).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

A = Path(__file__).resolve().parents[5]          # art/
sys.path.insert(0, str(A / "tools"))
from process_sprite import remove_background  # noqa: E402

NECK_Y = {"down": 620, "side": 620, "up": 620}     # chỉ so phần dưới đường này (bỏ đầu / mũ)


def warp(rgba, s, dx, dy, size, about):
    """phóng s quanh điểm `about` rồi dời (dx, dy); ra khung size."""
    W, H = size
    cx, cy = about
    # ảnh ra (x, y) <- ảnh vào ((x - dx - cx) / s + cx, (y - dy - cy) / s + cy)
    coeffs = (1 / s, 0, cx - (dx + cx) / s, 0, 1 / s, cy - (dy + cy) / s)
    im = Image.fromarray(rgba, "RGBA")
    pm = np.asarray(im).astype(float)
    pm[..., :3] *= pm[..., 3:4] / 255
    chans = [Image.fromarray(pm[..., i].astype(np.float32), "F").transform((W, H), Image.AFFINE, coeffs,
                                                                          resample=Image.BICUBIC)
             for i in range(4)]
    out = np.dstack([np.asarray(c) for c in chans]).clip(0, 255)
    a = out[..., 3:4]
    out[..., :3] = np.where(a > 0, out[..., :3] * 255 / np.maximum(a, 1e-6), 0)
    return out.clip(0, 255).astype(np.uint8)


def main():
    tier, dirs = sys.argv[1], sys.argv[2:]
    for d in dirs:
        ref = np.asarray(Image.open(A / f"buoc2/work/rgba/chien_nam_{d}_rig_v1.png").convert("RGBA"))
        raw = Image.open(A / f"gear/P2/chien/nam/source/raw/chien_nam_{tier}_{d}_v1.png").convert("RGB")
        rgb, fg, _ = remove_background(raw)
        new = np.dstack([rgb, (fg * 255).astype(np.uint8)])
        H, W = ref.shape[:2]
        if new.shape[:2] != (H, W):
            new = np.asarray(Image.fromarray(new, "RGBA").resize((W, H), Image.LANCZOS))
        ra = ref[..., 3] > 127
        ys = np.nonzero(ra.any(1))[0]
        about = (W / 2, ys.max())
        # dò trên mask alpha thu 1/4 (nhanh), rồi tinh chỉnh 1 px ở độ phân giải gốc chỉ với mask
        q = 4
        body = np.zeros((H, W), bool)
        body[NECK_Y[d]:] = True
        na = Image.fromarray(((new[..., 3] > 127) * 255).astype(np.uint8), "L")

        def mask(s, dx, dy, k):
            cx, cy = about
            co = (1 / s, 0, cx - (dx + cx) / s, 0, 1 / s, cy - (dy + cy) / s)
            m = na.transform((W, H), Image.AFFINE, co, resample=Image.NEAREST)
            return np.asarray(m.resize((W // k, H // k), Image.NEAREST)) > 127

        rq = np.asarray(Image.fromarray(ra).resize((W // q, H // q), Image.NEAREST))
        bq = body[::q, ::q][:H // q, :W // q]

        def score(m, r, b):
            return (m & r & b).sum() / max(((m | r) & b).sum(), 1)

        best = (-1, None)
        for s in np.arange(0.95, 1.051, 0.01):
            for dy in range(-20, 21, 4):
                for dx in range(-20, 21, 4):
                    v = score(mask(s, dx, dy, q), rq, bq)
                    if v > best[0]:
                        best = (v, (s, dx, dy))
        s0, dx0, dy0 = best[1]
        best = (-1, None)
        for s in (s0 - 0.005, s0, s0 + 0.005):
            for dy in range(dy0 - 3, dy0 + 4):
                for dx in range(dx0 - 3, dx0 + 4):
                    v = score(mask(s, dx, dy, 1), ra, body)
                    if v > best[0]:
                        best = (v, (s, dx, dy))
        s, dx, dy = best[1]
        out = warp(new, s, dx, dy, (W, H), about)
        # đáy chân mới phải trùng đáy gốc (pivot 8 px): dời dọc phần chênh (P2 side: chân sải khác, dò thân kéo đáy lên 7 px)
        drop = int(np.nonzero(out[..., 3] > 127)[0].max() - ys.max())
        if drop and abs(drop) <= 15:
            out = np.roll(out, -drop, axis=0)
            if drop > 0:
                out[-drop:] = 0
            else:
                out[:-drop] = 0
            print(f"   {d}: dời dọc {-drop} px cho đáy trùng gốc")
        Path(A / "gear/P2/chien/nam/work/rgba").mkdir(parents=True, exist_ok=True)
        Image.fromarray(out, "RGBA").save(A / f"gear/P2/chien/nam/work/rgba/chien_nam_{tier}_{d}_v1.png")
        oy, ox = np.nonzero(out[..., 3] > 127)
        print(f"{d}: tỉ lệ {s:.2f}, dời ({dx}, {dy}) px, IoU thân {best[0]:.3f}; "
              f"bbox mới x {ox.min()}-{ox.max()} y {oy.min()}-{oy.max()} | gốc y {ys.min()}-{ys.max()}")


if __name__ == "__main__":
    main()
