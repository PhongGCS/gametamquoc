"""P56/chien/tools/feet.py <job> <hero> <tier> <dir> <y0> — kéo dãn đoạn chân (y ≥ y0) của ảnh đã căn (work/rgba/*_v1) để đáy giày
trùng đáy ảnh rig gốc (ảnh Meshy vẽ chân ngắn hơn ~15 px nguồn -> đáy idle 118 thay vì 119). Chạy sau prep, trước split."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
A = Path(__file__).resolve().parents[4]
job, hero, tier, d, y0 = sys.argv[1:6]; y0 = int(y0)
rv = "v2" if (hero == "chien_nu" and d == "up") else "v1"
ref = np.asarray(Image.open(A / f"buoc2/work/rgba/{hero}_{d}_rig_{rv}.png"))[..., 3] > 127
p = A / f"gear/P56/chien/{job}/work/rgba/{hero}_{tier}_{d}_v1.png"
im = np.asarray(Image.open(p).convert("RGBA"))
b_ref = np.nonzero(ref.any(1))[0].max(); b_new = np.nonzero((im[..., 3] > 127).any(1))[0].max()
k = (b_ref - y0) / (b_new - y0)
top = Image.fromarray(im[:y0]); low = Image.fromarray(im[y0:b_new + 1])
low = low.resize((im.shape[1], b_ref - y0 + 1), Image.LANCZOS)
out = np.zeros_like(im); out[:y0] = im[:y0]; out[y0:b_ref + 1] = np.asarray(low)
Image.fromarray(out).save(p)
print(f"{d}: đáy {b_new} -> {b_ref} (dãn y ≥ {y0} ×{k:.3f})")
