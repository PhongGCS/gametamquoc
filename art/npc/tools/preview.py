"""Ảnh duyệt NPC @2x: mỗi cột 1 NPC, hàng: idle#0, talk#0–3; nền đá nhạt, nhãn tiếng Việt (Arial).
  python art/npc/tools/preview.py <out.png>"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
A = Path(__file__).resolve().parents[2]
NPC = [("luu_bi", "Lưu Bị"), ("truong_phi", "Trương Phi"), ("quan_vu", "Quan Vũ"), ("tap_hoa", "Lão Trương"),
       ("tho_ren", "Thợ rèn Mã"), ("ma_phu", "Mã phu Tô Song"), ("thu_kho", "Thủ kho Lý"),
       ("thuong_nhan", "Thương nhân Chân"), ("bang_hoi", "Quan bang hội")]
ROWS = [(0, 0, "idle"), (1, 0, "talk 0"), (1, 1, "talk 1"), (1, 2, "talk 2"), (1, 3, "talk 3")]
X0, Y0, X1, Y1 = 18, 20, 238, 250
CW, CH, LW, TH = X1 - X0, Y1 - Y0, 90, 40
font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 22)
out = Image.new("RGBA", (LW + CW * len(NPC), CH * len(ROWS) + TH), (236, 226, 196, 255))
d = ImageDraw.Draw(out)
for r, (row, f, lab) in enumerate(ROWS):
    d.text((8, r * CH + CH // 2 - 12), lab, font=font, fill=(60, 40, 30, 255))
for c, (n, name) in enumerate(NPC):
    s = Image.open(A / f"npc/sprites/npc_{n}_down@2x.png").convert("RGBA")
    for r, (row, f, _) in enumerate(ROWS):
        bg = Image.new("RGBA", (CW, CH), (200, 192, 176, 255) if (r + c) % 2 else (212, 205, 190, 255))
        bg.alpha_composite(s.crop((f * 256 + X0, row * 256 + Y0, f * 256 + X1, row * 256 + Y1)))
        out.alpha_composite(bg, (LW + c * CW, r * CH))
    w = d.textlength(name, font=font)
    d.text((LW + c * CW + (CW - w) / 2, CH * len(ROWS) + 8), name, font=font, fill=(40, 30, 20, 255))
out.convert("RGB").save(sys.argv[1])
