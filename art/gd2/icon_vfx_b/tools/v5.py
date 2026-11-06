"""
art/gd2/icon_vfx_b/tools/v5.py — vùng 5 (0 credit, vẽ bằng script).

  cd server-hero-tam-quoc && uv run -q --python 3.12 --with pillow --with numpy --with scipy \
      python art/gd2/icon_vfx_b/tools/v5.py

- fx_mon_hoi_mau 128 ×12, LẶP (12 frame = 1 chu kỳ 1 s), tâm ô = chân mục tiêu: vòng hồi máu trên đất (elip) xoay,
  cột sáng mờ, dấu thập + lá nhỏ bay lên. Ramp §6 "Hồi máu" (#F0FFE0 / #7EE07E / #2E8B57) + viền tối 1 px #2A1A12.
- icon_binh_thu_vien_gia: sách thẻ tre mở nửa (đầu trái cuộn lại), dây buộc, chữ mực trên thẻ, nhãn đỏ chữ 袁 (font OFL).
- icon_long_gau_tuyet: bó lông trắng ngà buộc đai da, thớ lông vẽ nét + viền tối.
Ra: sprites/*, preview_icon_vfx_v5.png, fx_mon_hoi_mau.gif, checks_v5.json; thêm mục vào sprites_entries.json.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fx_v4 import ART, NV, OUT, TAU, Canvas, dark_rim, downsample, render  # noqa: E402
from icons_v4 import FONT_CJK, MI, OL, P, S, add_outer_outline, canvas, crop, hx  # noqa: E402
from process_sprite import palette_from_style_guide  # noqa: E402

ROOT = ART.parent


# ============================================================ fx_mon_hoi_mau (lặp)
def fx_mon_hoi_mau(i, cv):
    C = 64
    G = 64            # vòng đất ở tâm ô = chân mục tiêu (quy ước ground)
    ph = TAU * i / 12
    # cột sáng mờ, thở theo chu kỳ
    br = 0.5 + 0.12 * math.sin(ph)
    cv.stroke([(C, G), (C, G - 58)], [16, 8], [0.22 * br / 0.5, 0.0])
    cv.disk(C, G, 34, 0.24 * br / 0.5, soft=4, ry_scale=0.5)
    # vòng kép + 8 vạch xoay
    cv.ring(C, G, 40, 1.6, 1.2, ry_scale=0.5)
    cv.ring(C, G, 30, 1.1, 0.75 + 0.2 * math.sin(ph), ry_scale=0.5)
    for j in range(8):
        t = TAU * j / 8 + ph / 4  # 12 frame = 1/8 vòng → khớp khi lặp
        p0 = (C + 31 * math.cos(t), G + 15.5 * math.sin(t))
        p1 = (C + 39 * math.cos(t + 0.12), G + 19.5 * math.sin(t + 0.12))
        cv.stroke([p0, p1], 1.3, 1.1)
    # dấu thập (+) và lá nhỏ bay lên, mỗi hạt pha lệch, chu kỳ 12 frame
    rng = np.random.default_rng(55)
    for k in range(7):
        u = (i / 12 + k / 7) % 1
        a0 = rng.uniform(0, TAU)
        r0 = rng.uniform(8, 32)
        x = C + r0 * math.cos(a0) + 3 * math.sin(TAU * u + k)
        y = G + r0 * 0.5 * math.sin(a0) - 54 * u
        a = 1.5 * math.sin(math.pi * u)
        if k % 3 == 2:  # lá
            cv.stroke([(x - 3, y + 2), (x + 3, y - 2)], [1.0, 1.8], [a, a * 0.6])
        else:  # thập
            s = 3.2
            cv.stroke([(x - s, y), (x + s, y)], 1.1, a)
            cv.stroke([(x, y - s), (x, y + s)], 1.1, a)


def build_fx(n=12, cw=128):
    Ls = []
    for i in range(n):
        cv = Canvas(cw, cw, 2)
        fx_mon_hoi_mau(i, cv)
        cv.edge_fade(5.0)
        Ls.append(cv.L)
    one = dark_rim(render([downsample(l) for l in Ls], "heal"), cw, n)
    return one, render(Ls, "heal")


# ============================================================ icon binh thư
BAMBOO, BAMBOO_L, BAMBOO_D = hx("D8C3A0"), hx("EFE8D8"), hx("C9A66B")
INK, RED, RED_D, PAPER, CORD = hx("2A1A12"), hx("B8322A"), hx("8E3B32"), hx("EAD9B5"), hx("8A5A34")


def binh_thu():
    im, d = canvas()
    # thẻ tre mở (phải): 6 thẻ dọc, hơi phối cảnh
    x0, top, bot = 44, 24, 104
    for k in range(6):
        xa = x0 + k * 12
        d.polygon(P([(xa, top + k), (xa + 11, top + k + 1), (xa + 11, bot + k + 1), (xa, bot + k)]), fill=BAMBOO)
        d.line(P([(xa + 2, top + k + 2), (xa + 2, bot + k - 2)]), fill=BAMBOO_L, width=int(1.6 * S))
        d.line(P([(xa + 11, top + k + 1), (xa + 11, bot + k + 1)]), fill=BAMBOO_D, width=int(1.4 * S))
        for j in range(5):  # chữ mực (nét ngắn)
            yy = top + k + 14 + j * 14
            if k == 2 and 40 < yy < 80:
                continue
            d.line(P([(xa + 4, yy), (xa + 8, yy + 1)]), fill=INK, width=int(1.6 * S))
            d.line(P([(xa + 6, yy - 3), (xa + 6, yy + 4)]), fill=INK, width=int(1.2 * S))
    # dây buộc ngang (2 hàng)
    for yy in (36, 92):
        d.line(P([(30, yy - 2), (116, yy + 5)]), fill=OL, width=int(3.6 * S))
        d.line(P([(30, yy - 2), (116, yy + 5)]), fill=CORD, width=int(1.8 * S))
    # cuộn tròn bên trái (trụ)
    d.rounded_rectangle(P([(16, 18), (46, 108)]), radius=14 * S, fill=BAMBOO_D, outline=OL, width=int(2.4 * S))
    d.ellipse(P([(18, 14), (44, 26)]), fill=BAMBOO, outline=OL, width=int(2 * S))
    for r in (9, 5):  # vân cuộn ở đầu trụ
        d.ellipse(P([(31 - r, 20 - r * 0.45), (31 + r, 20 + r * 0.45)]), outline=BAMBOO_D, width=int(1.2 * S))
    for xx in (22, 30, 38):
        d.line(P([(xx, 30), (xx, 104)]), fill=BAMBOO, width=int(1.4 * S))
    d.line(P([(16, 60), (46, 62)]), fill=OL, width=int(3.6 * S))
    d.line(P([(16, 60), (46, 62)]), fill=CORD, width=int(1.8 * S))
    # nhãn đỏ chữ 袁
    lab = [(62, 40), (92, 42), (92, 84), (62, 82)]
    d.polygon(P(lab), fill=RED, outline=OL, width=int(2.2 * S))
    d.line(P([(88, 44), (88, 80)]), fill=RED_D, width=int(2 * S))
    font = ImageFont.truetype(FONT_CJK, int(32 * S))
    d.text((77 * S, 63 * S), "袁", font=font, fill=PAPER, anchor="mm")
    return crop(im)


# ============================================================ icon lông gấu tuyết
FUR, FUR_D, FUR_L, FUR_S = hx("EFE8D8"), hx("D8D2C4"), hx("FFFFFF"), hx("B9A27E")
LEA, LEA_D = hx("8A5A34"), hx("6B3A22")


def long_gau():
    im, d = canvas()
    cx, tie = 64, 92
    rng = np.random.default_rng(7)
    # bó lông: 7 túm to, ngọn cong vểnh ra ngoài (lông thú mềm, không phải lông vũ nhọn)
    tufts = []
    for k in range(7):
        o = k - 3
        a = math.radians(-90 + o * 9)
        L = 74 - abs(o) * 6 + rng.uniform(-2, 2)
        bx = cx + o * 7
        w = 22 - abs(o) * 1.5
        bend = o * 5 + (5 if o == 0 else 0)
        pts_l, pts_r = [], []
        for j in range(9):
            t = j / 8
            px = bx + (L * math.cos(a)) * t + bend * t * t
            py = tie + (L * math.sin(a)) * t
            hw = w / 2 * (1 - t ** 1.6) ** 0.6 * (1 + 0.3 * math.sin(t * math.pi))
            nx, ny = -math.sin(a), math.cos(a)
            wob = 1.2 * math.sin(t * 9 + k)
            pts_l.append((px - nx * (hw + wob), py - ny * (hw + wob)))
            pts_r.append((px + nx * (hw - wob), py + ny * (hw - wob)))
        tufts.append((pts_l, pts_r, bx, a, L, bend))
    for k in sorted(range(7), key=lambda k: -abs(k - 3)):  # ngoài trước, giữa sau
        pl, pr, bx, a, L, bend = tufts[k]
        poly = pl + pr[::-1]
        d.polygon(P(poly), fill=FUR)
        d.polygon(P(pr + [((pl[j][0] + pr[j][0]) / 2, (pl[j][1] + pr[j][1]) / 2) for j in range(8, -1, -1)]), fill=FUR_D)
        for f in (-0.55, -0.15, 0.3):  # thớ lông
            line = [(pl[j][0] * (0.5 - f) + pr[j][0] * (0.5 + f), pl[j][1] * (0.5 - f) + pr[j][1] * (0.5 + f)) for j in range(1, 8)]
            d.line(P(line), fill=FUR_S, width=int(1.1 * S), joint="curve")
        d.line(P(pl[1:6]), fill=FUR_L, width=int(1.6 * S), joint="curve")
        d.line(P(poly + [poly[0]]), fill=OL, width=int(2.0 * S), joint="curve")
    # chùm dưới đai (ngắn)
    for k in range(5):
        bx = cx + (k - 2) * 7
        tail = [(bx - 6, tie + 4), (bx + (k - 2) * 2, tie + 26 - abs(k - 2) * 3), (bx + 6, tie + 4)]
        d.polygon(P(tail), fill=FUR_D, outline=OL, width=int(1.6 * S))
        d.line(P([(bx, tie + 6), (bx + (k - 2) * 1.6, tie + 20 - abs(k - 2) * 3)]), fill=FUR_S, width=int(1 * S))
    # đai da quấn + đuôi dây
    d.rounded_rectangle(P([(cx - 26, tie - 6), (cx + 26, tie + 7)]), radius=3 * S, fill=LEA, outline=OL, width=int(2 * S))
    d.line(P([(cx - 22, tie - 2), (cx + 22, tie - 2)]), fill=hx("A0703A"), width=int(1.4 * S))
    d.line(P([(cx - 8, tie - 6), (cx - 4, tie + 7)]), fill=LEA_D, width=int(1.6 * S))
    d.line(P([(cx + 24, tie + 2), (cx + 36, tie + 18), (cx + 32, tie + 30)]), fill=OL, width=int(4.2 * S), joint="curve")
    d.line(P([(cx + 24, tie + 2), (cx + 36, tie + 18), (cx + 32, tie + 30)]), fill=LEA, width=int(2.2 * S), joint="curve")
    return crop(im)


ICONS = {"icon_binh_thu_vien_gia": binh_thu, "icon_long_gau_tuyet": long_gau}


def main():
    one, two = build_fx()
    Image.fromarray(one, "RGBA").save(OUT / "fx_mon_hoi_mau.png", optimize=True)
    Image.fromarray(two, "RGBA").save(OUT / "fx_mon_hoi_mau@2x.png", optimize=True)
    for nm, fn in ICONS.items():
        c2, c1 = MI.finish(add_outer_outline(MI.place(fn(), 128, 112), 2), 64)
        Image.fromarray(c2, "RGBA").save(OUT / f"{nm}@2x.png")
        Image.fromarray(c1, "RGBA").save(OUT / f"{nm}.png")

    # ---- kiểm §10
    pal = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
    res = {}
    for nm, (cw, n) in {"fx_mon_hoi_mau": (128, 12), **{k: (64, 1) for k in ICONS}}.items():
        a = np.asarray(Image.open(OUT / f"{nm}.png").convert("RGBA")).astype(int)
        m = a[..., 3] > 0
        edge = max(int(max(c[0].max(), c[-1].max(), c[:, 0].max(), c[:, -1].max()))
                   for c in (a[:, f * cw:(f + 1) * cw, 3] for f in range(n)))
        r = dict(size=[a.shape[1], a.shape[0]], expect=[cw * n, cw],
                 off_palette=int(sum(1 for p in map(tuple, a[m][:, :3]) if p not in pal)), edge_alpha_max=edge)
        if n == 1:
            r["pieces"] = int(ndimage.label(a[..., 3] > 40)[1])
        else:
            al = a[..., 3]
            r["loop_last_to_first_dalpha"] = round(float(np.abs(al[:, -cw:] - al[:, :cw]).mean()), 2)
            r["loop_step_dalpha"] = round(float(np.abs(al[:, cw:2 * cw] - al[:, :cw]).mean()), 2)
        res[nm] = r
        print(nm, r)
    (NV / "checks_v5.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))

    # ---- ảnh duyệt
    grass = Image.open(ROOT / "art/map/sprites/terrain_grass.png").convert("RGB")
    fx = np.asarray(Image.open(OUT / "fx_mon_hoi_mau.png")).astype(float)
    rows = []
    for mode in ("ADD", "MIX"):
        st = Image.new("RGB", (12 * 132, 128), (30, 22, 18))
        for f in range(12):
            bg = np.asarray(grass.crop((0, 0, 128, 128)), float)
            fr = fx[:, f * 128:(f + 1) * 128]
            al = fr[..., 3:] / 255
            o = np.clip(bg + fr[..., :3] * al, 0, 255) if mode == "ADD" else bg * (1 - al) + fr[..., :3] * al
            st.paste(Image.fromarray(o.astype(np.uint8)), (f * 132, 0))
        rows.append((f"fx_mon_hoi_mau 128x128 x12 @12fps LAP [{mode}]", st))
    ic = Image.new("RGB", (480, 160), (0x1E, 0x16, 0x12))
    d = ImageDraw.Draw(ic)
    x = 8
    for nm in ICONS:
        im = Image.open(OUT / f"{nm}.png").convert("RGBA")
        for s in (1, 2):
            box = 76 * s
            d.rectangle((x, 8, x + box - 1, 8 + box - 1), fill=(0x2A, 0x1A, 0x12))
            d.rectangle((x + 2, 10, x + box - 3, 8 + box - 3), fill=(0x5A, 0x3A, 0x22))
            d.rectangle((x + 3, 11, x + box - 4, 8 + box - 4), outline=(0xE8, 0xE4, 0xD8), width=2)
            t = im.resize((64 * s, 64 * s), Image.NEAREST)
            ic.paste(t, (x + 6 * s, 8 + 6 * s), t)
            x += box + 10
    rows.append(("icon_binh_thu_vien_gia / icon_long_gau_tuyet 1x + 2x (o tui do)", ic))
    W = max(r.width for _, r in rows) + 16
    sheet = Image.new("RGB", (W, sum(r.height + 26 for _, r in rows) + 8), (30, 22, 18))
    dr = ImageDraw.Draw(sheet)
    y = 8
    for lbl, r in rows:
        dr.text((8, y), lbl, fill=(234, 217, 181))
        sheet.paste(r, (8, y + 18))
        y += r.height + 26
    sheet.save(NV / "preview_icon_vfx_v5.png")
    hero = Image.open(ROOT / "art/buoc2/sprites/hero_chien_nam_down.png").convert("RGBA").crop((0, 0, 128, 128))
    frames = []
    for k in range(24):
        f = k % 12
        base = Image.new("RGBA", (192, 240))
        for yy in range(0, 240, grass.height):
            for xx in range(0, 192, grass.width):
                base.paste(grass, (xx, yy))
        base.alpha_composite(hero, (32, 170 - 120))
        b = np.asarray(base.convert("RGB"), float)
        fr = fx[:, f * 128:(f + 1) * 128]
        x0, y0 = 96 - 64, 170 - 64  # tâm ô = chân hero (y=170)
        b[y0:y0 + 128, x0:x0 + 128] = np.clip(b[y0:y0 + 128, x0:x0 + 128] + fr[..., :3] * fr[..., 3:] / 255, 0, 255)
        frames.append(Image.fromarray(b.astype(np.uint8)))
    frames[0].save(NV / "fx_mon_hoi_mau.gif", save_all=True, append_images=frames[1:], duration=83, loop=0)

    ent_p = NV / "sprites_entries.json"
    ent = json.loads(ent_p.read_text())
    ent["fx_mon_hoi_mau"] = {"cell": [128, 128], "pivot": [64, 64], "frames": 12, "fps": 12, "loop": True}
    for nm in ICONS:
        ent[nm] = {"cell": [64, 64], "pivot": [32, 32]}
    ent_p.write_text(json.dumps(ent, indent=1, ensure_ascii=False))
    print("ok")


if __name__ == "__main__":
    main()
