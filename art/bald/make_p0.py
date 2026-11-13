# P0 "áo lót": từ sheet P1 (cùng rig) đổi vải sang vải mộc trắng ngà; da/tóc/nét viền giữ nguyên.
# Đầu trọc (2026-11-13): vùng dưới lớp tóc hair_<hero>_<dir> (mặt + sọ) không nhuộm.
# Dùng: uv run --with pillow --with numpy python art/bald/make_p0.py  (ghi thẳng client/assets/sprites)
import sys, numpy as np
from PIL import Image
S='/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/client/assets/sprites/'
LO=np.array([122,96,66.]); HI=np.array([250,240,212.])  # dải vải mộc (ấm)
def ld(n): return np.array(Image.open(S+n+'.png').convert('RGBA')).astype(float)
STRETCH={}
def p0(h,d,layer=''):
    a=ld(f'hero_{h}_p1{layer}_{d}')
    base=ld(f'hero_{h}_{d}')
    rgb=a[...,:3]; al=a[...,3]
    mx=rgb.max(-1); mn=rgb.min(-1); V=mx/255; Sat=(mx-mn)/np.maximum(mx,1)
    L=(0.3*rgb[...,0]+0.59*rgb[...,1]+0.11*rgb[...,2])/255
    same=(np.abs(rgb-base[...,:3]).sum(-1)<12)&(base[...,3]>200)
    r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
    skin=same  # đầu trọc / tay: trùng từng điểm với sheet tham chiếu hero_<h>_<dir> (= sheet P1 mới, cùng đầu trọc) → giữ màu
    cloth=(al>20)&(V>0.22)&~skin
    # tóc đen / nét viền tối giữ nguyên
    cloth&=~((V<0.32)&(Sat<0.6))
    cloth&=~(ld(f'hair_{h}_{d}')[...,3]>0)  # đầu (mặt + sọ trọc) giữ màu da
    # giãn sáng theo từng sheet (vải P1 chiến/cung tối hơn mưu) → mọi hệ cùng độ trắng ngà
    if layer=='' or (h,d) not in STRETCH:
        STRETCH[(h,d)]=np.percentile(L[cloth],[4,96]) if cloth.any() else (0.18,0.8)
    lo,hi=STRETCH[(h,d)]
    t=np.clip((L-lo)/max(hi-lo,1e-3),0,1)[...,None]**0.55
    new=LO+(HI-LO)*t
    out=a.copy(); out[...,:3]=np.where(cloth[...,None],new,rgb)
    return Image.fromarray(out.astype(np.uint8))
if __name__=='__main__':
    hs=['chien_nam','chien_nu','muu_nam','muu_nu','cung_nam','cung_nu']
    for h in hs:
        for d in ['down','side','up']:
            p0(h,d).save(S+f'hero_{h}_p0_{d}.png')
            p0(h,d,'_fg').save(S+f'hero_{h}_p0_fg_{d}.png')
