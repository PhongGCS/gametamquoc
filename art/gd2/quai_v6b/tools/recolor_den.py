"""
Tô lại màu Ngựa Nâu -> Ngựa Ô / Xích Thố trên ĐÚNG hình gốc (cùng đường cắt rig, cùng điểm yên).
  python art/mount/tools/recolor.py            -> work/rgba/{ngua_o,xich_tho}_{side,down,up}.png + work/recolor_debug_*.png

Phân lớp điểm ảnh ảnh gốc theo độ sáng / hue + vùng đa giác (yên, bờm, đuôi, móng):
  viền (rất tối) giữ nguyên · trắng (đốm trán, chấm mắt) giữ · khoá vàng · chăn đỏ · da lông (sáng) ·
  nâu sẫm trong vùng yên = da yên · trong vùng bờm/đuôi = lông bờm · dưới vạch móng = móng · còn lại = dây cương.
Màu mới giữ tỉ lệ sáng/tối của từng điểm so với màu nền lớp đó (giữ 2 tông cel-shade); assemble ép về bảng §6 sau.
Bờm Xích Thố: dải lửa — nét tối trong bờm -> đỏ lửa #B8321A, mảng tối -> cam #FF7A2A/#FF8A2A, mảng sáng -> vàng #FFD34D.
"""
import colorsys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

M = Path(__file__).resolve().parents[3] / "mount"
RG = M / "work/rgba"
OUT = Path(__file__).resolve().parents[1] / "work/rgba"   # quai_v6b: ghi vào nhánh

ZONES = {
    "side": {
        "saddle": [[(325, 440), (527, 435), (527, 505), (515, 700), (455, 752), (395, 752), (330, 690)]],
        "mane": [[(528, 505), (522, 440), (560, 360), (620, 280), (670, 235), (705, 245), (665, 300), (640, 340),
                  (612, 400), (588, 450), (562, 495)],
                 [(705, 245), (780, 245), (850, 265), (850, 325), (800, 348), (720, 322)]],
        "tail": [[(120, 495), (262, 495), (240, 660), (232, 745), (170, 800), (120, 800)]],
        "hoof_y": 842,
    },
    "down": {
        "saddle": [[(355, 440), (428, 440), (428, 660), (355, 660)], [(596, 440), (670, 440), (670, 660), (596, 660)]],
        "mane": [[(440, 185), (580, 185), (580, 305), (440, 305)]],
        "tail": [],
        "hoof_y": 835,
    },
    "up": {
        "saddle": [[(380, 428), (648, 428), (648, 540), (380, 540)], [(378, 500), (420, 500), (420, 660), (378, 660)],
                   [(608, 500), (650, 500), (650, 660), (608, 660)]],
        "mane": [[(455, 190), (575, 190), (575, 428), (455, 428)]],
        "tail": [[(513, 548), (535, 565), (555, 610), (565, 680), (563, 760), (548, 800), (518, 842), (508, 842),
                  (478, 800), (462, 760), (460, 680), (470, 610), (490, 565)]],
        "hoof_y": 845,
    },
}


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255


def hls(rgb):
    f = np.vectorize(colorsys.rgb_to_hls)
    return f(rgb[..., 0], rgb[..., 1], rgb[..., 2])


def zone_mask(shape, polys):
    im = Image.new("L", (shape[1], shape[0]), 0)
    for p in polys:
        ImageDraw.Draw(im).polygon(p, fill=255)
    return np.asarray(im) > 0


def classify(a, z):
    rgb = a[..., :3].astype(float) / 255
    h, l, s = hls(rgb)
    hd = h * 360
    op = a[..., 3] > 0
    cls = np.full(a.shape[:2], "", object)
    outline = op & (l < 0.17)
    white = op & (l > 0.80)
    gold = op & (hd > 30) & (hd < 55) & (s > 0.45) & (l > 0.42) & ~white
    red = op & ((hd < 8) | (hd > 340)) & (s > 0.35) & (l > 0.28) & (l < 0.66)
    coat = op & (l >= 0.40) & ~white & ~gold & ~red
    dark = op & ~outline & ~white & ~gold & ~red & ~coat
    sad = zone_mask(a.shape, z["saddle"])
    mane = zone_mask(a.shape, z["mane"] + z["tail"])
    yy = np.arange(a.shape[0])[:, None] * np.ones(a.shape[1])[None]
    cls[outline] = "outline"
    cls[white] = "white"
    cls[gold] = "gold"
    cls[red] = "red"
    cls[coat] = "coat"
    cls[dark] = "strap"
    cls[dark & sad] = "saddle"
    cls[dark & mane] = "mane"
    cls[dark & (yy > z["hoof_y"])] = "hoof"
    # nét tối bên trong bờm / đuôi (không phải viền ngoài): xa mép silhouette
    dist = ndimage.distance_transform_edt(op)
    cls[outline & mane & (dist > 16)] = "mane_line"
    return cls, (h, l, s)


