"""gridimg.py out.png img... [--crop x0,y0,x1,y1] : ghép ảnh có lưới toạ độ 50 px (xem)"""
import sys
from PIL import Image, ImageDraw
args=sys.argv[1:]; out=args.pop(0); crop=None
if '--crop' in args:
    i=args.index('--crop'); crop=tuple(int(v) for v in args[i+1].split(',')); del args[i:i+2]
ims=[]
for f in args:
    a=Image.open(f).convert('RGBA')
    if crop: a=a.crop(crop)
    im=Image.new('RGBA',a.size,(255,255,255,255)); im.alpha_composite(a); d=ImageDraw.Draw(im)
    ox,oy=(crop[0],crop[1]) if crop else (0,0)
    for x in range(0,im.width+ox,50):
        if x<ox: continue
        d.line([(x-ox,0),(x-ox,im.height)],fill=(0,160,255) if x%100==0 else (190,225,255),width=1)
        if x%100==0: d.text((x-ox+2,2),str(x),fill=(0,0,255))
    for y in range(0,im.height+oy,50):
        if y<oy: continue
        d.line([(0,y-oy),(im.width,y-oy)],fill=(0,160,255) if y%100==0 else (190,225,255),width=1)
        if y%100==0: d.text((2,y-oy+2),str(y),fill=(0,0,255))
    ims.append(im)
W=Image.new('RGB',(sum(i.width for i in ims),max(i.height for i in ims)),'white'); x=0
for i in ims: W.paste(i,(x,0)); x+=i.width
W.save(out)
