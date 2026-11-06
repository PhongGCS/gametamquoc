"""Quạt P6: tua đỏ treo DƯỚI chuôi làm ảnh cao hơn thân quạt -> weapon_a.export (cỡ theo cả ảnh) làm thân quạt nhỏ đi và grip
lệch khỏi cán. Bản này tính cỡ + grip theo THÂN quạt (đỉnh lông -> hết nắp chuôi, y<BODY) như P1–P4, tua vẽ thêm bên dưới.
  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/P56/weapon/tools/fix_quat_p6.py"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

A = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(A / "gear/A/tools"))
import weapon_a  # noqa: E402
from process_sprite import add_outer_outline, finish_cell, resize_premult  # noqa: E402
from rig_build import HEIGHT4  # noqa: E402

W = A / "gear/P56/weapon"
BODY = 522                       # hàng cuối nắp chuôi trong work/rgba/weapon_quat_p6.png (đo theo bề rộng: nắp ~504–521, dây tua từ 522)

piece = np.asarray(Image.open(W / "work/rgba/weapon_quat_p6.png").convert("RGBA"))
t = weapon_a.TYPES["quat"]
iy = np.nonzero(piece[:BODY, :, 3] > 127)[0]
body_h = iy.max() - iy.min() + 1
h2 = t["height_frac"] * HEIGHT4 / 2
s = h2 / body_h
small = resize_premult(piece, (max(1, round(piece.shape[1] * s)), round(piece.shape[0] * s)))
gy = iy.min() + t["grip_frac"] * body_h
row = np.nonzero(piece[int(gy), :, 3] > 127)[0]
gx = row.mean()
W2, H2 = weapon_a.CELL1[0] * 2, weapon_a.CELL1[1] * 2
cell = np.zeros((H2, W2, 4), np.uint8)
ox = round(W2 / 2 - gx * s)
oy = (H2 - round(h2)) // 2
cell[oy:oy + small.shape[0], ox:ox + small.shape[1]] = small
cell = add_outer_outline(cell, 2)
c2, c1 = finish_cell(cell, weapon_a.CELL1)
out = W / "sprites"
Image.fromarray(c2).save(out / "weapon_quat_p6@2x.png")
Image.fromarray(c1).save(out / "weapon_quat_p6.png")
grip1 = [round(float(ox + gx * s) / 2, 2), round(float(oy + gy * s) / 2, 2)]
meta = json.loads((out / "weapon_quat_p6.json").read_text())
meta["grip_px"] = grip1
meta["note_p6"] = "cỡ/grip tính theo thân quạt (không tính tua đỏ treo dưới chuôi)"
(out / "weapon_quat_p6.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
print("quat_p6 grip", grip1, "body_h", body_h, "full", piece.shape[0])
