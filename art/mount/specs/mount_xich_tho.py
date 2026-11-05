"""Spec rig — mount_xich_tho (Xích Thố — lông đỏ rực, bờm + đuôi lửa, yên vàng, tàn lửa khi chạy; tô lại màu từ Ngựa Nâu bằng tools/recolor.py). Dùng rig chung mount_common.py, ảnh gốc work/rgba/xich_tho_*."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mount_common import ANIM_LIST, FG, dirs  # noqa: E402,F401

CODE = "mount_xich_tho"
DIRS = dirs("xich_tho")
ANIMS = {d: ANIM_LIST for d in DIRS}


# ---------------- tàn lửa khi chạy (VFX vẽ thẳng vào frame walk, không viền, màu Lửa §6) ----------------
import numpy as np  # noqa: E402

FIRE = {"core": (0xFF, 0xF1, 0xB0), "main": (0xFF, 0x7A, 0x2A), "gold": (0xFF, 0xD3, 0x4D)}
# (x0, y0) điểm sinh ở ô 1x, (vx, vy) px/frame, pha lệch (frame) — chu kỳ 6 frame
SPARKS = {
    # ngang (nhìn sang phải): tàn bay ngược ra sau + lên từ bờm, lưng, đuôi
    "side": [(97, 34, -2.2, -1.6, 0), (106, 46, -2.0, -1.2, 3), (60, 50, -1.8, -1.4, 1), (34, 60, -1.6, -1.8, 4),
             (30, 76, -1.4, -1.2, 2)],
    # xuống / lên: tàn bốc lên hai bên thân
    "down": [(57, 54, -0.8, -2.2, 0), (103, 54, 0.8, -2.2, 3), (60, 80, -0.9, -1.8, 2), (100, 80, 0.9, -1.8, 5),
             (80, 22, 0.0, -1.5, 1)],
    "up": [(60, 54, -0.8, -2.2, 1), (100, 54, 0.8, -2.2, 4), (62, 84, -0.9, -1.8, 3), (98, 84, 0.9, -1.8, 0),
           (80, 24, 0.0, -1.5, 2)],
}


def _dot(img, x, y, k, col):
    h, w = img.shape[:2]
    for yy in range(y * k, (y + 1) * k):
        for xx in range(x * k, (x + 1) * k):
            if 0 <= yy < h and 0 <= xx < w and img[yy, xx, 3] == 0:     # chỉ vẽ chỗ trống (sau / quanh ngựa)
                img[yy, xx] = (*col, 255)


def EMBERS(d, anim, f, c1, c2):
    if anim != "walk":
        return c1, c2
    c1, c2 = c1.copy(), c2.copy()
    for x0, y0, vx, vy, ph in SPARKS[d]:
        t = (f + ph) % 6
        x, y = int(round(x0 + vx * t)), int(round(y0 + vy * t))
        big = t < 3                                   # mới bắn ra: dấu cộng 3×3 (lõi sáng + cam); sắp tắt: 2×2 vàng
        for img, k in ((c1, 1), (c2, 2)):
            if big:
                _dot(img, x, y, k, FIRE["core"])
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    _dot(img, x + dx, y + dy, k, FIRE["main"])
            else:
                for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
                    _dot(img, x + dx, y + dy, k, FIRE["gold"] if (dx + dy) % 2 == 0 else FIRE["main"])
    return c1, c2
