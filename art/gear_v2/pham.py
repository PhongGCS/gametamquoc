"""pham.py ref g -> raw/pham/ref7_<g>.png : 1024x1536, 7 hàng × 3 hướng, mọi hàng là thân gốc.
pham.py split g cls p -> tách 6 món hàng 2–7 của raw/pham/<cls>_<g>_p<p>.png thành out/pham/<slot>_<cls>_<g>_p<p>.png;
                        hàng 1 (đủ bộ) lưu out/pham/full_<cls>_<g>_p<p>.png"""
import sys, subprocess
from PIL import Image
W, H, R = 1024, 1536, 7; RH = H // R
SLOTS = ['helmet', 'armor', 'pants', 'boots', 'gloves', 'belt']
cmd, g, *rest = sys.argv[1:]
ref = f'raw/pham/ref7_{g}.png'
if cmd == 'ref':
    im = Image.open(f'raw/body2_{g}.png').convert('RGB'); s = min(W / im.width, RH / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    cv = Image.new('RGB', (W, H), (255, 0, 255))
    for r in range(R): cv.paste(im, ((W - im.width) // 2, r * RH + (RH - im.height) // 2))
    cv.save(ref)
else:
    cls, p = rest; name = f'{cls}_{g}_p{p}'
    out = Image.open(f'raw/pham/{name}.png').convert('RGB').resize((W, H)); base = Image.open(ref).convert('RGB')
    out.crop((0, 0, W, RH)).save(f'out/pham/full_{name}.png')
    for i, s in enumerate(SLOTS, 1):
        box = (0, i * RH, W, (i + 1) * RH)
        b, o = f'raw/pham/_b_{name}.png', f'raw/pham/_o_{s}_{name}.png'
        base.crop(box).save(b); out.crop(box).save(o)
        subprocess.run(['python', 'extract_slot.py', b, o, f'out/pham/{s}_{name}.png'], check=True, capture_output=True)
    print('split ok', name)
