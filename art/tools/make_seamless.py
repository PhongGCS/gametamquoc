"""
art/tools/make_seamless.py — texture nền lặp liền mép 512×512 (YEU_CAU_SPRITE §8, PROMPT_MESHY G2).

  uv run --python 3.12 --with pillow --with numpy --with scipy python art/tools/make_seamless.py \
      <raw.png> <out.png> [--crop x0,y0,x1,y1] [--patch sx,sy,dx,dy,w,h] [--contrast 0.7] [--frames 4]

Bước:
  1. (tuỳ chọn) cắt bỏ khung, chép một mảng sạch đè lên chỗ lỗi (chữ ký...), giảm tương phản quanh màu trung bình.
  2. Làm liền mép kiểu G2: S = ảnh dời nửa ô (mép S liền khi lặp); trộn O = S·(1−m) + ảnh·m, m = 1 quanh
     đường chữ thập giữa S (chỗ có đường nối) và 0 ở mép ô -> mép lấy từ S, giữa lấy từ ảnh gốc.
  3. Thu về 512 (Lanczos), ép màu bảng STYLE_GUIDE §6 (gồm tông bóng / sáng suy ra).
  4. Đo đường nối: so độ chênh màu giữa 2 cột/hàng kề nhau qua mép ô (khi ghép 2×2) với độ chênh trung bình
     giữa 2 cột kề nhau bên trong ảnh. Tỉ số ≈ 1 = không lộ nối.
  --frames N: thêm bản N frame xếp ngang (mỗi frame dời vòng 512/N px theo đường chéo) cho nước chảy.
Xuất <out>.png (+ <out>_2x2.png ghép thử) và in tỉ số đường nối.
"""

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from process_sprite import palette_from_style_guide, snap_to_palette  # noqa: E402

N = 512


def seam_ratio(a):
    a = a.astype(float)
    inner_x = np.abs(np.diff(a, axis=1)).mean()
    inner_y = np.abs(np.diff(a, axis=0)).mean()
    edge_x = np.abs(a[:, 0] - a[:, -1]).mean()
    edge_y = np.abs(a[0, :] - a[-1, :]).mean()
    return edge_x / inner_x, edge_y / inner_y


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw")
    ap.add_argument("out")
    ap.add_argument("--crop")
    ap.add_argument("--patch", action="append", default=[])
    ap.add_argument("--contrast", type=float, default=1.0)
    ap.add_argument("--frames", type=int, default=1)
    ap.add_argument("--no-palette", action="store_true")
    ap.add_argument("--no-blend", action="store_true", help="ảnh vào đã liền mép (vẽ bằng thuật toán): chỉ ép màu + đo")
    a = ap.parse_args()

    im = Image.open(a.raw).convert("RGB")
    if a.crop:
        im = im.crop(tuple(int(v) for v in a.crop.split(",")))
    img = np.asarray(im).astype(float).copy()
    for p in a.patch:
        sx, sy, dx, dy, w, h = (int(v) for v in p.split(","))
        img[dy:dy + h, dx:dx + w] = img[sy:sy + h, sx:sx + w]
    if a.contrast != 1.0:
        mean = img.reshape(-1, 3).mean(0)
        img = mean + (img - mean) * a.contrast

    H, W = img.shape[:2]

    def weight(n):
        # 1 ở giữa, 0 ở 2 mép (smoothstep) — giữa lấy ảnh gốc, mép lấy ảnh đã dời nửa ô
        t = 1 - np.abs(np.arange(n) - (n - 1) / 2) / ((n - 1) / 2)
        t = np.clip(t / 0.5, 0, 1)
        return t * t * (3 - 2 * t)

    if a.no_blend:
        O = img
    else:
        O = None
    # Trục ngang: B = dời nửa ô theo x -> 2 mép trái/phải của B là 2 cột kề nhau của ảnh gốc (liền mép);
    # đường nối của B nằm ở giữa, bị che bởi ảnh gốc (trọng số 1 ở giữa).
    if O is None:
        wx = weight(W)[None, :, None]
        O1 = img * wx + np.roll(img, W // 2, 1) * (1 - wx)
        # Trục dọc: làm tương tự trên O1 (dời theo y không phá tính liền mép theo x).
        wy = weight(H)[:, None, None]
        O = O1 * wy + np.roll(O1, H // 2, 0) * (1 - wy)

    small = np.asarray(Image.fromarray(O.clip(0, 255).astype(np.uint8)).resize((N, N), Image.LANCZOS))
    # resize có thể làm lệch 1 px ở mép: làm lại liền mép bằng cách lặp ảnh 3×3 rồi lấy ô giữa
    big = np.tile(np.asarray(Image.fromarray(O.clip(0, 255).astype(np.uint8))), (3, 3, 1))
    small = np.asarray(Image.fromarray(big).resize((N * 3, N * 3), Image.LANCZOS))[N:2 * N, N:2 * N]
    if not a.no_palette:
        _, pal = palette_from_style_guide()
        small = snap_to_palette(small, np.full(small.shape[:2], 255), pal)

    out = Path(a.out)
    rx, ry = seam_ratio(small)
    if a.frames > 1:
        step = N // a.frames
        frames = [np.roll(np.roll(small, i * step, 1), i * step // 2, 0) for i in range(a.frames)]
        Image.fromarray(np.concatenate(frames, 1)).save(out)
    else:
        Image.fromarray(small).save(out)
    Image.fromarray(np.tile(small, (2, 2, 1))).save(out.with_name(out.stem + "_2x2.png"))
    print(f"{out.name}: đường nối ngang {rx:.2f}, dọc {ry:.2f} (≈1 = không lộ; >1.5 cần xem lại)")


if __name__ == "__main__":
    main()
