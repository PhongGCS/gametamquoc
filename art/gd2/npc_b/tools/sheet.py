"""Ghép sheet @2x của nhiều NPC lên nền cỏ (soi lỗi) -> work/sheet_<nhãn>.png. Dùng: sheet.py nhãn tên..."""
import sys
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parents[1]
lab, ns = sys.argv[1], sys.argv[2:]
ims = [Image.open(H / f"sprites/npc_{n}_down@2x.png") for n in ns]
W = Image.new("RGBA", (1024, 512 * len(ims)), (125, 179, 90, 255))
for i, im in enumerate(ims):
    W.alpha_composite(im, (0, 512 * i))
W.convert("RGB").save(H / f"work/sheet_{lab}.png")
