import json, glob, os, hashlib, sys
R='/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc'
C=R+'/client/assets/sprites'
p=C+'/sprites.json'
s=json.load(open(p)); n0=len(s)
src={}
for f in sorted(glob.glob(R+'/art/gd2/*/sprites_entries.json')):
    b=f.split('/')[-2]; e=json.load(open(f))
    for k,v in e.items():
        if k in src and src[k][1]!=v: print('XUNG ĐỘT mục',k,src[k][0],b)
        src[k]=(b,v)
upd=sum(1 for k,(b,v) in src.items() if k in s and s[k]!=v); new=sum(1 for k in src if k not in s)
for k,(b,v) in src.items(): s[k]=v
open(p,'w').write('{\n' + ',\n'.join(f'  {json.dumps(k,ensure_ascii=False)}: {json.dumps(v,ensure_ascii=False)}' for k,v in s.items()) + '\n}\n')
print(f'sprites.json {n0} -> {len(s)} (mới {new}, cập nhật {upd}, từ nhánh {len(src)})')
miss=[k for k in s if not (os.path.exists(f'{C}/{k}.png') or os.path.exists(f'{C}/{k}_down.png'))]
print('key thiếu file:',miss)
pngs=[f[:-4] for f in os.listdir(C) if f.endswith('.png')]
orph=[f for f in pngs if f not in s and not any(f==k+'_'+d for k in s for d in ('down','up','side')) and not (f.endswith('_anim') and f[:-5] in s)]
print('file thiếu mục:',sorted(orph))
# kiểm bắt buộc
for k,(b,v) in src.items():
    if b in('quai_v1v2','quai_v3','quai_v3b','quai_v1b','boss') and v.get('cell')==[160,128]: pass
for k in ['fx_mon_mui_ten','fx_mon_no','fx_mon_phi_tieu','fx_mon_set']:
    v=s.get(k); print(k, 'OK' if v and 'cell' in v and 'frames' in v else 'THIẾU', v and v.get('cell'), v and v.get('frames'))
for k,v in s.items():
    if k.startswith(('mon_','boss_')) and k.endswith('_down') and k in src:
        r=v.get('rows',{}); print(' ',k,v.get('cell'),'skill' if 'skill' in r else ('-' if r else 'norows'))
