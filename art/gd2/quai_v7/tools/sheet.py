"""sheet.py out.png img... : ghép ảnh xem nhanh (cao 400)"""
import sys
from PIL import Image
ims=[Image.open(p).convert("RGB") for p in sys.argv[2:]]
ims=[i.resize((int(i.width*400/i.height),400)) for i in ims]
W=Image.new("RGB",(sum(i.width for i in ims),400),"white");x=0
for i in ims: W.paste(i,(x,0)); x+=i.width
W.save(sys.argv[1])
