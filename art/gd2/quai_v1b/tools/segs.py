import sys, numpy as np
from PIL import Image
for n in sys.argv[1:]:
    a = np.asarray(Image.open(f'work/rgba/{n}.png'))[..., 3] > 127
    ys, xs = np.nonzero(a); t, b = ys.min(), ys.max(); h = b - t
    out = [n, f'top {t} bot {b}']
    for fr in (0.45, 0.55, 0.62, 0.68, 0.74, 0.80, 0.88, 0.95):
        y = int(t + fr * h); row = a[y]
        d = np.diff(np.r_[0, row.astype(int), 0]); s = np.nonzero(d == 1)[0]; e = np.nonzero(d == -1)[0]
        out.append(f'y{y}:' + ','.join(f'{p}-{q}' for p, q in zip(s, e) if q - p > 3))
    print(' | '.join(out))
