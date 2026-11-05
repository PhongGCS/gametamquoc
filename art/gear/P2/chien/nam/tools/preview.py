"""
gear/tools/preview.py — ảnh duyệt giáp theo phẩm (M0: P3 Thiết Giáp, Mãnh Tướng nam).

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/tools/preview.py

Ra (trong art/gear/):
  preview_p3_chien_nam.png   lưới hướng × tư thế (bản chuẩn có mũ + đao), cột hero cũ, hàng minh hoạ 3 lớp + đao
  preview/hero_chien_nam_p2_<dir>_<anim>.gif, preview/hero_chien_nam_p2_nohelm_<dir>_walk.gif
  preview_overlay_p3.png     viền sheet cũ (đỏ) chồng lên sheet mới, vạch đáy y=119, chấm pivot (64,119)
In số đo: đáy idle, lệch tâm khối thân, IoU thân cũ/mới; kiểm tra §10 trên gear/sprites/*.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

A = Path(__file__).resolve().parents[5]   # art/
ROOT = A.parent
sys.path.insert(0, str(A / "tools"))
from process_sprite import palette_from_style_guide  # noqa: E402

C = 128
ROWS = [("idle", 4), ("walk", 6), ("attack", 6), ("cast", 6), ("hurt", 2), ("die", 6), ("gather", 4),
        ("ride_idle", 4), ("ride_walk", 6)]
RI = {n: i for i, (n, _) in enumerate(ROWS)}
import os as _os
# hướng nào có ảnh nguồn thì làm (P2 nam: side chờ vẽ lại) — đặt P2_DIRS="down,side,up" để ép
DIRS = tuple(_os.environ.get("P2_DIRS", "down,side,up").split(","))
GRASS = (0x7D, 0xB3, 0x5A, 255)
S = A / "gear/P2/chien/nam/sprites"
SH = A / "gear/sprites"            # lớp tóc dùng chung (M0)
G = A / "gear/P2/chien/nam/work/godot"
NECK_Y = 70          # 1x: dưới đường này = thân (bỏ đầu / mũ)


def L(p):
    return Image.open(p).convert("RGBA")


def cell(sheet, anim, f):
    r = RI[anim]
    return sheet.crop((f * C, r * C, (f + 1) * C, (r + 1) * C))


def on_grass(im):
    bg = Image.new("RGBA", im.size, GRASS)
    bg.alpha_composite(im)
    return bg


def stack(*ims):
    out = ims[0].copy()
    for i in ims[1:]:
        out.alpha_composite(i)
    return out


def sheets(d):
    return {
        "dao": L(G / "hero_chien_nam_p2dao" / f"hero_chien_nam_p2dao_{d}.png"),
        "base": L(S / f"hero_chien_nam_p2_{d}.png"),
        "helm": L(S / f"helm_chien_p2_{d}.png"),
        "hair": L(SH / f"hair_chien_nam_{d}.png"),
        "old": L(ROOT / f"client/assets/sprites/hero_chien_nam_{d}.png"),
    }


def label(d, xy, t):   # nhãn ASCII (font mặc định PIL không có dấu tiếng Việt)
    d.text(xy, t, fill=(42, 26, 18, 255))


def preview_grid():
    poses = [("idle", 0), ("walk", 2), ("attack", 4), ("cast", 3), ("die", 5), ("ride_walk", 2)]
    k = 2
    cw = C * k
    W = cw * (len(poses) + 1)
    H = 20 + cw * 3 + 20 + cw
    out = Image.new("RGBA", (W, H), (240, 234, 220, 255))
    dr = ImageDraw.Draw(out)
    label(dr, (6, 4), "old idle#0")
    for i, (a, f) in enumerate(poses):
        label(dr, (cw * (i + 1) + 6, 4), f"{a}#{f}")
    for r, d in enumerate(DIRS):
        sh = sheets(d)
        y = 20 + r * cw
        out.paste(on_grass(cell(sh["old"], "idle", 0)).resize((cw, cw), Image.NEAREST), (0, y))
        for i, (a, f) in enumerate(poses):
            out.paste(on_grass(cell(sh["dao"], a, f)).resize((cw, cw), Image.NEAREST), (cw * (i + 1), y))
        label(dr, (4, y + 4), d)
    # hàng lớp tách (hướng down, idle#0)
    sh = sheets("down")
    y = 20 + 3 * cw + 20
    label(dr, (6, y - 16), "layers (down idle#0): armor | armor+helm | armor+hair | helm only | hair only | weapon_dao_p2")
    b, h, hr = (cell(sh[x], "idle", 0) for x in ("base", "helm", "hair"))
    tiles = [b, stack(b, h), stack(b, hr), h, hr]
    for i, t in enumerate(tiles):
        out.paste(on_grass(t).resize((cw, cw), Image.NEAREST), (cw * i, y))
    w = L(A / "gear/work/rgba/weapon_dao_p2.png")          # đao P1 (bản phác M1, chưa xuất sprite): thu về cao 89 px
    w = w.resize((max(1, round(w.width * 89 / w.height)), 89), Image.LANCZOS)
    wt = Image.new("RGBA", (C, C), (0, 0, 0, 0))
    wt.alpha_composite(w, ((C - w.width) // 2, (C - w.height) // 2))
    out.paste(on_grass(wt).resize((cw, cw), Image.NEAREST), (cw * 5, y))
    out.convert("RGB").save(A / "gear/P2/chien/nam/preview_chien_nam_p2.png")


def gifs():
    pd = A / "gear/P2/chien/nam/preview"
    pd.mkdir(exist_ok=True)
    n = 0
    for d in DIRS:
        sh = sheets(d)
        for a, nf in ROWS:
            fps = 12 if a in ("attack", "cast") else 10
            fr = [on_grass(cell(sh["dao"], a, f)).resize((C * 3, C * 3), Image.NEAREST).convert("RGB")
                  for f in range(nf)]
            fr[0].save(pd / f"hero_chien_nam_p2_{d}_{a}.gif", save_all=True, append_images=fr[1:],
                       duration=round(1000 / fps), loop=0)
            n += 1
        fr = [on_grass(stack(cell(sh["base"], "walk", f), cell(sh["hair"], "walk", f)))
              .resize((C * 3, C * 3), Image.NEAREST).convert("RGB") for f in range(6)]
        fr[0].save(pd / f"hero_chien_nam_p2_nohelm_{d}_walk.gif", save_all=True, append_images=fr[1:],
                   duration=100, loop=0)
        n += 1
    print(f"GIF: {n} file trong gear/preview/")


def edge(mask):
    return mask & ~ndimage.binary_erosion(mask)


def overlay():
    frames = [("idle", 0), ("walk", 3), ("attack", 4), ("die", 5)]
    k = 3
    cw = C * k
    out = Image.new("RGBA", (cw * len(frames), 20 + cw * 3), (240, 234, 220, 255))
    dr = ImageDraw.Draw(out)
    for i, (a, f) in enumerate(frames):
        label(dr, (cw * i + 6, 4), f"{a}#{f}  (red = old sheet outline)")
    print("\nSo cũ/mới (thân = y ≥ %d, so bản có vũ khí p2dao với sheet cũ):" % NECK_Y)
    for r, d in enumerate(DIRS):
        sh = sheets(d)
        new = stack(sh["base"], sh["helm"])
        for i, (a, f) in enumerate(frames):
            o = np.asarray(cell(sh["old"], a, f))[..., 3] > 0
            im = on_grass(cell(new, a, f))
            px = np.asarray(im).copy()
            px[edge(o)] = (230, 30, 30, 255)
            t = Image.fromarray(px).resize((cw, cw), Image.NEAREST)
            td = ImageDraw.Draw(t)
            td.line([(0, 119 * k + k // 2), (cw, 119 * k + k // 2)], fill=(255, 255, 255, 255), width=1)
            cx, cy = 64 * k + k // 2, 119 * k + k // 2
            td.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(30, 60, 230, 255))
            out.paste(t, (cw * i, 20 + r * cw))
        label(dr, (4, 20 + r * cw + 4), d)
        # số đo
        bots_new, bots_old, shifts, ious = [], [], [], []
        for a, nf in ROWS:
            for f in range(nf):
                o = np.asarray(cell(sh["old"], a, f))[..., 3] > 0
                nb = np.asarray(cell(sh["dao"], a, f))[..., 3] > 0
                if a == "idle":
                    bots_old.append(int(np.nonzero(o.any(1))[0].max()))
                    full = np.asarray(cell(stack(sh["base"], sh["helm"]), a, f))[..., 3] > 0
                    bots_new.append(int(np.nonzero(full.any(1))[0].max()))
                ob, nbb = o.copy(), nb.copy()
                ob[:NECK_Y], nbb[:NECK_Y] = False, False
                if ob.sum() and nbb.sum():
                    co, cn = ndimage.center_of_mass(ob), ndimage.center_of_mass(nbb)
                    shifts.append(((a, f), float(np.hypot(co[0] - cn[0], co[1] - cn[1]))))
                    ious.append(((a, f), (ob & nbb).sum() / (ob | nbb).sum()))
        smax = max(shifts, key=lambda t: t[1])
        imin = min(ious, key=lambda t: t[1])
        print(f"  {d}: đáy idle cũ {sorted(set(bots_old))} mới {sorted(set(bots_new))}; "
              f"lệch tâm thân TB {np.mean([s for _, s in shifts]):.2f}px, max {smax[1]:.2f}px ({smax[0][0]}#{smax[0][1]}); "
              f"IoU thân TB {np.mean([v for _, v in ious]):.3f}, min {imin[1]:.3f} ({imin[0][0]}#{imin[0][1]})")
    out.convert("RGB").save(A / "gear/P2/chien/nam/preview_overlay_chien_nam_p2.png")


def check10():
    pal = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
    print("\nKiểm tra §10 (gear/sprites):")
    for p in sorted(S.glob("*.png")):
        im = np.asarray(L(p))
        op = im[..., 3] > 0
        bad = sum(1 for c in map(tuple, im[op][:, :3]) if c not in pal)
        msg = f"  {p.name}: màu ngoài §6 = {bad}"
        if "@2x" not in p.name and not p.name.startswith("weapon"):
            touch = []
            for r, (a, nf) in enumerate(ROWS):
                for f in range(nf):
                    c = im[r * C:(r + 1) * C, f * C:(f + 1) * C, 3] > 0
                    if c.any() and (c[0].any() or c[-1].any() or c[:, 0].any() or c[:, -1].any()):
                        touch.append(f"{a}#{f}")
            msg += f", chạm mép: {touch or 'không'}"
            if p.name.startswith("hero_"):
                d = p.stem.split("_")[-1]
                full = np.asarray(stack(L(p), L(S / f"helm_chien_p2_{d}.png")))
                bots = {int(np.nonzero(full[:C, f * C:(f + 1) * C, 3].any(1))[0].max()) for f in range(4)}
                msg += f", đáy idle (giáp+mũ) {sorted(bots)}"
        print(msg)


if __name__ == "__main__":
    preview_grid()
    gifs()
    overlay()
    check10()
