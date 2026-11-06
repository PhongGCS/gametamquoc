"""P4|P5|P6 1x phóng ×4 nearest, từng loại cạnh nhau -> work/zoom_1x.png"""
from pathlib import Path
from PIL import Image
G=Path(__file__).resolve().parents[2].parent
out=Image.new('RGB',(6*3*(32*4+8),112*4),(125,179,90))
x=0
for t in ['dao','thuong','quat','truong','cung','no']:
    for p in (4,5,6):
        d=G/('A/sprites' if p==4 else 'P56/weapon/sprites')
        im=Image.open(d/f'weapon_{t}_p{p}.png').convert('RGBA').resize((128,448),Image.NEAREST)
        out.paste(im,(x,0),im); x+=136
    x+=0
out.save(G/'P56/weapon/work/zoom_1x.png')
