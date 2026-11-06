"""ghép ảnh trên nền magenta; --gap N, --pad43 = đệm thành khung 4:3"""
import sys
from PIL import Image
a=sys.argv[1:]; gap=20; pad=False
if '--gap' in a: i=a.index('--gap'); gap=int(a[i+1]); del a[i:i+2]
if '--pad43' in a: a.remove('--pad43'); pad=True
out,files=a[0],a[1:]
ims=[Image.open(f).convert('RGBA') for f in files]
H=max(i.height for i in ims); W=sum(i.width for i in ims)+gap*(len(ims)-1)
c=Image.new('RGBA',(W,H),(255,0,255,255)); x=0
for i in ims: c.alpha_composite(i,(x,(H-i.height)//2)); x+=i.width+gap
if pad:
    H2=max(int(W*3/4),H)+120; W2=max(int(H2*4/3),W+160)
    d=Image.new('RGBA',(W2,H2),(255,0,255,255)); d.alpha_composite(c,((W2-W)//2,(H2-H)//2)); c=d
c.convert('RGB').save(out); print(out,c.size)
