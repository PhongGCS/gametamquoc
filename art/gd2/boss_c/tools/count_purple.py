"""Đếm điểm tím Độc §6 #5A2E8F trên sheet (BRIEF_GD2C: bắt buộc cho sprite không phải fx độc). python count_purple.py <png>..."""
import sys
import numpy as np
from PIL import Image
for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert("RGBA"))
    print(p.split("/")[-1], "tím #5A2E8F:", int(((a[..., 0] == 0x5A) & (a[..., 1] == 0x2E) & (a[..., 2] == 0x8F) & (a[..., 3] > 0)).sum()))
