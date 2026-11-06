"""recolor <src> <dst> <h0> <h1> <s_min> <v_max> <new_h> <s_mul> <v_mul>: đổi màu vùng hue [h0,h1] (độ), s>=s_min, v<=v_max
trong work/rgba/<src>.png -> work/rgba/<dst>.png (giữ sắc độ đậm/nhạt 2 tông)."""
import sys, numpy as np
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
h0, h1, smin, vmax, nh, sm, vm = map(float, sys.argv[3:10])
a = np.asarray(Image.open(f"work/rgba/{src}.png")).copy()
hsv = np.asarray(Image.fromarray(a[..., :3]).convert("HSV")).astype(float)
H, S, V = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
m = (H >= h0) & (H <= h1) & (S >= smin) & (V <= vmax) & (a[..., 3] > 0)
hsv[..., 0][m] = nh * 255 / 360
hsv[..., 1][m] = np.clip(S[m] * sm, 0, 1) * 255
hsv[..., 2][m] = np.clip(V[m] * vm, 0, 1) * 255
rgb = np.asarray(Image.fromarray(hsv.astype(np.uint8), "HSV").convert("RGB"))
a[..., :3] = rgb; Image.fromarray(a).save(f"work/rgba/{dst}.png"); print(dst, "đổi", int(m.sum()), "px")
