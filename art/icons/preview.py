"""art/icons/preview.py — contact sheet icon (100% và 50%) trên nền bảng tối #1E1612, kèm ô giả lập item_slot (viền độ hiếm)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
from make_icons import ITEMS, SKILLS, RARITY, hexrgb  # noqa: E402

H = Path(__file__).parent
BG, WOOD, OUT = (0x1E, 0x16, 0x12), (0x5A, 0x3A, 0x22), (0x2A, 0x1A, 0x12)


def sheet(files, size, cols, scale, slot_col=None, name=""):
    s = round(size * scale)
    cell = s + 28
    rows = (len(files) + cols - 1) // cols
    im = Image.new("RGB", (cols * cell + 8, rows * (cell + 12) + 8), BG)
    d = ImageDraw.Draw(im)
    for i, (label, f, col) in enumerate(files):
        x, y = 8 + (i % cols) * cell, 8 + (i // cols) * (cell + 12)
        if slot_col:  # giả lập item_slot.gd: nền gỗ, viền độ hiếm 2px, icon thụt 6px
            d.rectangle((x, y, x + s + 11, y + s + 11), fill=OUT)
            d.rectangle((x + 2, y + 2, x + s + 9, y + s + 9), fill=WOOD)
            d.rectangle((x + 3, y + 3, x + s + 8, y + s + 8), outline=hexrgb(col), width=2)
            ox = 6
        else:
            ox = 0
        ic = Image.open(f).convert("RGBA")
        if scale != 1:
            ic = ic.resize((s, s), Image.LANCZOS)
        im.paste(ic, (x + ox, y + ox), ic)
        d.text((x, y + s + 13), label[:12], fill=(0xE8, 0xE4, 0xD8))
    im.save(H / "preview" / name)


items = [(k, H / "out/items" / f"icon_{k}.png", RARITY[v[2]]) for k, v in ITEMS.items()]
skills = [(k, H / "out/skills" / f"skill_{k}.png", None) for k in SKILLS]
sheet(items, 64, 8, 1, True, "items_100.png")
sheet(items, 64, 8, 0.5, True, "items_50.png")
sheet(skills, 96, 5, 1, None, "skills_100.png")
sheet(skills, 96, 5, 0.5, None, "skills_50.png")
