"""Kiếm Tào Tháo (Ỷ Thiên) = kiếm báu vt_sword_v1 (boss_b) tô chuôi quấn đỏ -> đen sơn mài (hợp giáp đen viền vàng). 0 credit.
  python recolor_sword.py  -> work/rgba/tt_sword_v1.png"""
from pathlib import Path
import numpy as np
from PIL import Image
B = Path(__file__).resolve().parents[1]
a = np.asarray(Image.open(B / "work/rgba/vt_sword_v1.png").convert("RGBA")).copy()
c = a[..., :3].astype(float)
H = a.shape[0]
ys = np.arange(H)[:, None] * np.ones(a.shape[1])[None]
red = (c[..., 0] > c[..., 1] + 40) & (c[..., 0] > c[..., 2] + 30) & (a[..., 3] > 0)
wrap = red & (ys > 770) & (ys < 935)          # chỉ phần chuôi quấn (giữ ngọc đỏ ở chắn + tua đỏ)
lum = c[..., 0] * 0.5 + c[..., 1] * 0.3 + c[..., 2] * 0.2
k = np.clip(lum / max(1, lum[wrap].max()), 0.35, 1.0)
base = np.array([0x4A, 0x48, 0x52], float)      # xám đen sơn mài, bước ép §6 sẽ đưa về đen #2B2A30/viền
a[wrap, :3] = (base[None] * k[wrap][:, None]).astype(np.uint8)
print("tô chuôi", int(wrap.sum()), "px")
Image.fromarray(a).save(B / "work/rgba/tt_sword_v1.png")
