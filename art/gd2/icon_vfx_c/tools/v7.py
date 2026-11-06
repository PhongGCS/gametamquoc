"""
art/gd2/icon_vfx_c/tools/v7.py — vùng 7 Ích Châu / Hán Trung (0 credit, vẽ bằng script).

  cd server-hero-tam-quoc && uv run -q --python 3.12 --with pillow --with numpy --with scipy \
      python art/gd2/icon_vfx_c/tools/v7.py

- icon_da_tran_gam 64: tấm da trăn gấm — đầu trái cuộn tròn, phần trải ra uốn sang phải; nền ô liu, vằn yên ngựa
  vàng-nâu viền nâu sẫm, vảy chéo, mép bụng ngà; buộc thừng quanh cuộn. Không tím.
- ui_title_anh_hung_tam_quoc 132×26 (1x) + @2x: dải lụa đỏ son viền vàng kim, đuôi lụa xẻ én hai bên,
  chữ 三國英雄 (LXGW WenKai TC, OFL) vàng nhạt viền tối; viền ngoài #2A1A12.
Ra: sprites/*, preview_icon_vfx_v7.png, checks_v7.json; thêm mục vào sprites_entries.json.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from icons_v4 import ART, MI, OL, OUT, NV, P, S, add_outer_outline, canvas, crop, hx  # noqa: E402
from process_sprite import palette_from_style_guide  # noqa: E402

ROOT = ART.parent
FONT_TC = str(ART / "ui" / "fonts" / "lxgwwenkaitc" / "LXGWWenKaiTC-Medium.ttf")
FONT_VN = str(ART / "ui" / "fonts" / "bevietnampro" / "BeVietnamPro-Bold.ttf")

# ============================================================ icon da trăn gấm
OLIVE, OLIVE_D, OLIVE_L = hx("5F7838"), hx("546B34"), hx("708A40")
GOLD, GOLD_D, BRN, BRN_D = hx("E0B23A"), hx("C9962A"), hx("7A5230"), hx("5A4632")
BELLY, BELLY_D = hx("D8C3A0"), hx("B9A27E")
ROPE, ROPE_D = hx("B9A27E"), hx("7A5230")


def strip_pts(t):
    """Trục tấm da trải ra: từ cuộn (trái-dưới) uốn S sang phải-trên."""
    x = 30 + 88 * t
    y = 92 - 62 * t + 12 * math.sin(t * math.pi * 2.0)
    return x, y


def da_tran():
    im, d = canvas()
    n = 40
    hw = 15
    L, R, mid = [], [], []
    for k in range(n + 1):
        t = k / n
        x, y = strip_pts(t)
        x2, y2 = strip_pts(min(1, t + 0.01))
        x1, y1 = strip_pts(max(0, t - 0.01))
        dx, dy = x2 - x1, y2 - y1
        l = math.hypot(dx, dy)
        nx, ny = -dy / l, dx / l
        w = hw * (1 - 0.75 * t ** 2.2) + 1.2 * math.sin(k * 1.7)  # mép da hơi gợn
        L.append((x + nx * w, y + ny * w))
        R.append((x - nx * w, y - ny * w))
        mid.append((x, y, nx, ny, w))
    # đuôi cuối nhọn dần (đầu da đã lột, mép rách)
    tipx, tipy = strip_pts(1.0)
    poly = L + [(tipx + 6, tipy - 2)] + R[::-1]
    d.polygon(P(poly), fill=OLIVE)
    # mép bụng ngà (dải bên phải/dưới của tấm)
    d.polygon(P(R + [(x - nx * w * 0.62, y - ny * w * 0.62) for x, y, nx, ny, w in mid[::-1]]), fill=BELLY)
    for k in range(1, n, 2):  # vạch vảy bụng ngang
        x, y, nx, ny, w = mid[k]
        d.line(P([(x - nx * w * 0.64, y - ny * w * 0.64), (x - nx * w * 0.98, y - ny * w * 0.98)]), fill=BELLY_D, width=int(1.0 * S))
    # lưới vảy chéo mờ trên nền ô liu
    for k in range(0, n, 2):
        x, y, nx, ny, w = mid[k]
        tx_, ty_ = ny, -nx
        for f in (0.75, 0.4):
            p = (x + nx * w * f, y + ny * w * f)
            d.line(P([(p[0] - tx_ * 2, p[1] - ty_ * 2), (p[0] + nx * 1.6, p[1] + ny * 1.6)]), fill=OLIVE_D, width=int(0.9 * S))
    # vằn yên ngựa (trăn gấm): mảng vàng viền nâu sẫm, xen kẽ
    for j, t0 in enumerate([0.08 + 0.125 * q for q in range(7)]):
        k = int(t0 * n)
        x, y, nx, ny, w = mid[k]
        tx_, ty_ = ny, -nx  # tiếp tuyến
        s = 11.5 - 5.0 * t0
        blot = []
        # yên ngựa hình thoi méo trải gần hết bề ngang lưng
        for u, v in ((0, -0.42), (s * 0.55, -0.2), (s, 0.15), (s * 0.6, 0.55), (s * 0.15, 0.95),
                     (-s * 0.5, 0.6), (-s, 0.2), (-s * 0.6, -0.15)):
            v = v * w + (0.06 * w if j % 2 else -0.06 * w)
            blot.append((x + tx_ * u + nx * v, y + ty_ * u + ny * v))
        d.polygon(P(blot), fill=GOLD, outline=BRN_D, width=int(1.5 * S))
        cx_, cy_ = x + nx * w * 0.3, y + ny * w * 0.3
        d.ellipse(P([(cx_ - 1.3, cy_ - 1.3), (cx_ + 1.3, cy_ + 1.3)]), fill=BRN)
        if j < 6:  # mảng nâu sẫm bên sườn giữa 2 yên
            k3 = int((t0 + 0.062) * n)
            x3, y3, nx3, ny3, w3 = mid[k3]
            c3 = (x3 - nx3 * w3 * 0.25, y3 - ny3 * w3 * 0.25)
            d.ellipse(P([(c3[0] - 2.6, c3[1] - 2.6), (c3[0] + 2.6, c3[1] + 2.6)]), fill=BRN, outline=BRN_D, width=int(1.0 * S))
        # chấm vàng nhỏ ở mép lưng giữa 2 vằn
        if j < 8 and j % 2 == 0:
            k2 = int((t0 + 0.095) * n)
            x2, y2, nx2, ny2, w2 = mid[k2]
            d.ellipse(P([(x2 + nx2 * w2 * 0.66 - 1.6, y2 + ny2 * w2 * 0.66 - 1.6),
                         (x2 + nx2 * w2 * 0.66 + 1.6, y2 + ny2 * w2 * 0.66 + 1.6)]), fill=GOLD_D, outline=BRN_D, width=int(1.2 * S))
    # ánh sáng dọc mép lưng
    d.line(P([(x + nx * w * 0.88, y + ny * w * 0.88) for x, y, nx, ny, w in mid[2:-4]]), fill=OLIVE_L, width=int(1.4 * S), joint="curve")
    d.line(P(poly + [poly[0]]), fill=OL, width=int(2.2 * S), joint="curve")
    # cuộn tròn ở đầu trái (vòng xoắn nhìn mặt cắt)
    cx, cy, Rr = 28, 96, 17
    d.ellipse(P([(cx - Rr, cy - Rr), (cx + Rr, cy + Rr)]), fill=OLIVE_D, outline=OL, width=int(2.4 * S))
    for r, col in ((14, BELLY), (11, OLIVE), (8, BELLY_D), (5, OLIVE_L), (2.6, BRN)):
        d.ellipse(P([(cx - r + 1, cy - r + 1), (cx + r + 1, cy + r + 1)]), fill=col, outline=BRN_D, width=int(1.2 * S))
    # vằn vàng nhìn trên mặt cuộn
    for a in (-2.2, -0.6, 1.2):
        d.arc(P([(cx - 15.5, cy - 15.5), (cx + 15.5, cy + 15.5)]), math.degrees(a), math.degrees(a + 0.6), fill=GOLD, width=int(2.4 * S))
    # thừng buộc qua cuộn
    d.line(P([(cx - 12, cy - 15), (cx + 17, cy + 11)]), fill=OL, width=int(5 * S))
    d.line(P([(cx - 12, cy - 15), (cx + 17, cy + 11)]), fill=ROPE, width=int(3 * S))
    for k in range(5):
        q = (cx - 9 + k * 5.8, cy - 12.5 + k * 5.2)
        d.line(P([(q[0] - 1, q[1] + 1.2), (q[0] + 1.4, q[1] - 1)]), fill=ROPE_D, width=int(0.9 * S))
    d.line(P([(cx + 17, cy + 11), (cx + 24, cy + 20), (cx + 21, cy + 28)]), fill=OL, width=int(4 * S), joint="curve")
    d.line(P([(cx + 17, cy + 11), (cx + 24, cy + 20), (cx + 21, cy + 28)]), fill=ROPE, width=int(2 * S), joint="curve")
    return crop(im)


# ============================================================ khung danh hiệu
RED, RED_D, RED_L = hx("B8322A"), hx("8E3B32"), hx("D9433A")
GOLDK, GOLDK_L, GOLDK_D = hx("D4A537"), hx("E8C547"), hx("A87B2E")
TXT = hx("FFF6C8")


def title_frame(W=132, H=26, K=16):
    """Vẽ @K lần cỡ 1x; trả về (@2x, 1x) RGBA uint8."""
    im = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def Q(pts):
        return [(x * K, y * K) for x, y in pts]
    cy = H / 2
    # đuôi lụa xẻ én (sau thân), màu sẫm
    for s in (-1, 1):
        x0 = W / 2 + s * (W / 2 - 1.5)
        x1 = W / 2 + s * (W / 2 - 15)
        tail = [(x1, cy - 7.5), (x0, cy - 9.5), (x0 - s * 5, cy), (x0, cy + 9.5), (x1, cy + 7.5)]
        d.polygon(Q(tail), fill=RED_D, outline=OL[:3] + (255,), width=int(1.2 * K))
        d.line(Q([(x1, cy - 7.5), (x1 + s * 2, cy + 7.5)]), fill=OL, width=int(0.9 * K))
    # thân dải lụa (thẻ bo góc)
    x0, x1 = 13, W - 13
    d.rounded_rectangle(Q([(x0, cy - 10.5), (x1, cy + 10.5)]), radius=3 * K, fill=OL)
    d.rounded_rectangle(Q([(x0 + 1.2, cy - 9.3), (x1 - 1.2, cy + 9.3)]), radius=2.4 * K, fill=GOLDK)
    d.rounded_rectangle(Q([(x0 + 2.4, cy - 8.1), (x1 - 2.4, cy + 8.1)]), radius=1.8 * K, fill=RED)
    d.rectangle(Q([(x0 + 3, cy - 7.6), (x1 - 3, cy - 5.8)]), fill=RED_L)       # ánh lụa trên
    d.rectangle(Q([(x0 + 3, cy + 5.6), (x1 - 3, cy + 7.6)]), fill=RED_D)       # bóng dưới
    d.line(Q([(x0 + 1.4, cy - 9.0), (x1 - 1.4, cy - 9.0)]), fill=GOLDK_L, width=int(0.8 * K))
    d.line(Q([(x0 + 1.4, cy + 9.0), (x1 - 1.4, cy + 9.0)]), fill=GOLDK_D, width=int(0.8 * K))
    # hoa văn vàng ở 2 đầu thẻ (hạt + vạch)
    for s in (-1, 1):
        xc = W / 2 + s * (W / 2 - 19)
        d.regular_polygon((xc * K, cy * K, 2.4 * K), 4, rotation=45, fill=GOLDK_L, outline=OL)
    # chữ: viền tối dày + vàng nhạt
    font = ImageFont.truetype(FONT_TC, int(15.5 * K))
    txt = "三國英雄"
    tm = Image.new("L", im.size, 0)
    ImageDraw.Draw(tm).text((W / 2 * K, (cy + 0.3) * K), txt, font=font, fill=255, anchor="mm")
    ol = tm.filter(ImageFilter.MaxFilter(int(1.6 * K) | 1))
    dark = Image.new("RGBA", im.size, OL)
    im.paste(dark, (0, 0), ol)
    im.paste(Image.new("RGBA", im.size, TXT), (0, 0), tm)
    a2 = np.asarray(im.resize((W * 2, H * 2), Image.LANCZOS)).copy()
    a1 = np.asarray(im.resize((W, H), Image.LANCZOS)).copy()
    return a2, a1


def finish_ui(a):
    a = MI.sharpen_alpha(a, gain=1.6)
    return MI.snap(a)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    c2, c1 = MI.finish(add_outer_outline(MI.place(da_tran(), 128, 112), 2), 64)
    Image.fromarray(c2, "RGBA").save(OUT / "icon_da_tran_gam@2x.png")
    Image.fromarray(c1, "RGBA").save(OUT / "icon_da_tran_gam.png")
    t2, t1 = title_frame()
    Image.fromarray(finish_ui(t2), "RGBA").save(OUT / "ui_title_anh_hung_tam_quoc@2x.png")
    Image.fromarray(finish_ui(t1), "RGBA").save(OUT / "ui_title_anh_hung_tam_quoc.png")

    # ---- kiểm §10 + tím
    pal = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
    res = {}
    for nm in ("icon_da_tran_gam", "ui_title_anh_hung_tam_quoc"):
        for suf in ("", "@2x"):
            a = np.asarray(Image.open(OUT / f"{nm}{suf}.png").convert("RGBA")).astype(int)
            m = a[..., 3] > 0
            px = a[m][:, :3]
            res[nm + suf] = dict(
                size=[a.shape[1], a.shape[0]],
                off_palette=int(sum(1 for p in map(tuple, px) if p not in pal)),
                purple_5A2E8F=int(((px[:, 0] == 0x5A) & (px[:, 1] == 0x2E) & (px[:, 2] == 0x8F)).sum()),
                purple_any=int(((px[:, 2] > px[:, 1] + 30) & (px[:, 0] > px[:, 1] + 10)).sum()),
                edge_alpha_max=int(max(a[0, :, 3].max(), a[-1, :, 3].max(), a[:, 0, 3].max(), a[:, -1, 3].max())),
                pieces=int(ndimage.label(a[..., 3] > 40)[1]))
            print(nm + suf, res[nm + suf])
    (NV / "checks_v7.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))

    # ---- ảnh duyệt
    ic = Image.new("RGB", (260, 170), (0x1E, 0x16, 0x12))
    d = ImageDraw.Draw(ic)
    x = 8
    im = Image.open(OUT / "icon_da_tran_gam.png").convert("RGBA")
    for s in (1, 2):
        box = 76 * s
        d.rectangle((x, 8, x + box - 1, 8 + box - 1), fill=(0x2A, 0x1A, 0x12))
        d.rectangle((x + 2, 10, x + box - 3, 8 + box - 3), fill=(0x5A, 0x3A, 0x22))
        d.rectangle((x + 3, 11, x + box - 4, 8 + box - 4), outline=(0xE8, 0xE4, 0xD8), width=2)
        t = im.resize((64 * s, 64 * s), Image.NEAREST)
        ic.paste(t, (x + 6 * s, 8 + 6 * s), t)
        x += box + 10
    rows = [("icon_da_tran_gam 1x + 2x (o tui do)", ic)]

    spr = ROOT / "client/assets/sprites"
    hero = Image.open(ROOT / "art/buoc2/sprites/hero_chien_nam_down.png").convert("RGBA").crop((0, 0, 128, 128))
    tit = Image.open(OUT / "ui_title_anh_hung_tam_quoc.png").convert("RGBA")
    tit2 = Image.open(OUT / "ui_title_anh_hung_tam_quoc@2x.png").convert("RGBA")
    fnt = ImageFont.truetype(FONT_VN, 13)
    bgs = []
    for nm in ("terrain_grass", "terrain_ye_snow"):
        bgs.append((nm, Image.open(spr / f"{nm}.png").convert("RGB")))
    night = np.asarray(bgs[0][1], float) * np.array([0.28, 0.32, 0.5])
    bgs.append(("dem (co toi)", Image.fromarray(night.astype(np.uint8))))
    st = Image.new("RGB", (3 * 228, 240), (30, 22, 18))
    for j, (nm, src) in enumerate(bgs):
        b = Image.new("RGBA", (220, 240))
        for yy in range(0, 240, src.height):
            for xx in range(0, 220, src.width):
                b.paste(src, (xx, yy))
        b.alpha_composite(hero, (46, 96))
        dd = ImageDraw.Draw(b)
        dd.text((110, 70), "Phong Do", font=fnt, fill=(255, 255, 255), anchor="mm", stroke_width=2, stroke_fill=(0x2A, 0x1A, 0x12))
        b.alpha_composite(tit, (110 - tit.width // 2, 82))
        dd.text((110, 10), nm, fill=(255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0))
        st.paste(b.convert("RGB"), (j * 228, 0))
    rows.append(("ui_title_anh_hung_tam_quoc 1x duoi ten mau (co / tuyet / dem)", st))
    z = Image.new("RGB", (tit2.width * 2 + 24, tit2.height * 2 + 16), (0x7D, 0xB3, 0x5A))
    zz = tit2.resize((tit2.width * 2, tit2.height * 2), Image.NEAREST)
    z.paste(zz, (8, 8), zz)
    rows.append(("ui_title @2x phong x2", z))
    W = max(r.width for _, r in rows) + 16
    sheet = Image.new("RGB", (W, sum(r.height + 26 for _, r in rows) + 8), (30, 22, 18))
    dr = ImageDraw.Draw(sheet)
    y = 8
    for lbl, r in rows:
        dr.text((8, y), lbl, fill=(234, 217, 181))
        sheet.paste(r, (8, y + 18))
        y += r.height + 26
    sheet.save(NV / "preview_icon_vfx_v7.png")

    ent_p = NV / "sprites_entries.json"
    ent = json.loads(ent_p.read_text()) if ent_p.exists() else {}
    ent["icon_da_tran_gam"] = {"cell": [64, 64], "pivot": [32, 32]}
    ent["ui_title_anh_hung_tam_quoc"] = {"cell": [t1.shape[1], t1.shape[0]], "pivot": [t1.shape[1] // 2, t1.shape[0] // 2]}
    ent_p.write_text(json.dumps(ent, indent=1, ensure_ascii=False))
    print("ok")


if __name__ == "__main__":
    main()
