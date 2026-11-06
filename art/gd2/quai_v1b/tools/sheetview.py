"""sheetview <dir> <code> : ghép 3 sheet (down/up/side) 1x phóng 2x trên nền xanh -> work/sv_<code>.png"""
import sys
from PIL import Image
d, code = sys.argv[1], sys.argv[2]
ims = [Image.open(f"{d}/{code}_{k}.png") for k in ("down", "up", "side")]
W = max(i.width for i in ims); H = sum(i.height for i in ims)
c = Image.new("RGBA", (W, H), (125, 179, 90, 255)); y = 0
for i in ims: c.alpha_composite(i, (0, y)); y += i.height
c.resize((W * 3 // 2, H * 3 // 2), Image.NEAREST).save(f"work/sv_{code}.png")
