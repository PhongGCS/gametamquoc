"""
gd2/map_v2/work/decals_v2.py — decal 256×256 nền trong suốt cho 5 biome vùng 2, vẽ bằng thuật toán (0 credit).
Vẽ ở 4x -> thu 256 (premult) -> mép sắc -> ép bảng §6. Viền mảnh màu tối của chính vật liệu (STYLE §4), không đế đất.
Tỉ lệ cố định như GĐ1 (sỏi < đầu người 38 px), nội dung trong khung ~216 px giữa ô.

  uv run --python 3.12 --with pillow --with numpy --with scipy python work/decals_v2.py <out_dir>
"""
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ART = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ART / "tools"))
from process_sprite import palette_from_style_guide, resize_premult, sharpen_alpha, snap_to_palette  # noqa: E402
from proc_terrain import hexrgb, light, shade  # noqa: E402

C, K = 256, 4
S = C * K
PAL = palette_from_style_guide()[1]
FONT = str(ART / "ui/fonts/lxgwwenkaitc/LXGWWenKaiTC-Medium.ttf")  # OFL (AD: không dùng font hệ thống)


def new():
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def P(v):
    return v * K


def blob(d, x, y, rx, ry, col, out=None, rot=0, n=14, rnd=None, jit=0.18):
    rnd = rnd or random
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        r = 1 + rnd.uniform(-jit, jit)
        px, py = math.cos(t) * rx * r, math.sin(t) * ry * r
        pts.append((P(x + px * math.cos(rot) - py * math.sin(rot)), P(y + px * math.sin(rot) + py * math.cos(rot))))
    d.polygon(pts, fill=col + (255,) if len(col) == 3 else col, outline=(out + (255,)) if out else None, width=K * 2 if out else 0)
    return pts


def stone(d, x, y, r, base, rnd):
    sh, hi = shade(base, 0.72), light(base, 0.3)
    blob(d, x, y, r, r * 0.75, base, sh, rnd=rnd)
    blob(d, x - r * 0.25, y - r * 0.25, r * 0.4, r * 0.25, hi, rnd=rnd)


def stalk(d, x, y, ang, L, col, w=2):
    x2, y2 = x + math.cos(ang) * L, y + math.sin(ang) * L
    d.line((P(x), P(y), P(x2), P(y2)), fill=shade(col, 0.7) + (255,), width=K * (w + 2))
    d.line((P(x), P(y), P(x2), P(y2)), fill=col + (255,), width=K * w)


def finish(im, name, out):
    a = resize_premult(np.asarray(im), (C, C))
    a = sharpen_alpha(a)
    a = np.dstack([snap_to_palette(a[..., :3], a[..., 3], PAL), a[..., 3]])
    ys, xs = np.nonzero(a[..., 3] > 0)
    Image.fromarray(a, "RGBA").save(out / f"decal_{name}.png")
    print(f"decal_{name}.png nội dung {xs.max() - xs.min() + 1}x{ys.max() - ys.min() + 1}"
          f"{' CHẠM MÉP' if xs.min() == 0 or ys.min() == 0 or xs.max() == C - 1 or ys.max() == C - 1 else ''}")


def scatter(rnd, n, r=95, cx=128, cy=128, ell=0.75):
    for _ in range(n):
        t = rnd.uniform(0, 2 * math.pi)
        rr = r * math.sqrt(rnd.random())
        yield cx + math.cos(t) * rr, cy + math.sin(t) * rr * ell


# ---------------------------------------------------------------- doanh trại Hán
def han_hoofprints(rnd):
    im, d = new()
    col = hexrgb("#A87B2E")
    for i in range(7):
        x = 40 + i * 28 + rnd.uniform(-3, 3)
        y = 128 + (14 if i % 2 else -14) + rnd.uniform(-3, 3)
        # móng ngựa: hình chữ U mở về phía sau (dưới)
        d.arc((P(x - 8), P(y - 9), P(x + 8), P(y + 9)), 150, 390, fill=col + (255,), width=K * 4)
    return im


def han_straw(rnd):
    im, d = new()
    cols = [hexrgb("#E0B23A"), hexrgb("#B9A27E"), hexrgb("#C9A35A")]
    for x, y in scatter(rnd, 70, 90):
        a = rnd.uniform(-0.5, 0.5) + (0 if rnd.random() < 0.6 else math.pi / 2)
        stalk(d, x, y, a, rnd.uniform(14, 26), rnd.choice(cols), 2)
    return im