BASE_L = {"coat": 0.54, "saddle": 0.34, "mane": 0.25, "strap": 0.31, "hoof": 0.28, "red": 0.47, "gold": 0.59}


def remap(out, m, l, target, base_l, lmax=0.9):
    th, tl, ts = colorsys.rgb_to_hls(*hexc(target))
    nl = np.clip(tl * (l[m] / base_l), 0.04, lmax)
    rgb = np.array([colorsys.hls_to_rgb(th, x, ts) for x in nl]) if m.any() else np.zeros((0, 3))
    out[m, :3] = (rgb * 255 + 0.5).astype(np.uint8)


def flame(out, m, l, line):
    """Bờm lửa: mảng tối -> cam, mảng sáng -> vàng; nét tối trong bờm -> đỏ lửa."""
    t = np.clip((l[m] - 0.20) / 0.12, 0, 1)
    c0, c1 = hexc("#FF7A2A"), hexc("#FFD34D")
    rgb = c0[None] * (1 - t[:, None]) + c1[None] * t[:, None]
    out[m, :3] = (rgb * 255 + 0.5).astype(np.uint8)
    out[line, :3] = (hexc("#B8321A") * 255 + 0.5).astype(np.uint8)


VARIANTS = {
    # quai_v6b — Ngựa Xám (kỵ Ô Hoàn): lông xám 3 tông theo §6 (Sói #7F8287 / thép #9AA3AD / bụng sói #C7C3BA),
    # bờm + đuôi thép tối, yên da nâu, chăn đỏ đục, khoá đồng
    # quai_v6b — NGỰA HẮC (Hổ Báo kỵ): lông đen ẤM (khác Ngựa Ô đen ánh xanh của tay_luong_ky): bóng #2B2321,
    # nền #4A4040->ép bảng, sáng xám tro #6E6A62; bờm/đuôi đen lạnh #2B2A30; chăn lam đậm Tào #1F4E5F; khoá đồng; yên da đen
    "ngua_hac": {"mane": "#2B2A30", "saddle": "#3A3232", "red": "#1F4E5F", "gold": "#C9873A",
                 "strap": "#5A4632", "hoof": "#2B2321"},
}


def main():
    for d, z in ZONES.items():
        a = np.asarray(Image.open(RG / f"ngua_nau_{d}.png").convert("RGBA")).copy()
        cls, (h, l, s) = classify(a, z)
        dbg_cols = {"outline": (0, 0, 0), "white": (255, 255, 255), "gold": (255, 220, 0), "red": (255, 0, 0),
                    "coat": (230, 160, 120), "strap": (0, 160, 255), "saddle": (0, 200, 0), "mane": (160, 0, 200),
                    "hoof": (90, 90, 90), "mane_line": (255, 0, 255), "": (0, 0, 0)}
        dbg = np.zeros(a.shape[:2] + (3,), np.uint8) + 255
        for k, c in dbg_cols.items():
            dbg[(cls == k) & (a[..., 3] > 0)] = c
        pass
        for name, v in VARIANTS.items():
            out = a.copy()
            if name == "ngua_hac":
                # lông đen: tông sáng -> ánh xanh #4A5A78, tông tối -> đen #2B2A30
                # bóng -> đen #2B2A30, tông nền -> đen ánh xanh #374C5A (bóng của #4A5A78), highlight -> #4A5A78
                m = cls == "coat"
                rel = l / BASE_L["coat"]
                for msk, c in ((m & (rel < 0.93), "#2B2321"), (m & (rel >= 0.93) & (rel < 1.12), "#463C3A"),
                               (m & (rel >= 1.12), "#6E6A62")):
                    out[msk, :3] = (hexc(c) * 255 + 0.5).astype(np.uint8)
            else:
                remap(out, cls == "coat", l, v["coat"], BASE_L["coat"])
            for k in ("saddle", "red", "gold", "strap", "hoof"):
                remap(out, cls == k, l, v[k], BASE_L[k])
            if v["mane"] == "flame":
                flame(out, (cls == "mane"), l, cls == "mane_line")
            else:
                remap(out, cls == "mane", l, v["mane"], BASE_L["mane"])
            Image.fromarray(out).save(OUT / f"{name}_{d}.png")
        print(d, {k: int((cls == k).sum()) for k in dbg_cols if k})


if __name__ == "__main__":
    main()
