"""helm_eyes.py: xoá pixel lớp mũ nằm trên vùng mắt / lông mày của thân (out/norm/helmet_*_{down,side}.png).
Mắt / mày cũ của ảnh sinh hay sót dưới vành mũ; thân đã có mắt riêng đúng chỗ nên xoá là an toàn.
Vùng mắt = điểm rất tối hoặc rất sáng trong nửa trên đầu của thân, cách viền ngoài ≥ 10px, nở 10px (bắt cả nét mi mắt cũ)."""
import glob, re, numpy as np
from PIL import Image
from scipy import ndimage as nd
EYE = {}
def eye_mask(g, d):
    if (g, d) not in EYE:
        B = np.array(Image.open(f'out/norm/body_{g}_{d}.png').convert('RGBA')).astype(int)
        a = B[..., 3] > 0; ys = np.nonzero(a.any(1))[0]; top, bot = ys[0], ys[-1]
        head = np.zeros_like(a); head[top:top + int((bot - top) * 0.32)] = True
        inner = nd.binary_erosion(a, iterations=10) & head
        lum = B[..., :3].mean(-1)
        e = inner & ((lum < 80) | (lum > 225))
        e = nd.binary_opening(e, iterations=1)
        EYE[g, d] = nd.binary_dilation(e, iterations=10)
    return EYE[g, d]
n = 0
for f in sorted(glob.glob('out/norm/helmet_*_down.png') + glob.glob('out/norm/helmet_*_side.png')):
    g, d = re.search(r'_(nam|nu)_p\d_(down|side)\.png$', f).groups()
    A = np.array(Image.open(f).convert('RGBA')); m = eye_mask(g, d) & (A[..., 3] > 0)
    if m.any():
        A[..., 3][m] = 0; n += 1; Image.fromarray(A).save(f)
print('xoá vùng mắt ở', n, 'lớp mũ')

