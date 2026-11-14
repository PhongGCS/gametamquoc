"""to_rig.py <norm_name...> : đưa lớp out/norm/<name>.png (khung thân gốc+PAD) vào khung rig Nam 896x1200 → out/rigsrc/<name>.png
Tóc / mũ (hair2_*, helmet_*): ảnh norm có thể cao hơn khung thân (muse_place.py thêm EXTRA hàng phía trên cho lông mũ / búi cao),
khung rig cao thêm PAD_TOP phía trên (make_spec.py dời toạ độ rig tương ứng) → phần nhô cao không bị cắt ở mép ảnh."""
import json, sys, re
from PIL import Image
XF = json.load(open('raw/rig_xf.json')); XN = json.load(open('raw/rig_xf_nunam.json'))
PAD_TOP = 480
PAD_X = 300   # khung rig tóc / mũ rộng thêm mỗi bên (make_spec.py dời toạ độ x)
for n in sys.argv[1:]:
    g = re.search(r'_(nam|nu)_', n).group(1); d = re.search(r'_(down|side|up)$', n).group(1)
    x = (XF if g == 'nam' else XN)[f'{g}_{d}']
    im = Image.open(f'out/norm/{n}.png').convert('RGBA')
    pt = PAD_TOP if n.startswith(('hair2_', 'helmet_')) else 0
    bs = Image.open(f'out/norm/body_{g}_{d}.png').size
    extra = im.height - bs[1]          # hàng thêm phía trên khung thân
    ex = (im.width - bs[0]) // 2       # cột thêm mỗi bên
    px = PAD_X if pt else 0
    r = im.resize((round(im.width * x['s']), round(im.height * x['s'])), Image.LANCZOS)
    cv = Image.new('RGBA', (896 + 2 * px, 1200 + pt), (0, 0, 0, 0)); cv.paste(r, (round(x['tx'] + px - ex * x['s']), round(x['ty'] + pt - extra * x['s'])), r)
    cv.save(f'out/rigsrc/{n}.png')
