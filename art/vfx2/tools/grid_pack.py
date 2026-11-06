"""Xếp lại sheet fx 1 hàng thành lưới để mỗi chiều ≤ 4096 px (GPU điện thoại / WebGL không nhận ảnh lớn hơn → vẽ ra ô đen).
Client (sprite_sheet.gd fx_info/draw_fx) đọc lưới: số cột = rộng ảnh / cell.x, frame f ở (f % cols, f / cols).
Dùng: uv run -q --python 3.12 --with pillow python art/vfx2/tools/grid_pack.py   (sửa tại chỗ mọi fx_*.png quá cỡ trong client/assets/sprites)"""
import json, os, glob
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
C = os.path.join(R, "client/assets/sprites/")
S = json.load(open(C + "sprites.json"))
MAX = 4096
for p in sorted(glob.glob(C + "fx_*.png")):
    k = os.path.basename(p)[:-4]
    im = Image.open(p)
    if im.width <= MAX and im.height <= MAX:
        continue
    e = S.get(k)
    assert e and "cell" in e and "frames" in e, k
    cw, ch = e["cell"]; n = e["frames"]
    assert im.height == ch and im.width == cw * n, (k, im.size)  # chỉ xếp sheet 1 hàng
    cols = MAX // cw; rows = -(-n // cols)
    out = Image.new("RGBA", (cols * cw, rows * ch), (0, 0, 0, 0))
    for f in range(n):
        out.paste(im.crop((f * cw, 0, f * cw + cw, ch)), ((f % cols) * cw, (f // cols) * ch))
    assert out.height <= MAX
    out.save(p, optimize=True)
    print(k, im.size, "->", out.size, f"{cols}x{rows}")
