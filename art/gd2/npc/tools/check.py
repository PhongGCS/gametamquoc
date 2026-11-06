"""Kiểm tra §10 cho sheet NPC (down: idle 4 + talk 4): màu ngoài bảng §6, chiều cao idle, đáy y=119,
IoU Godot vs Python cho mọi frame.  python art/npc/tools/check.py [tên ...]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
A = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(A / "tools"))
from process_sprite import palette_from_style_guide  # noqa: E402
pal = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
G = A / "gd2/npc/godot"
NAMES = "tao_thao lu_thuc dong_trac vien_thieu cong_ton_toan ton_kien quan_y tram_dich".split()
for n in sys.argv[1:] or NAMES:
    code = f"npc_{n}"
    bads = []
    for suf in ("", "@2x"):
        im = np.asarray(Image.open(A / f"gd2/npc/sprites/{code}_down{suf}.png").convert("RGBA"))
        op = im[..., 3] > 0
        bads.append(sum(1 for c in map(tuple, im[op][:, :3]) if c not in pal))
    im = np.asarray(Image.open(A / f"gd2/npc/sprites/{code}_down.png").convert("RGBA"))
    hs, bots = [], []
    for r in range(2):
        for f in range(4):
            c = im[r * 128:(r + 1) * 128, f * 128:(f + 1) * 128, 3] > 0
            ys = np.nonzero(c.any(1))[0]
            bots.append(int(ys.max()))
            hs.append(int(ys.max() - ys.min() + 1))
    ious = []
    for a in ("idle", "talk"):
        for f in range(4):
            g = np.asarray(Image.open(G / f"frames/{code}_down/{a}_{f}.png").convert("RGBA"))[..., 3] > 127
            p = np.asarray(Image.open(G / f"frames_py/{code}_down/{a}_{f}.png").convert("RGBA"))[..., 3] > 127
            ious.append((g & p).sum() / max(1, (g | p).sum()))
    print(f"{code}: ngoài bảng 1x/2x = {bads[0]}/{bads[1]}; cao idle#0 {hs[0]} (idle {min(hs[:4])}–{max(hs[:4])}, "
          f"talk {min(hs[4:])}–{max(hs[4:])}); đáy {sorted(set(bots))}; IoU min {min(ious):.4f}")
for f in ("prop_xe_tu", "prop_xe_tu_anim"):
    for suf in ("", "@2x"):
        im = np.asarray(Image.open(A / f"gd2/npc/sprites/{f}{suf}.png").convert("RGBA"))
        op = im[..., 3] > 0
        print(f"{f}{suf}: {im.shape[1]}x{im.shape[0]}, ngoài bảng {sum(1 for c in map(tuple, im[op][:, :3]) if c not in pal)}")
