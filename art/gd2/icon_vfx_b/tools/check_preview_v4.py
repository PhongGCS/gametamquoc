"""art/gd2/icon_vfx_b/tools/check_preview_v4.py — kiểm §10 (cỡ, 0 màu ngoài §6, mép ô, đốm rời icon)
+ ảnh duyệt preview_icon_vfx_v4.png (fx từng frame phóng to: trên cỏ cộng sáng ADD như client + trộn thường MIX;
icon 1x/2x trên ô túi đồ) + GIF + sprites_entries.json."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

H = Path(__file__).resolve().parent
NV = H.parent
ART = NV.parents[1]
ROOT = ART.parent
sys.path.insert(0, str(ART / "tools"))
from process_sprite import palette_from_style_guide  # noqa: E402

SP = NV / "sprites"
PAL = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
FX = {"fx_mon_lao_moc": (96, 24, 4), "fx_mon_kim_phu_no": (192, 192, 12)}
ICONS = ["icon_rang_ca_sau", "icon_vo_ruou"]

res = {}
for name in list(FX) + ICONS:
    a = np.asarray(Image.open(SP / f"{name}.png").convert("RGBA")).astype(int)
    m = a[..., 3] > 0
    off = int(sum(1 for p in map(tuple, a[m][:, :3]) if p not in PAL))
    cw, ch, n = FX.get(name, (64, 64, 1))
    edge = []
    for i in range(n):
        c = a[:, i * cw:(i + 1) * cw, 3]
        edge.append(int(max(c[0].max(), c[-1].max(), c[:, 0].max(), c[:, -1].max())))
    r = dict(size=[a.shape[1], a.shape[0]], expect=[cw * n, ch], off_palette=off, edge_alpha_max=max(edge),
             colors=len({tuple(p) for p in a[m][:, :3]}))
    if name in ICONS:
        lab, k = ndimage.label(a[..., 3] > 40)
        r["pieces"] = int(k)
    res[name] = r
    print(name, r)
(NV / "checks_v4.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))

# ---------- ảnh duyệt
grass = Image.open(ROOT / "art/map/sprites/terrain_grass.png").convert("RGB")


def tile(w, h):
    bg = Image.new("RGB", (w, h))
    for y in range(0, h, grass.height):
        for x in range(0, w, grass.width):
            bg.paste(grass, (x, y))
    return np.asarray(bg, float)


def comp(bg, fr, mode):
    f = fr.astype(float)
    al = f[..., 3:] / 255
    if mode == "add":
        return np.clip(bg + f[..., :3] * al, 0, 255)
    return bg * (1 - al) + f[..., :3] * al


rows = []
LBL = 18
for name, (cw, ch, n) in FX.items():
    img = np.asarray(Image.open(SP / f"{name}.png").convert("RGBA"))
    z = 4 if ch < 64 else 1
    for mode in ("add", "mix"):
        strip = []
        for i in range(n):
            fr = img[:, i * cw:(i + 1) * cw]
            t = Image.fromarray(comp(tile(cw, ch), fr, mode).astype(np.uint8)).resize((cw * z, ch * z), Image.NEAREST)
            strip.append(np.asarray(t))
            strip.append(np.zeros((ch * z, 4, 3), np.uint8) + 30)
        rows.append((f"{name}  {cw}x{ch} x{n} @12fps  [{mode.upper()}{' x4' if z > 1 else ''}]", np.concatenate(strip, 1)))
# icon trên ô túi đồ (nền gỗ) 1x và 2x
WOOD, OLC, BGC = (0x5A, 0x3A, 0x22), (0x2A, 0x1A, 0x12), (0x1E, 0x16, 0x12)
ic = Image.new("RGB", (560, 160), BGC)
d = ImageDraw.Draw(ic)
x = 8
for nm in ICONS:
    im = Image.open(SP / f"{nm}.png").convert("RGBA")
    for s in (1, 2):
        box = 64 * s + 12 * s
        d.rectangle((x, 8, x + box - 1, 8 + box - 1), fill=OLC)
        d.rectangle((x + 2, 10, x + box - 3, 8 + box - 3), fill=WOOD)
        d.rectangle((x + 3, 11, x + box - 4, 8 + box - 4), outline=(0xE8, 0xE4, 0xD8), width=2)
        t = im.resize((64 * s, 64 * s), Image.NEAREST)
        ic.paste(t, (x + 6 * s, 8 + 6 * s), t)
        x += box + 10
rows.append(("icon_rang_ca_sau / icon_vo_ruou  1x + 2x (o tui do)", np.asarray(ic)))

W = max(r.shape[1] for _, r in rows) + 16
Ht = sum(r.shape[0] + LBL + 8 for _, r in rows) + 8
sheet = Image.new("RGB", (W, Ht), (30, 22, 18))
dr = ImageDraw.Draw(sheet)
y = 8
for lbl, r in rows:
    dr.text((8, y), lbl, fill=(234, 217, 181))
    sheet.paste(Image.fromarray(r.astype(np.uint8)), (8, y + LBL))
    y += r.shape[0] + LBL + 8
sheet.save(NV / "preview_icon_vfx_v4.png")

# GIF cạnh hero (ADD như client)
HERO = Image.open(ROOT / "art/buoc2/sprites/hero_chien_nam_down.png").convert("RGBA").crop((0, 0, 128, 128))
for name, (cw, ch, n) in FX.items():
    img = np.asarray(Image.open(SP / f"{name}.png").convert("RGBA"))
    w, h = (300, 160) if ch < 64 else (320, 300)
    hx_, hy = (60, 130) if ch < 64 else (60, 190)
    frames = []
    for k in range(12 if n < 12 else n + 4):
        base = Image.fromarray(tile(w, h).astype(np.uint8)).convert("RGBA")
        base.alpha_composite(HERO, (hx_ - 64, hy - 120))
        b = np.asarray(base.convert("RGB"), float)
        if k < n or n < 12:
            fr = img[:, (k % n) * cw:(k % n + 1) * cw]
            if ch < 64:
                cx, cy = 90 + k * 14, hy - 50
            else:
                cx, cy = 200, hy
            x0, y0 = int(cx - cw / 2), int(cy - ch / 2)
            b[y0:y0 + ch, x0:x0 + cw] = comp(b[y0:y0 + ch, x0:x0 + cw], fr, "mix" if ch < 64 else "add")
        frames.append(Image.fromarray(b.astype(np.uint8)))
    frames[0].save(NV / f"{name}.gif", save_all=True, append_images=frames[1:], duration=83, loop=0)

# sprites_entries.json
ent = {
    "fx_mon_lao_moc": {"cell": [96, 24], "pivot": [48, 12], "frames": 4, "fps": 12},
    "fx_mon_kim_phu_no": {"cell": [192, 192], "pivot": [96, 96], "frames": 12, "fps": 12},
    "icon_rang_ca_sau": {"cell": [64, 64], "pivot": [32, 32]},
    "icon_vo_ruou": {"cell": [64, 64], "pivot": [32, 32]},
}
(NV / "sprites_entries.json").write_text(json.dumps(ent, indent=1, ensure_ascii=False))
print("preview ok")
