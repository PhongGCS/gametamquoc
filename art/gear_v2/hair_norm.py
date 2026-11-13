"""hair_norm.py: out/hair/hair2_<g>_<v>_<style>_<dir>.png (ô 341x384 của lưới make_head_ref) → out/norm/ cùng khung thân + PAD 80."""
import glob, os, re
from PIL import Image
PAD, cw, ch = 80, 1024 // 3, 1536 // 4
TOP = 60  # extract_hair2.py: ô xuất ra cao thêm TOP px phía trên
for f in sorted(glob.glob('out/hair/hair2_*.png')):
    n = os.path.basename(f)[:-4]
    g = re.match(r'hair2_(nam|nu)_', n).group(1); d = re.search(r'_(down|side|up)$', n).group(1)
    sp = Image.open(f'out/body2_{g}_{d}.png'); w, h = sp.width, int(sp.height * 0.55)
    s = min((cw - 40) / w, (ch - 40) / h); iw, ih = int(w * s), int(h * s)
    ox, oy = (cw - iw) // 2, (ch - ih) // 2
    im = Image.open(f).convert('RGBA')
    big = im.resize((round(cw / s), round((ch + TOP) / s)), Image.LANCZOS)
    cv = Image.new('RGBA', (sp.width + 2 * PAD, sp.height + 2 * PAD), (0, 0, 0, 0))
    
    tx, ty = round(PAD - ox / s), round(PAD - (oy + TOP) / s)
    tmp = Image.new('RGBA', cv.size, (0, 0, 0, 0)); tmp.paste(big, (tx, ty), big); cv = tmp
    cv.save(f'out/norm/{n}.png')
print('ok')
