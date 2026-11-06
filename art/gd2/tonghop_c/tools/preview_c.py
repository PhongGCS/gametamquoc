import json, os
from PIL import Image, ImageDraw, ImageFont
R='/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc'
C=R+'/client/assets/sprites/'; O=R+'/art/gd2/tonghop_c/'
S=json.load(open(C+'sprites.json'))
FB=R+'/art/ui/fonts/bevietnampro/BeVietnamPro-Bold.ttf'
F=ImageFont.truetype(FB,22); FS=ImageFont.truetype(FB,16); FT=ImageFont.truetype(FB,34)
BG=(74,84,78); CELLBG=(96,108,100); TXT=(240,232,210); DIM=(190,180,160)
Z=2
def frame0(key):
    p=C+key+'.png'
    if not os.path.exists(p): return None,None
    im=Image.open(p).convert('RGBA'); e=S.get(key,{})
    cw,ch=e.get('cell',[im.width,im.height]); pv=e.get('pivot',[cw//2,ch-8])
    r0=e.get('rows',{}).get('idle',[0])[0]
    return im.crop((0,r0*ch,cw,r0*ch+ch)),pv
def hero(d):
    a,pv=frame0(f'hero_chien_nam_p1_{d}'); h,_=frame0(f'hair_chien_nam_{d}')
    a.alpha_composite(h); return a,pv
def row(label, key, dirs=('down','up','side'), with_hero=True):
    items=[]
    if with_hero: items.append(('hero P1',)+hero('down'))
    for d in dirs:
        k=f'{key}_{d}' if d else key
        im,pv=frame0(k); items.append((d or key, im, pv))
    # baseline: max pivot y, height below pivot
    up=max((pv[1] for _,im,pv in items if im),default=120); dn=max((im.height-pv[1] for _,im,pv in items if im),default=8)
    H=(up+dn)*Z+30; W=sum(((im.width if im else 128)*Z+8) for _,im,_ in items)+260
    c=Image.new('RGBA',(W,H),BG); dr=ImageDraw.Draw(c)
    dr.text((10,H//2-24),label,font=F,fill=TXT)
    x=260
    for name,im,pv in items:
        w=(im.width if im else 128)*Z
        dr.rectangle((x,4,x+w-1,H-27),fill=CELLBG)
        if im:
            big=im.resize((im.width*Z,im.height*Z),Image.NEAREST)
            c.alpha_composite(big,(x,4+(up-pv[1])*Z))
            dr.line((x,4+up*Z,x+w-1,4+up*Z),fill=(140,150,140))
        else: dr.text((x+10,H//2),'CHƯA CÓ',font=F,fill=(255,120,100))
        dr.text((x+4,H-24),name,font=FS,fill=DIM); x+=w+8
    return c
def npcrow(keys):
    ims=[]
    for k in keys:
        im,pv=frame0(k)
        if im is None: continue
        ims.append((k,im.resize((im.width*Z,im.height*Z),Image.NEAREST)))
    H=max(i.height for _,i in ims)+30; W=sum(i.width+12 for _,i in ims)+20
    c=Image.new('RGBA',(W,H),BG); dr=ImageDraw.Draw(c); x=10
    for k,i in ims:
        dr.rectangle((x,4,x+i.width-1,4+H-34),fill=CELLBG); c.alpha_composite(i,(x,4+H-34-i.height))
        dr.text((x+2,H-24),k.replace('_down',''),font=FS,fill=DIM); x+=i.width+12
    return c
def biomes(paths):
    t=360; c=Image.new('RGBA',(len(paths)*(t+12)+10,t+34),BG); dr=ImageDraw.Draw(c)
    for i,p in enumerate(paths):
        im=Image.open(p).convert('RGBA').resize((t,t),Image.LANCZOS); x=10+i*(t+12)
        c.alpha_composite(im,(x,4)); dr.text((x+2,t+8),os.path.basename(p)[8:-10],font=FS,fill=DIM)
    return c
def title(t):
    c=Image.new('RGBA',(1600,54),BG); ImageDraw.Draw(c).text((10,8),t,font=FT,fill=TXT); return c
def build(out, head, mons, npcs=None, bio=None, note=None):
    parts=[title(head)]
    for lab,key in mons: parts.append(row(lab,key))
    if npcs: parts+= [title('NPC (idle#0, 2x)'), npcrow(npcs)]
    if bio: parts+= [title('Mẫu biome (preview map, thu nhỏ)'), biomes(bio)]
    if note: parts.append(title(note))
    W=max(p.width for p in parts); H=sum(p.height for p in parts)
    c=Image.new('RGBA',(W,H),BG); y=0
    for p in parts: c.alpha_composite(p,(0,y)); y+=p.height
    c.convert('RGB').save(O+out,optimize=True); print(out,c.size)
m=lambda *n:[(x.replace('_',' '),('boss_' if x.startswith('boss') else 'mon_')+x.replace('boss_','')) for x in n]
def maps(paths, W=1600):
    parts=[]
    for p in paths:
        im=Image.open(p).convert('RGBA'); s=min(1,W/im.width); im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS); parts.append(im)
    c=Image.new('RGBA',(max(i.width for i in parts),sum(i.height+8 for i in parts)),BG); y=0
    for i in parts: c.alpha_composite(i,(0,y)); y+=i.height+8
    return c
def build2(out, head, mons, npcs, mapp, icons):
    parts=[title(head)]+[row(l,k) for l,k in mons]
    parts+=[title('NPC (idle#0, 2x)'), npcrow(npcs), title('Icon + fx (2x)'), npcrow(icons), title('Map (ảnh duyệt nhánh map)'), maps(mapp)]
    W=max(p.width for p in parts); H=sum(p.height for p in parts)
    c=Image.new('RGBA',(W,H),BG); y=0
    for p in parts: c.alpha_composite(p,(0,y)); y+=p.height
    c.convert('RGB').save(O+out,optimize=True); print(out,c.size)
G=R+'/art/gd2/'
def pick(b):
    import glob; f=sorted(glob.glob(G+b+'/preview_map_*50pct.png')) or sorted(glob.glob(G+b+'/preview_map_*.png')); return f[:1]
build2('preview_vung6.png','Vùng 6 Kinh Châu – Xích Bích — quái + tinh anh + boss 3 hướng idle#0 (2x), cạnh hero P1',
      m('thanh_chau_binh','thuy_quan_kinh_chau','ha_hau_don','ho_bao_ky','thiet_lien_binh','hua_chu','cung_thu_chien_thuyen','giao_long','hoa_thuyen_cam_tu','boss_tao_thao'),
      ['npc_gia_cat_luong_down','npc_trieu_van_down','npc_tu_thu_down','npc_dong_tu_long_trung_down','npc_bang_thong_down','prop_that_tinh_dan'], pick('map_v6')+pick('map_v6b'),
      ['icon_mui_ten_tao','fx_mon_thuy_long_cot','fx_mon_hoa_thuyen_no'])
build2('preview_vung7.png','Vùng 7 Ích Châu – Hán Trung — quái + tinh anh + boss 3 hướng idle#0 (2x), cạnh hero P1',
      m('ich_chau_binh','no_thu_lac_thanh','truong_nhiem','bao_den_ba_thuc','tran_gam_thuc_son','nguy_binh_han_trung','phuc_binh_dinh_quan','ha_hau_uyen','ho_ve_quan','boss_tao_thao_han_trung'),
      ['npc_hoang_trung_down','npc_phap_chinh_down','npc_su_gia_luu_chuong_down'], pick('map_v7')+pick('map_v7b'),
      ['icon_da_tran_gam','ui_title_anh_hung_tam_quoc'])