def han_weapons_dropped(rnd):
    """Mũi tên gãy + giáo rơi trên đất thao trường."""
    im, d = new()
    wood, steel, red = hexrgb("#A0703A"), hexrgb("#9AA3AD"), hexrgb("#B8322A")
    for i in range(5):
        x, y = 50 + i * 38 + rnd.uniform(-6, 6), 90 + rnd.uniform(0, 80)
        a = rnd.uniform(-0.9, 0.9)
        L = rnd.uniform(36, 60)
        stalk(d, x, y, a, L, wood, 2)
        tx, ty = x + math.cos(a) * L, y + math.sin(a) * L
        n = (-math.sin(a), math.cos(a))
        tip = [(P(tx + math.cos(a) * 10), P(ty + math.sin(a) * 10)), (P(tx + n[0] * 4), P(ty + n[1] * 4)), (P(tx - n[0] * 4), P(ty - n[1] * 4))]
        d.polygon(tip, fill=steel + (255,), outline=shade(steel, 0.7) + (255,))
        fx, fy = x + math.cos(a) * 4, y + math.sin(a) * 4
        d.line((P(fx + n[0] * 4), P(fy + n[1] * 4), P(fx - n[0] * 4), P(fy - n[1] * 4)), fill=red + (255,), width=K * 3)
    return im


def han_ruts(rnd):
    im, d = new()
    col = hexrgb("#C9A35A")
    for off in (-22, 22):
        pts = [(P(20 + t * 216), P(128 + off + math.sin(t * 3 + 0.5) * 8)) for t in np.linspace(0, 1, 30)]
        d.line(pts, fill=col + (255,), width=K * 7, joint="curve")
        pts2 = [(x, y - K * 3) for x, y in pts]
        d.line(pts2, fill=hexrgb("#D6AD68") + (255,), width=K * 2)
    return im


# ---------------------------------------------------------------- đồng lúa hoang
def rice_sheaf(rnd):
    """Bó lúa đổ rạp + hạt lúa vương."""
    im, d = new()
    straw = [hexrgb("#E0B23A"), hexrgb("#C9A35A"), hexrgb("#B9A27E")]
    for _ in range(36):
        y = 128 + rnd.uniform(-14, 14)
        a = rnd.uniform(-0.25, 0.25)
        stalk(d, 50 + rnd.uniform(-8, 8), y, a, rnd.uniform(110, 150), rnd.choice(straw), 2)
    tie = hexrgb("#7A5230")
    d.rectangle((P(96), P(108), P(104), P(148)), fill=tie + (255,), outline=shade(tie, 0.7) + (255,), width=K * 2)
    for x, y in scatter(rnd, 30, 40, 200, 128):
        blob(d, x, y, 3, 2, hexrgb("#E8C547"), shade(hexrgb("#E8C547"), 0.7), rnd=rnd)
    return im


def rice_cracked_mud(rnd):
    im, d = new()
    mud = hexrgb("#C9A35A")
    pts = blob(d, 128, 128, 100, 72, mud, rnd=rnd, n=20, jit=0.1)
    crack = hexrgb("#A87B2E")
    for _ in range(9):
        x, y = 128 + rnd.uniform(-50, 50), 128 + rnd.uniform(-30, 30)
        line = [(P(x), P(y))]
        for _ in range(4):
            x += rnd.uniform(-24, 24)
            y += rnd.uniform(-18, 18)
            if ((x - 128) / 92) ** 2 + ((y - 128) / 66) ** 2 > 1:
                break
            line.append((P(x), P(y)))
        if len(line) > 1:
            d.line(line, fill=crack + (255,), width=K * 3)
    return im


def rice_burnt_stubble(rnd):
    """Gốc rạ cháy đen + tro (ruộng bị đốt)."""
    im, d = new()
    ash = hexrgb("#6E6A62")
    blob(d, 128, 128, 96, 66, shade(ash, 0.9, 0), rnd=rnd, n=18)
    blob(d, 120, 124, 70, 46, hexrgb("#2B2A30"), rnd=rnd, n=16)
    for x, y in scatter(rnd, 40, 80, ell=0.6):
        stalk(d, x, y, -math.pi / 2 + rnd.uniform(-0.5, 0.5), rnd.uniform(6, 12), hexrgb("#2B2321"), 2)
    for x, y in scatter(rnd, 10, 60, ell=0.6):
        blob(d, x, y, 2.5, 2, hexrgb("#FF7A2A"), rnd=rnd)
    return im


