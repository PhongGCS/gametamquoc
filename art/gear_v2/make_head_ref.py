import sys
from PIL import Image
# make_head_ref.py out.png g  -> 1024x1536, 3 cột (down/side/up) × 4 hàng, đầu trọc (55% trên của thân)
out, g = sys.argv[1:]
W, H, C, R = 1024, 1536, 3, 4; cw, ch = W // C, H // R
cv = Image.new('RGB', (W, H), (255, 0, 255))
for c, d in enumerate(['down', 'side', 'up']):
    im = Image.open(f'out/body2_{g}_{d}.png').convert('RGBA')
    im = im.crop((0, 0, im.width, int(im.height * 0.55)))
    s = min((cw - 40) / im.width, (ch - 40) / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    for r in range(R):
        cv.paste(im, (c * cw + (cw - im.width) // 2, r * ch + (ch - im.height) // 2), im)
cv.save(out)
