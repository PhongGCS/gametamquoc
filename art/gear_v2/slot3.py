"""slot3.py ref g tier  -> raw/slot3/ref_<g>_t<tier>.png (1024x1536, 4 hàng × 3 cột):
   hàng 0 = bộ đồ đầy đủ (mẫu thiết kế), hàng 1–3 = thân gốc (mỗi hàng sẽ mặc 1 món).
slot3.py split g tier s1 s2 s3 -> cắt ảnh kết quả & ảnh mẫu theo hàng, tách lớp từng món bằng extract_slot.py."""
import sys, subprocess
from PIL import Image
W, H, R = 1024, 1536, 4; RH = H // R
def strip(src):  # ảnh 1536x1024 (3 ô) -> dải 1024x384
    im = Image.open(src).convert('RGB'); s = min(W / im.width, RH / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    cv = Image.new('RGB', (W, RH), (255, 0, 255)); cv.paste(im, ((W - im.width) // 2, (RH - im.height) // 2)); return cv
cmd, g, t, *slots = sys.argv[1:]
ref = f'raw/slot3/ref_{g}_t{t}.png'
if cmd == 'ref':
    cv = Image.new('RGB', (W, H), (255, 0, 255))
    cv.paste(strip(f'raw/full_chien_{g}_t{t}.png'), (0, 0))
    for r in range(1, R): cv.paste(strip(f'raw/body2_{g}.png'), (0, r * RH))
    cv.save(ref)
else:
    out = Image.open(f'raw/slot3/out_{g}_t{t}_{"_".join(slots)}.png').convert('RGB').resize((W, H))
    base = Image.open(ref).convert('RGB')
    for i, s in enumerate(slots, 1):
        box = (0, i * RH, W, (i + 1) * RH)
        b, o = f'raw/slot3/_b.png', f'raw/slot3/_o_{s}_{g}_{t}.png'
        base.crop(box).save(b); out.crop(box).save(o)
        subprocess.run(['python', 'extract_slot.py', b, o, f'out/slot3/{s}_chien_{g}_t{t}.png'], check=True)