# ---------------------------------------------------------------- đầm lầy
def swamp_duckweed(rnd):
    im, d = new()
    g = hexrgb("#708A40")
    for x, y in scatter(rnd, 55, 90):
        blob(d, x, y, rnd.uniform(4, 8), rnd.uniform(3, 6), rnd.choice([g, hexrgb("#5E8F45"), hexrgb("#829F3F")]), shade(g, 0.7), rnd=rnd)
    for x, y in list(scatter(rnd, 5, 70)):
        r = rnd.uniform(13, 18)
        lp = hexrgb("#5E8F45")
        d.pieslice((P(x - r), P(y - r * 0.7), P(x + r), P(y + r * 0.7)), 20, 340, fill=lp + (255,), outline=shade(lp, 0.7) + (255,), width=K * 2)
    return im


def swamp_mud_puddle(rnd):
    im, d = new()
    mud = hexrgb("#5A4632")
    blob(d, 128, 128, 100, 64, mud, rnd=rnd, n=18)
    w = hexrgb("#5E6670")
    blob(d, 128, 126, 70, 40, w, rnd=rnd, n=16)
    for x, y in scatter(rnd, 7, 50, ell=0.5):
        r = rnd.uniform(3, 6)
        d.ellipse((P(x - r), P(y - r), P(x + r), P(y + r)), outline=light(w, 0.35) + (255,), width=K * 2)
    d.arc((P(80), P(110), P(150), P(130)), 200, 330, fill=light(w, 0.35) + (255,), width=K * 2)
    return im


def swamp_branches(rnd):
    im, d = new()
    wood = hexrgb("#5A4632")
    for _ in range(6):
        x, y = 128 + rnd.uniform(-70, 40), 128 + rnd.uniform(-50, 50)
        a = rnd.uniform(-0.6, 0.6)
        L = rnd.uniform(50, 90)
        stalk(d, x, y, a, L, wood, 4)
        for k in range(2):
            t = rnd.uniform(0.3, 0.8)
            stalk(d, x + math.cos(a) * L * t, y + math.sin(a) * L * t, a + rnd.choice([-1, 1]) * 0.8, L * 0.3, wood, 2)
    for x, y in scatter(rnd, 10, 80):
        blob(d, x, y, 5, 3, hexrgb("#5F7838"), rnd=rnd)
    return im


# ---------------------------------------------------------------- rừng phù chú
def talisman_papers(rnd):
    """Giấy bùa rơi vãi (vàng phù, nét chu sa)."""
    im, d = new()
    paper, ink = hexrgb("#E8C547"), hexrgb("#B8322A")
    for x, y in scatter(rnd, 9, 85):
        a = rnd.uniform(-1.2, 1.2)
        w, h = 12, 30
        ca, sa = math.cos(a), math.sin(a)
        corners = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        pts = [(P(x + cx * ca - cy * sa), P(y + cx * sa + cy * ca)) for cx, cy in corners]
        d.polygon(pts, fill=paper + (255,), outline=shade(paper, 0.7) + (255,), width=K * 2)
        for k in range(3):
            yy = -h / 2 + 6 + k * 8
            p1 = (P(x + (-3) * ca - yy * sa), P(y + (-3) * sa + yy * ca))
            p2 = (P(x + 3 * ca - (yy + 3) * sa), P(y + 3 * sa + (yy + 3) * ca))
            d.line((p1, p2), fill=ink + (255,), width=K * 2)
    return im


def talisman_rune_circle(rnd):
    """Vòng trận phù tím vẽ trên đất (bát quái quẻ vạch, không âm dương)."""
    im, d = new()
    c, dark = hexrgb("#B36BFF"), hexrgb("#5A2E8F")
    for r, col, w in ((96, dark, 6), (96, c, 3), (70, dark, 5), (70, c, 2)):
        d.ellipse((P(128 - r), P(128 - r * 0.62), P(128 + r), P(128 + r * 0.62)), outline=col + (255,), width=K * w)
    # 8 quẻ vạch giữa 2 vòng
    for i in range(8):
        t = 2 * math.pi * i / 8
        x, y = 128 + math.cos(t) * 83, 128 + math.sin(t) * 83 * 0.62
        for k in range(3):
            broken = (i >> k) & 1
            yy = y - 5 + k * 5
            if broken:
                d.line((P(x - 7), P(yy), P(x - 2), P(yy)), fill=c + (255,), width=K * 2)
                d.line((P(x + 2), P(yy), P(x + 7), P(yy)), fill=c + (255,), width=K * 2)
            else:
                d.line((P(x - 7), P(yy), P(x + 7), P(yy)), fill=c + (255,), width=K * 2)
    f = ImageFont.truetype(FONT, P(40))
    d.text((P(128), P(128)), "符", font=f, fill=c + (255,), anchor="mm", stroke_width=K * 2, stroke_fill=dark + (255,))
    return im


