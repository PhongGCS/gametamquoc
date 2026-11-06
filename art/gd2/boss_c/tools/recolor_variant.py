"""Biến thể màu Tào Tháo (0 credit) cho vùng 7: tô lại ẢNH NGUỒN rgba rồi render lại bằng spec (TT_VARIANT).
  python recolor_variant.py [--name han_trung] [--cape 5A2E8F] [--gold 0.7]
  -> work/rgba/tt_<dir>_<name>.png ; rồi: TT_VARIANT=<name> sh run.sh boss_tao_thao godot
Lớp màu (đo trên ảnh gốc spec SRCV: down/up v1, side v3):
  - ÁO CHOÀNG: đen #2B2A30 (lum < 75, gần xám) TRONG đa giác CAPE[dir]; viền vàng áo choàng giữ nguyên (chỉ đổi điểm tối).
    --cape = màu chính mới (mặc định tím Ngụy #5A2E8F, CÓ CHỦ ĐÍCH); sáng/tối giữ theo độ sáng gốc.
  - GIÁP: thân giáp đen #2B2A30 + viền vàng #D4A537/#E8C547. --gold <1 làm tối viền vàng (giáp tối, ngoài đầu/mặt);
    1 = giữ nguyên. Áo đỏ son #B8322A, da, tóc, mũ không đổi.
"""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
B = Path(__file__).resolve().parents[1]
CAPE = {
    "down": [[(130, 640), (228, 640), (208, 760), (240, 800), (236, 1000), (262, 1042), (130, 1042)],
             [(690, 640), (772, 640), (802, 1052), (700, 1052), (662, 960), (668, 800)]],
    "up": [[(330, 430), (570, 430), (600, 600), (660, 600), (772, 1052), (128, 1052), (240, 600), (300, 600)]],
    "side": [[(185, 722), (300, 722), (300, 1000), (282, 1145), (185, 1145)]],          # side v3
}
EXCL = {"up": [[(230, 1022), (665, 1022), (665, 1130), (230, 1130)]]}   # mép trên ủng (dưới vạt áo)
HEAD = {"down": [(270, 55), (620, 55), (620, 515), (270, 515)], "up": [(285, 55), (612, 55), (612, 446), (285, 446)],
        "side": [(230, 40), (690, 40), (690, 625), (230, 625)]}
ap = argparse.ArgumentParser()
ap.add_argument("--name", default="han_trung"); ap.add_argument("--cape", default="5A2E8F")
ap.add_argument("--gold", type=float, default=0.7)
A = ap.parse_args()
import importlib.util
_sp = importlib.util.spec_from_file_location("spec", B / "specs/boss_tao_thao.py")
SPEC = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(SPEC)
cape = np.array([int(A.cape[i:i + 2], 16) for i in (0, 2, 4)], float)
for d in ("down", "up", "side"):
    a = np.asarray(Image.open(B / f"work/rgba/tt_{d}_{SPEC.SRCV[d]}.png").convert("RGBA")).copy()
    H, W = a.shape[:2]
    def mask(polys):
        im = Image.new("L", (W, H)); dr = ImageDraw.Draw(im)
        for p in polys: dr.polygon(p, fill=255)
        return np.asarray(im) > 0
    c = a[..., :3].astype(float); lum = c.mean(-1); sat = c.max(-1) - c.min(-1)
    dark = (a[..., 3] > 0) & (lum < 75) & (sat < 25) & (lum > 18)       # đen giáp/áo choàng, bỏ nét viền #2A1A12
    excl = [q["poly"] for q in SPEC.DIRS[d]["parts"] if q["name"].startswith(("arm", "leg")) and q.get("poly")] + EXCL.get(d, [])
    m = dark & mask(CAPE[d]) & ~mask(excl)                               # trừ tay (bao tay đen) + chân (ủng đen)
    k = (lum[m] / 47.0)[:, None]                                         # 47 ~ lum #2B2A30 -> màu chính
    a[m, :3] = np.clip(cape[None] * k, 0, 255).astype(np.uint8)
    gold = (a[..., 3] > 0) & (c[..., 0] > 150) & (c[..., 1] > 110) & (c[..., 2] < 110) & (c[..., 0] - c[..., 2] > 70) & ~mask([HEAD[d]])
    a[gold, :3] = (c[gold] * A.gold).astype(np.uint8)
    out = B / f"work/rgba/tt_{d}_{A.name}.png"
    Image.fromarray(a).save(out)
    print(out.name, "áo choàng", int(m.sum()), "px · viền vàng", int(gold.sum()), "px")
