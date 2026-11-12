import sys, numpy as np
from PIL import Image
src, ref, out = sys.argv[1:4]; wood = len(sys.argv) > 4
v = np.asarray(Image.open(src).convert('RGBA')).astype(float)
r = np.asarray(Image.open(ref).convert('RGBA')).astype(float)
def cls(a):
    op = a[...,3] > 200; R,G,B = a[...,0],a[...,1],a[...,2]
    lum = (R+G+B)/3; sat = a[...,:3].max(-1)-a[...,:3].min(-1)
    stone = op & (sat < 40) & (lum > 60)
    walk = op & (R - B > 40) & (lum > 90)
    return stone, walk
vs, vw = cls(v); rs, rw = cls(r)
lv = v[...,:3].mean(-1); vs = (v[...,3] > 200) & ~vw & (lv > 50)
if wood:
    lr = r[...,:3].mean(-1); rs = (r[...,3] > 200) & (r[...,0]-r[...,2] > 30) & (lr > 50) & (lr < 110)
o = v.copy()
for vm, rm in ((vs, rs), (vw, rw)):
    if rm.sum() < 50: continue
    ratio = r[rm][:, :3].mean(0) / np.maximum(v[vm][:, :3].mean(0), 1)
    o[vm, :3] = np.clip(v[vm][:, :3] * ratio, 0, 255)
Image.fromarray(o.astype(np.uint8)).save(out)
print(out, rs.sum(), rw.sum())