def talisman_mushrooms(rnd):
    """Nấm tím phát quang mọc cụm."""
    im, d = new()
    cap, stem = hexrgb("#5A2E8F"), hexrgb("#D8D2C4")
    for x, y in sorted(scatter(rnd, 9, 70), key=lambda p: p[1]):
        s = rnd.uniform(0.7, 1.2)
        d.rectangle((P(x - 2.5 * s), P(y - 10 * s), P(x + 2.5 * s), P(y)), fill=stem + (255,), outline=shade(stem, 0.7) + (255,), width=K * 2)
        d.pieslice((P(x - 10 * s), P(y - 17 * s), P(x + 10 * s), P(y - 3 * s)), 180, 360, fill=cap + (255,), outline=shade(cap, 0.7) + (255,), width=K * 2)
        d.ellipse((P(x - 4 * s), P(y - 14 * s), P(x - 1 * s), P(y - 12 * s)), fill=hexrgb("#B36BFF") + (255,))
    return im


def talisman_ash(rnd):
    """Tro bùa cháy (quỷ binh giấy bị chém)."""
    im, d = new()
    ash = hexrgb("#6E6A62")
    for x, y in scatter(rnd, 40, 90):
        blob(d, x, y, rnd.uniform(3, 7), rnd.uniform(2, 5), rnd.choice([ash, hexrgb("#2B2A30"), hexrgb("#5E6670")]), rnd=rnd)
    for x, y in scatter(rnd, 6, 60):
        blob(d, x, y, 6, 4, hexrgb("#E8C547"), hexrgb("#2B2321"), rnd=rnd, jit=0.35)
    return im


# ---------------------------------------------------------------- thành Quảng Tông
def gz_rubble(rnd):
    im, d = new()
    for x, y in scatter(rnd, 16, 85):
        stone(d, x, y, rnd.uniform(5, 13), rnd.choice([hexrgb("#D8C3A0"), hexrgb("#C9A35A"), hexrgb("#B7AFA0")]), rnd)
    return im


def gz_yellow_scarves(rnd):
    """Khăn vàng rơi trên đất (quân Khăn Vàng tháo chạy)."""
    im, d = new()
    cloth = hexrgb("#E0B23A")
    for x, y in scatter(rnd, 4, 70):
        a = rnd.uniform(0, math.pi)
        pts = []
        for i in range(12):
            t = i / 11
            px = (t - 0.5) * 60
            py = math.sin(t * 6 + a) * 6
            pts.append((px, py))
        ca, sa = math.cos(a), math.sin(a)
        top = [(P(x + px * ca - (py - 5) * sa), P(y + px * sa + (py - 5) * ca)) for px, py in pts]
        bot = [(P(x + px * ca - (py + 5) * sa), P(y + px * sa + (py + 5) * ca)) for px, py in pts[::-1]]
        d.polygon(top + bot, fill=cloth + (255,), outline=shade(cloth, 0.7) + (255,), width=K * 2)
        d.line(top, fill=light(cloth, 0.35) + (255,), width=K * 2)
    return im


def gz_cracks(rnd):
    im, d = new()
    col = hexrgb("#A87B2E")
    for _ in range(4):
        x, y = 128 + rnd.uniform(-20, 20), 128 + rnd.uniform(-20, 20)
        a = rnd.uniform(0, 2 * math.pi)
        line = [(P(x), P(y))]
        for k in range(6):
            a += rnd.uniform(-0.7, 0.7)
            x += math.cos(a) * 16
            y += math.sin(a) * 12
            line.append((P(x), P(y)))
            if rnd.random() < 0.4:
                b = a + rnd.choice([-1, 1]) * 0.9
                d.line((line[-1], (P(x + math.cos(b) * 12), P(y + math.sin(b) * 9))), fill=col + (255,), width=K * 2)
        d.line(line, fill=col + (255,), width=K * 3)
    return im


SETS = {
    "han_camp": [han_hoofprints, han_straw, han_weapons_dropped, han_ruts],
    "rice_field": [rice_sheaf, rice_cracked_mud, rice_burnt_stubble],
    "swamp": [swamp_duckweed, swamp_mud_puddle, swamp_branches],
    "talisman_forest": [talisman_papers, talisman_rune_circle, talisman_mushrooms, talisman_ash],
    "guangzong": [gz_rubble, gz_yellow_scarves, gz_cracks],
}

if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for biome, fns in SETS.items():
        for i, fn in enumerate(fns):
            short = fn.__name__.split("_", 1)[1]
            if biome == "talisman_forest":
                short = fn.__name__.split("_", 1)[1]
            finish(fn(random.Random(2184 + i)), f"{biome}_{short}", out)
