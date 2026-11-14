"""defringe.py <norm_name...>: viền hồng tím (pha nền magenta khi tách thân) ở out/norm/<name>.png → màu nét viền tối.
Thân nghiêng (body_nam_side): viền trong giữa hai chân lộ ra khi bước (walk) thành chấm tím giữa hai bàn chân trên sheet."""
import sys, numpy as np
from PIL import Image
for n in sys.argv[1:]:
    p = f'out/norm/{n}.png'
    a = np.asarray(Image.open(p).convert('RGBA')).copy(); c = a[..., :3].astype(int)
    m = (a[..., 3] > 0) & (c[..., 0] - c[..., 1] > 50) & (c[..., 2] - c[..., 1] > 40)
    a[m, :3] = (45, 25, 20)
    Image.fromarray(a).save(p); print(n, int(m.sum()), 'điểm')
