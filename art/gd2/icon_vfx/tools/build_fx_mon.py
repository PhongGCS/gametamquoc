"""
art/gd2/icon_vfx/tools/build_fx_mon.py — dựng fx_mon_* (bản sao build_vfx.py của art/vfx, đổi nguồn/đích).

Chạy (từ thư mục gốc server-hero-tam-quoc):
  uv run --python 3.12 --with pillow --with numpy --with scipy \
    python art/gd2/icon_vfx/tools/build_fx_mon.py [tên_fx ...]

Ra:
  art/gd2/icon_vfx/sprites/fx_<tên>.png      (1x — bản giao)
  art/gd2/icon_vfx/sprites/fx_<tên>@2x.png
  art/gd2/icon_vfx/preview/fx_<tên>.gif      (ghép trên cỏ + hero, cộng sáng như client)
  art/gd2/icon_vfx/preview/contact_sheet.png
  art/gd2/icon_vfx/preview/checks.json
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from effects_mon import EFFECTS  # noqa: E402  (đặt sys.path tới art/vfx/tools)
from vfx_lib import ROOT, Canvas, downsample, ramp, reference_set, render  # noqa: E402

OUT = ROOT / "art" / "gd2" / "icon_vfx" / "sprites"
PRE = ROOT / "art" / "gd2" / "icon_vfx" / "preview"
FPS = 12
BODY_OFF = 48


def build(name):
    fn, cw, ch, n, el, anchor, loop, extra = EFFECTS[name]
    L2 = []
    for i in range(n):
        cv = Canvas(cw, ch, 2)
        fn(i, cv)
        raw = cv.L.copy()
        cv.edge_fade(extra.get("edge", 4.0), extra.get("top"))
        L2.append((cv.L, raw))
    img2 = render([l for l, _ in L2], el)
    img1 = render([downsample(l) for l, _ in L2], el)
    raw1 = render([downsample(r) for _, r in L2], el)
    Image.fromarray(img2, "RGBA").save(OUT / f"{name}@2x.png", optimize=True)
    Image.fromarray(img1, "RGBA").save(OUT / f"{name}.png", optimize=True)
    return img1, raw1


def check(name, img, raw, ref, elset):
    fn, cw, ch, n, el, anchor, loop, extra = EFFECTS[name]
    h, w = img.shape[:2]
    a = img[..., 3]
    vis = a > 0
    rgb = img[..., :3][vis]
    keys = set(map(tuple, rgb.tolist()))
    off_ref = int(sum(1 for c in map(tuple, rgb.tolist()) if c not in ref)) if keys - ref else 0
    off_el = int(sum(1 for c in map(tuple, rgb.tolist()) if c not in elset)) if keys - elset else 0
    border = []
    raw_border = []
    for i in range(n):
        for src, dst in ((a, border), (raw[..., 3], raw_border)):
            c = src[:, i * cw:(i + 1) * cw].astype(int)
            ring = np.concatenate([c[0], c[-1], c[:, 0], c[:, -1]])
            dst.append(int(ring.max()))
    per_frame_cov = []
    per_frame_mean = []
    for i in range(n):
        c = a[:, i * cw:(i + 1) * cw]
        per_frame_cov.append(round(float((c > 0).mean()), 3))
        per_frame_mean.append(round(float(c.mean() / 255), 3))
    res = {
        "size": [w, h], "expect": [cw * n, ch], "size_ok": [w, h] == [cw * n, ch], "frames": n,
        "element": el, "anchor": anchor, "loop": loop,
        "visible_px": int(vis.sum()), "off_palette_ref": off_ref, "off_palette_element": off_el,
        "colors_used": sorted("#%02X%02X%02X" % c for c in keys),
        "border_alpha_max": max(border), "border_alpha_max_before_fade": max(raw_border),
        "max_alpha": int(a.max()), "coverage": per_frame_cov, "mean_alpha": per_frame_mean,
    }
    if loop and n > 1:
        f0 = img[:, :cw].astype(int)
        fl = img[:, (n - 1) * cw:].astype(int)
        f1 = img[:, cw:2 * cw].astype(int)
        res["loop_last_to_first_mean_dalpha"] = round(float(np.abs(fl[..., 3] - f0[..., 3]).mean()), 2)
        res["loop_step_mean_dalpha"] = round(float(np.abs(f1[..., 3] - f0[..., 3]).mean()), 2)
    return res


# ---------------------------------------------------------------- preview
def grass_bg(w, h):
    g = Image.open(ROOT / "art/map/sprites/terrain_grass.png").convert("RGB")
    bg = Image.new("RGB", (w, h))
    for y in range(0, h, g.height):
        for x in range(0, w, g.width):
            bg.paste(g, (x, y))
    return np.asarray(bg, float)


HERO = Image.open(ROOT / "art/buoc2/sprites/hero_chien_nam_down.png").convert("RGBA").crop((0, 0, 128, 128))


def add_fx(base, frame, cx, cy):
    """Cộng sáng (BLEND_MODE_ADD của Godot: dst + src.rgb*src.a), tâm ô tại (cx, cy)."""
    h, w = frame.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    H, W = base.shape[:2]
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0 = max(0, x0), max(0, y0)
    dx1, dy1 = min(W, x0 + w), min(H, y0 + h)
    if dx1 <= dx0 or dy1 <= dy0:
        return
    f = frame[sy0:sy0 + dy1 - dy0, sx0:sx0 + dx1 - dx0].astype(float)
    base[dy0:dy1, dx0:dx1] = np.clip(base[dy0:dy1, dx0:dx1] + f[..., :3] * (f[..., 3:] / 255), 0, 255)


def paste_hero(base, fx, fy):
    im = Image.fromarray(base.astype(np.uint8))
    rgba = im.convert("RGBA")
    rgba.alpha_composite(HERO, (int(fx - 64), int(fy - 120)))
    return np.asarray(rgba.convert("RGB"), float)


def scene(name, frame_img, w, h, fx, fy):
    fn, cw, ch, n, el, anchor, loop, extra = EFFECTS[name]
    base = paste_hero(grass_bg(w, h), fx, fy)
    if anchor == "ground":
        add_fx(base, frame_img, fx, fy)
    elif anchor == "body":
        ox = 46 if name == "fx_slash" else 0
        add_fx(base, frame_img, fx + ox, fy - BODY_OFF)
    else:
        add_fx(base, frame_img, fx + 40 + cw / 2, fy - 50)
    return base


def preview(name, img):
    fn, cw, ch, n, el, anchor, loop, extra = EFFECTS[name]
    frames = [img[:, i * cw:(i + 1) * cw] for i in range(n)]
    if anchor == "proj":
        w, h = max(260, cw + 200), max(200, ch + 120)
        fx, fy = 90, h // 2 + 60
    else:
        w, h = max(cw, 192) + 64, max(ch, 192) + 64
        fx, fy = w // 2, (h // 2 + (BODY_OFF if anchor == "body" else 0))
    seq = [scene(name, f, w, h, fx, fy) for f in frames]
    if loop:
        seq = seq * max(1, 12 // n)
    else:
        seq = seq + [paste_hero(grass_bg(w, h), fx, fy)] * 4
    ims = [Image.fromarray(s.astype(np.uint8)) for s in seq]
    ims[0].save(PRE / f"{name}.gif", save_all=True, append_images=ims[1:], duration=int(1000 / FPS), loop=0)


def strip(name, img):
    """dải frame 2x trên nền cỏ (cộng sáng) + nền tối, để duyệt từng frame."""
    fn, cw, ch, n, el, anchor, loop, extra = EFFECTS[name]
    rows = []
    for bg in ("grass", "dark"):
        if bg == "grass":
            base = grass_bg(cw * n + 2 * (n - 1), ch)
        else:
            base = np.zeros((ch, cw * n + 2 * (n - 1), 3)) + np.array([30, 22, 18])
        for i in range(n):
            add_fx(base, img[:, i * cw:(i + 1) * cw], i * (cw + 2) + cw / 2, ch / 2)
        rows.append(base)
    im = Image.fromarray(np.concatenate(rows, 0).astype(np.uint8))
    im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    im.save(PRE / f"strip_{name}.png")


def contact_sheet(imgs):
    TH = 96
    LABEL = 150
    maxn = max(EFFECTS[k][3] for k in imgs)
    W = LABEL + maxn * (TH + 4)
    H = len(imgs) * (TH + 6) + 6
    sheet = Image.new("RGB", (W, H), (30, 22, 18))
    g = Image.open(ROOT / "art/map/sprites/terrain_grass.png").convert("RGB")
    dr = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 13)
    except OSError:
        font = ImageFont.load_default()
    for r, (name, img) in enumerate(imgs.items()):
        fn, cw, ch, n, el, anchor, loop, extra = EFFECTS[name]
        y = 6 + r * (TH + 6)
        dr.text((6, y + 30), f"{name}\n{cw}x{ch} x{n} {el}", fill=(234, 217, 181), font=font)
        for i in range(n):
            fr = img[:, i * cw:(i + 1) * cw]
            bg = np.asarray(g.crop((0, 0, cw, ch)) if cw <= 512 else g, float)
            add_fx(bg, fr, cw / 2, ch / 2)
            t = Image.fromarray(bg.astype(np.uint8))
            s = TH / max(cw, ch)
            t = t.resize((max(1, int(cw * s)), max(1, int(ch * s))), Image.LANCZOS)
            sheet.paste(t, (LABEL + i * (TH + 4) + (TH - t.width) // 2, y + (TH - t.height) // 2))
    sheet.save(PRE / "fx_contact_sheet.png")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    PRE.mkdir(parents=True, exist_ok=True)
    names = sys.argv[1:] or list(EFFECTS)
    ref = reference_set()
    results = {}
    imgs = {}
    for name in names:
        el = EFFECTS[name][4]
        elset = {tuple(int(v) for v in c) for c in ramp(el)}
        assert elset <= ref, (name, elset - ref)
        img, raw = build(name)
        imgs[name] = img
        results[name] = check(name, img, raw, ref, elset)
        preview(name, img)
        strip(name, img)
        r = results[name]
        print(f"{name:15s} {r['size'][0]}x{r['size'][1]} ok={r['size_ok']} off_ref={r['off_palette_ref']} "
              f"border={r['border_alpha_max']} (raw {r['border_alpha_max_before_fade']}) cov={r['coverage']}"
              + (f" loopΔ={r['loop_last_to_first_mean_dalpha']}/{r['loop_step_mean_dalpha']}" if 'loop_last_to_first_mean_dalpha' in r else ""))
    if len(names) == len(EFFECTS):
        contact_sheet(imgs)
        (PRE / "fx_checks.json").write_text(json.dumps(results, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
