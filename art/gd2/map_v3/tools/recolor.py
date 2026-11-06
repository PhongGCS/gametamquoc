"""recolor.py <in> <out> <#base> [contrast] — chuyển nền về màu gốc mới: giữ độ lệch sáng/tối từng điểm so với màu
trung bình (hạt sỏi, cỏ có màu khác nền giữ lại nếu lệch hue nhiều)."""
import sys, colorsys
import numpy as np
from PIL import Image
src, out, base = sys.argv[1:4]
k = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
a = np.asarray(Image.open(src).convert("RGB")).astype(float)
mean = np.median(a.reshape(-1, 3), 0)
b = np.array([int(base[i:i + 2], 16) for i in (1, 3, 5)], float)
d = a - mean
dist = np.sqrt((d ** 2).sum(-1))
# điểm gần màu nền (đất) -> đổi theo màu mới; điểm khác hẳn (sỏi, cỏ) -> giữ, chỉ kéo nhẹ
w = np.clip((dist - 40) / 40, 0, 1)[..., None]
lum = d.mean(-1, keepdims=True)
new = b + lum * k * (b / max(b.mean(), 1))
o = new * (1 - w) + (a - mean + b) * w * 0.5 + a * w * 0.5
Image.fromarray(o.clip(0, 255).astype(np.uint8)).save(out)
