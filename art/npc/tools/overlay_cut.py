"""Vẽ đường cắt khuỷu lên ảnh lưới để duyệt: bắp tay (vàng), cẳng tay (đỏ), đầu khuỷu tô bù (xanh), khuỷu (chấm).
  python art/npc/tools/overlay_cut.py <out.png> [tên ...]"""
import importlib.util
import sys
from pathlib import Path

from PIL import Image, ImageDraw

A = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(A / "rig/specs"))
from npc_common import split_arm  # noqa: E402

NAMES = "luu_bi truong_phi quan_vu tap_hoa tho_ren ma_phu thu_kho thuong_nhan bang_hoi".split()


def load(n):
    sp = importlib.util.spec_from_file_location("s", A / f"rig/specs/npc_{n}.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


names = sys.argv[2:] or NAMES
tiles = []
for n in names:
    m = load(n)
    D = m.DIRS["down"]
    arm = next(p for p in D["parts"] if p["name"] == "arm")
    fore = next(p for p in D["parts"] if p["name"] == "forearm")
    cap = fore["fills"][0]["poly"]
    el = D["bones"]["forearm"][1]
    sh = D["bones"]["arm"][1]
    im = Image.open(A / f"npc/work/grid_npc_{n}_v1.png").convert("RGBA")
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.polygon(arm["poly"], outline=(255, 220, 0, 255), width=3)
    d.polygon(fore["poly"], fill=(255, 0, 0, 50), outline=(255, 0, 0, 255), width=2)
    d.polygon(cap, fill=(0, 80, 255, 90))
    for p, c in ((el, (255, 0, 255, 255)), (sh, (0, 200, 0, 255))):
        d.ellipse([p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6], fill=c)
    im.alpha_composite(ov)
    t = im.crop((520, 540, 840, 960))
    ImageDraw.Draw(t).text((4, 4), n, fill=(0, 0, 0, 255))
    tiles.append(t)
W = 5
out = Image.new("RGB", (320 * min(W, len(tiles)), 420 * ((len(tiles) + W - 1) // W)), "white")
for i, t in enumerate(tiles):
    out.paste(t.convert("RGB"), (320 * (i % W), 420 * (i // W)))
out.save(sys.argv[1])
