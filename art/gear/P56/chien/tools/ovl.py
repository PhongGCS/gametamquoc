"""ovl.py <out> <job> <hero> <tier> <dir>... — ảnh đã căn (work/rgba/*_v1) + viền đỏ ảnh rig gốc, để soi căn khung."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
out, job, hero, tier, *dirs = sys.argv[1:]
ims = []
for d in dirs:
    rv = "v2" if (hero == "chien_nu" and d == "up") else "v1"
    ref = np.asarray(Image.open(f"buoc2/work/rgba/{hero}_{d}_rig_{rv}.png").convert("RGBA"))
    new = Image.open(f"gear/P56/chien/{job}/work/rgba/{hero}_{tier}_{d}_v1.png").convert("RGBA")
    bg = Image.new("RGBA", new.size, (125, 179, 90, 255)); bg.alpha_composite(new); a = np.asarray(bg).copy()
    m = ref[..., 3] > 127; e = m & ~ndimage.binary_erosion(m, iterations=3)
    a[e] = (255, 0, 0, 255); ims.append(Image.fromarray(a).convert("RGB").resize((448, 600)))
c = Image.new("RGB", (448 * len(ims), 600)); [c.paste(i, (k * 448, 0)) for k, i in enumerate(ims)]; c.save(out)
