"""hair_despeck.py: bỏ mảnh vụn trong out/norm/hair2_*.png — mảnh nhỏ (<600px) nằm rời phần tóc chính (cách >8px).
Mảnh lớn rời (bím tóc, đuôi tóc dài) giữ nguyên."""
import glob, re, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
n = 0
# dùng: hair_despeck.py [mẫu glob] [khoảng cách px]  (mặc định tóc, 8px; mũ: 'out/norm/helmet_*.png' 3)
PAT = sys.argv[1] if len(sys.argv) > 1 else 'out/norm/hair2_*.png'
GAP = int(sys.argv[2]) if len(sys.argv) > 2 else 8
ONBODY = 'helmet' in PAT
for f in sorted(glob.glob(PAT)):
    A = np.array(Image.open(f).convert('RGBA')); a = A[..., 3] > 0
    lab, k = nd.label(a, structure=np.ones((3, 3)))
    if k < 2:
        continue
    sz = nd.sum(a, lab, range(1, k + 1)); big = int(np.argmax(sz)) + 1
    near = nd.binary_dilation(lab == big, iterations=GAP)
    for i in range(1, k + 1):
        comp = lab == i
        if ONBODY:  # mũ: chỉ bỏ mảnh nằm đè lên thân (mắt / mày sót trên mặt), giữ chi tiết trang trí lơ lửng
            g, d = re.search(r'_(nam|nu)_p\d_(down|side|up)\.png$', f).groups()
            body = np.array(Image.open(f'out/norm/body_{g}_{d}.png').convert('RGBA'))[..., 3] > 0
            if (body & comp).sum() < 0.8 * comp.sum():
                continue
        if i != big and sz[i - 1] < 600 and not (near & comp).any():
            A[..., 3][lab == i] = 0; n += 1
    Image.fromarray(A).save(f)
print('bỏ', n, 'mảnh vụn')

# mũ: mắt / mày sót dính vào mũ qua nét viền mảnh → mở (cắt nét mảnh) rồi bỏ mảnh nhỏ nằm trên thân
if ONBODY:
    m2 = 0
    for f in sorted(glob.glob(PAT)):
        A = np.array(Image.open(f).convert('RGBA')); a = A[..., 3] > 0
        g, d = re.search(r'_(nam|nu)_p\d_(down|side|up)\.png$', f).groups()
        body = np.array(Image.open(f'out/norm/body_{g}_{d}.png').convert('RGBA'))[..., 3] > 0
        o = nd.binary_opening(a, iterations=2)
        lab, k = nd.label(o, structure=np.ones((3, 3)))
        if k < 2:
            continue
        sz = nd.sum(o, lab, range(1, k + 1)); big = int(np.argmax(sz)) + 1
        for i in range(1, k + 1):
            comp = lab == i
            if i != big and sz[i - 1] < 600 and (body & comp).sum() >= 0.8 * comp.sum():
                kill = nd.binary_dilation(comp, iterations=3) & a & ~nd.binary_dilation(lab == big, iterations=1)
                A[..., 3][kill] = 0; m2 += 1
        Image.fromarray(A).save(f)
    print('mũ: bỏ thêm', m2, 'mảnh dính nét mảnh')

# lớp tóc gần như rỗng (< 600px, vd tóc gáy nhìn từ trước): chỉ còn mảnh vụn → xoá trắng
if not ONBODY:
    for f in sorted(glob.glob(PAT)):
        A = np.array(Image.open(f).convert('RGBA'))
        if 0 < (A[..., 3] > 0).sum() < 600:
            A[..., 3] = 0; Image.fromarray(A).save(f); print('xoá trắng', f)
