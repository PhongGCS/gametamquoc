import sys
from PIL import Image
# make_ref.py out.png a.png b.png c.png  -> 1536x1024 lưới 1 hàng 3 ô, nền magenta
out, *srcs = sys.argv[1:]
W, H = 1536, 1024; cw = W // len(srcs)
canvas = Image.new('RGB', (W, H), (255, 0, 255))
for i, s in enumerate(srcs):
    im = Image.open(s).convert('RGBA')
    sc = min((cw - 60) / im.width, (H - 120) / im.height)
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    canvas.paste(im, (i * cw + (cw - im.width) // 2, (H - im.height) // 2), im)
canvas.save(out)
print(out, [Image.open(s).size for s in srcs])
