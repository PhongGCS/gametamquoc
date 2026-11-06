"""Vẽ đa giác rig lên ảnh gốc (xanh=đầu, vàng=tay, đỏ=đường cắt khuỷu, lục=over, lam nhạt=fill) -> work/ov_<tên>.png (½ cỡ)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H / "specs"))
from params import P
for n in sys.argv[1:] or P:
    p = P[n]
    im = Image.new("RGBA", Image.open(H / f"work/rgba/npc_{n}_v1.png").size, (255, 255, 255, 255))
    im.alpha_composite(Image.open(H / f"work/rgba/npc_{n}_v1.png").convert("RGBA"))
    d = ImageDraw.Draw(im)
    for k, c in (("neck_fill", (0, 200, 255)), ("shoulder_fill", (0, 200, 255))):
        d.polygon(p[k], outline=c + (255,), width=2)
    d.polygon(p["head"], outline=(0, 0, 255, 255), width=4)
    d.polygon(p["arm"], outline=(230, 180, 0, 255), width=4)
    for o in p.get("over", []):
        d.polygon(o, outline=(0, 170, 0, 255), width=4)
    d.line(p["cut"], fill=(255, 0, 0, 255), width=4)
    for k, c in (("elbow", (160, 0, 200)), ("shoulder", (0, 200, 0)), ("neck", (255, 0, 255))):
        x, y = p[k]; d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=c + (255,))
    x = p["feet_x"]; y = p["bottom"]; d.line([(x, y - 40), (x, y)], fill=(255, 0, 0, 255), width=4)
    im = im.convert("RGB"); im = im.resize((im.width // 2, im.height // 2))
    im.save(H / f"work/ov_{n}.png")
