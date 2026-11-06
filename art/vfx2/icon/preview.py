"""preview.png: mỗi hàng = 1 icon: cũ 2× | mới 2× | mới 48 px | mới 48 px trên nền tối."""
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent
IDS = ["c_1", "c_2", "c_3", "c_4", "m_basic", "m_1", "m_2", "m_3", "m_4", "k_basic", "k_1", "k_2", "k_3", "k_4"]
cols = 7; cw, ch = 470, 220
sheet = Image.new("RGBA", (cols * 0 + 2 * cw, ((len(IDS) + 1) // 2) * ch), (34, 26, 22, 255))
d = ImageDraw.Draw(sheet)
for i, sid in enumerate(IDS):
    x, y = (i % 2) * cw + 10, (i // 2) * ch + 10
    old = Image.open(H / "old" / f"skill_{sid}.png").convert("RGBA").resize((192, 192), Image.NEAREST)
    new = Image.open(H / "out" / f"skill_{sid}.png").convert("RGBA")
    sheet.alpha_composite(old, (x, y)); sheet.alpha_composite(new.resize((192, 192), Image.NEAREST), (x + 200, y))
    sheet.alpha_composite(new.resize((48, 48), Image.LANCZOS), (x + 400, y + 20))
    d.text((x, y + 196), f"{sid}  old | new 2x | 48px", fill=(240, 230, 210, 255))
sheet.save(H / "preview.png")
