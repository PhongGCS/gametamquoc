"""
gear/A/tools/weapon_a.py — cắt 4 vũ khí từ 1 ảnh (P1..P4 trái -> phải) + xuất sprite đứng cho game (nhánh A, M1).
Mở rộng gear/tools/weapon.py: tách theo THÀNH PHẦN LIỀN KHỐI (món đứng sát nhau vẫn tách được), TYPES đủ 6 loại.

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/A/tools/weapon_a.py <raw.png> <loai>

Ra: gear/A/work/rgba/weapon_<loai>_p<n>.png (độ phân giải gốc), gear/A/sprites/weapon_<loai>_p<n>.png (+@2x, .json).
Ô 1x chung 32×112, điểm cầm giữa ô theo chiều ngang, món căn giữa theo chiều dọc. Cỡ = height_frac × chiều cao người (rig).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

A = Path(__file__).resolve().parents[3]          # art/
sys.path.insert(0, str(A / "tools"))
sys.path.insert(0, str(A / "rig"))
from process_sprite import add_outer_outline, finish_cell, remove_background, resize_premult  # noqa: E402
from rig_build import HEIGHT4  # noqa: E402

# height_frac = chiều cao vũ khí / chiều cao người; grip_frac = điểm cầm tính từ ĐỈNH ảnh dọc
TYPES = {
    "dao": {"height_frac": 0.95, "grip_frac": 0.74, "src": "rig/specs/hero_chien_nam.py (guandao)"},
    "thuong": {"height_frac": 0.98, "grip_frac": 0.72, "src": "tự chọn: giáo dài ngang đao, cầm 1/4 dưới cán như đao"},
    "quat": {"height_frac": 0.30, "grip_frac": 0.88, "src": "rig/specs/hero_muu_nam.py (FAN_H, FAN_GRIP)"},
    "truong": {"height_frac": 0.90, "grip_frac": 0.62, "src": "tự chọn: trượng cao gần ngang người; cầm 0.62 để đầu dưới chạm đất khi tay buông (0.45 thì thò quá chân)"},
    "cung": {"height_frac": 0.55, "grip_frac": 0.50, "src": "cao theo rig hero_cung_nam.py (BOW_H 0.55); cầm 0.50 = tay cầm giữa thân ở bộ cung mới (bow_v1 cũ là 0.62)"},
    "no": {"height_frac": 0.50, "grip_frac": 0.58, "dir_rot": {"side": 90}, "src": "tự chọn: nỏ ngắn nửa người, cầm ở báng ngay dưới lẫy (lẫy ở 0.45–0.55); hướng side xoay thêm 90° (cánh nỏ chĩa ra trước) vì rig cung cầm cung dựng đứng"},
}
CELL1 = (32, 112)
TIERS = ("p1", "p2", "p3", "p4")


def split4(rgba):
    solid = rgba[..., 3] > 127
    lab, n = ndimage.label(solid)
    sizes = ndimage.sum(solid, lab, range(1, n + 1))
    big = list(1 + np.argsort(sizes)[::-1][:4])
    big = [b for b in big if sizes[b - 1] > 3000]
    assert len(big) == 4, f"chỉ thấy {len(big)} mảng lớn"
    cx = {b: np.nonzero(lab == b)[1].mean() for b in big}
    big.sort(key=lambda b: cx[b])
    # mảnh nhỏ (dây cung rời, tua...) -> mảng lớn gần nhất theo x tâm
    owner = np.zeros(n + 1, int)
    for i in range(1, n + 1):
        if sizes[i - 1] < 60:
            continue
        x = np.nonzero(lab == i)[1].mean()
        owner[i] = min(big, key=lambda b: abs(cx[b] - x))
    pieces = []
    for b in big:
        m = np.isin(lab, np.nonzero(owner == b)[0])
        m = ndimage.binary_dilation(m, iterations=3)            # giữ viền mờ quanh mép
        p = rgba.copy()
        p[~m, 3] = 0
        ys, xs = np.nonzero(p[..., 3] > 0)
        pieces.append(p[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
    return pieces


def export(piece, loai, tier, out):
    t = TYPES[loai]
    h2 = t["height_frac"] * HEIGHT4 / 2
    s = h2 / piece.shape[0]
    w2 = max(1, round(piece.shape[1] * s))
    small = resize_premult(piece, (w2, round(h2)))
    iy = np.nonzero(piece[..., 3] > 127)[0]
    gy = iy.min() + t["grip_frac"] * (iy.max() - iy.min() + 1)
    row = np.nonzero(piece[int(gy), :, 3] > 127)[0]
    gx = row.mean() if len(row) else piece.shape[1] / 2
    W2, H2 = CELL1[0] * 2, CELL1[1] * 2
    cell = np.zeros((H2, W2, 4), np.uint8)
    ox = round(W2 / 2 - gx * s)
    oy = (H2 - small.shape[0]) // 2
    x0, x1 = max(0, ox), min(W2, ox + small.shape[1])
    assert x0 - ox >= 0 and ox + small.shape[1] - x1 <= 4, f"{loai}_{tier}: rộng quá ô ({small.shape[1]} px @2x)"
    cell[oy:oy + small.shape[0], x0:x1] = small[:, x0 - ox:x1 - ox]
    cell = add_outer_outline(cell, 2)
    c2, c1 = finish_cell(cell, CELL1)
    name = f"weapon_{loai}_{tier}"
    Image.fromarray(c2).save(out / f"{name}@2x.png")
    Image.fromarray(c1).save(out / f"{name}.png")
    grip1 = [round(float(ox + gx * s) / 2, 2), round(float(oy + gy * s) / 2, 2)]
    meta = {"type": loai, "tier": int(tier[1]), "height_frac": t["height_frac"], "grip_frac": t["grip_frac"],
            "cell": list(CELL1), "grip_px": grip1, **({"dir_rot": t["dir_rot"]} if "dir_rot" in t else {}),
            "note": "ảnh dọc, đầu lên trên; gắn grip_px vào điểm tay (hand_anchor.json), biến đổi theo m quanh điểm đó"}
    (out / f"{name}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    yy = np.nonzero(c1[..., 3].any(1))[0]
    xx = np.nonzero(c1[..., 3].any(0))[0]
    edge = c1[0, :, 3].any() or c1[-1, :, 3].any() or c1[:, 0, 3].any() or c1[:, -1, 3].any()
    print(f"  {name}: 1x {xx.max() - xx.min() + 1}×{yy.max() - yy.min() + 1}px, grip {grip1}, chạm mép ô: {bool(edge)}")


def main():
    raw, loai = sys.argv[1], sys.argv[2]
    rgb, fg, _ = remove_background(Image.open(raw).convert("RGB"))
    rgba = np.dstack([rgb, (fg * 255).astype(np.uint8)])
    work = A / "gear/A/work/rgba"
    out = A / "gear/A/sprites"
    work.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    for piece, tier in zip(split4(rgba), TIERS):
        Image.fromarray(piece).save(work / f"weapon_{loai}_{tier}.png")
        export(piece, loai, tier, out)


if __name__ == "__main__":
    main()
