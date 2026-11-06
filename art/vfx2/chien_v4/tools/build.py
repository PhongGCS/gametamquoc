"""Dựng sprite skill v4 Mãnh Tướng (chém lửa): sprites/ (1x + @2x), preview/, sprites_entries.json, preview/checks.json.
uv run -q --python 3.12 --with pillow --with numpy --with scipy python tools/build.py [fx_tên ...]
Không đối số: dựng cả 3 rồi ghép preview chuỗi (chain)."""
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from effects import EFFECTS, LEAD  # noqa: E402
from lib import finalize  # noqa: E402
from effects import PAL  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
SPR = HERE.parents[2] / "client/assets/sprites"
OUT = HERE / "sprites"
PRE = HERE / "preview"


def grass(w, h):
    g = Image.open(SPR / "terrain_grass.png").convert("RGB")
    bg = Image.new("RGB", (w, h))
    for y in range(0, h, g.height):
        for x in range(0, w, g.width):
            bg.paste(g, (x, y))
    return np.asarray(bg).astype(float) / 255


def cell0(name, size=128):
    im = Image.open(SPR / name).convert("RGBA")
    return np.asarray(im.crop((0, 0, size, size))).astype(float) / 255


def comp_over(bg, img, x, y, alpha=1.0):
    h, w = img.shape[:2]
    x, y = int(round(x)), int(round(y))
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(bg.shape[1], x + w), min(bg.shape[0], y + h)
    if x1 <= x0 or y1 <= y0:
        return
    s = img[y0 - y:y1 - y, x0 - x:x1 - x]
    a = s[..., 3:4] * alpha
    bg[y0:y1, x0:x1] = s[..., :3] * a + bg[y0:y1, x0:x1] * (1 - a)


def scene(fr, anchor):
    """Vẽ như client: tâm ô tại neo, blend thường trên nhân vật. hero pivot (64,120) tại chân."""
    ch, cw = fr.shape[:2]
    pad = 40
    W, H = cw + 2 * pad, ch + 2 * pad
    bg = grass(W, H)
    cx, cy = W // 2, H // 2
    f = fr.astype(float) / 255
    if anchor != "proj":
        foot = (cx, cy) if anchor == "foot" else (cx, cy + 48)
        who = "mon_tinh_chau_lang_ky_down.png" if anchor == "foot" else "hero_chien_nam_p1_down.png"
        if anchor == "foot_hero":
            foot = (cx, cy)
        comp_over(bg, cell0(who), foot[0] - 64, foot[1] - 120)
    comp_over(bg, f, cx - cw // 2, cy - ch // 2)
    return Image.fromarray((bg * 255).astype(np.uint8))


def build(name):
    t0 = time.time()
    fn, mode, anchor = EFFECTS[name]
    frames, (cw, ch), fps = fn()
    one, two = zip(*[finalize(f, 6, PAL) for f in frames])
    sheet1 = np.concatenate(one, 1)
    sheet2 = np.concatenate(two, 1)
    Image.fromarray(sheet1).save(OUT / f"{name}.png", optimize=True)
    Image.fromarray(sheet2).save(OUT / f"{name}@2x.png", optimize=True)
    al = [f[..., 3].astype(float) / 255 for f in one]
    edge = max(int(max(f[0, :, 3].max(), f[-1, :, 3].max(), f[:, 0, 3].max(), f[:, -1, 3].max())) for f in one)
    cols = {tuple(c) for f in one for c in f[f[..., 3] > 0][:, :3].tolist()}
    purple = [c for c in cols if c[2] > c[1] + 20]
    chk = {"cell": [cw, ch], "frames": len(frames), "fps": fps, "sheet": list(sheet1.shape[:2][::-1]),
           "alpha_mean_max": round(max(a.mean() for a in al), 3), "edge_alpha_max": edge,
           "colors": len(cols), "purple_like": len(purple),
           "loop_delta": round(float(np.abs(al[-1] - al[0]).mean()), 4),
           "step_delta": round(float(np.mean([np.abs(al[k + 1] - al[k]).mean() for k in range(len(al) - 1)])), 4)}
    imgs = [scene(f, anchor) for f in one]
    imgs[0].save(PRE / f"{name}.gif", save_all=True, append_images=imgs[1:], duration=int(1000 / fps), loop=0, disposal=2)
    strip = Image.new("RGB", (sum(i.width for i in imgs), imgs[0].height))
    x = 0
    for im in imgs:
        strip.paste(im, (x, 0))
        x += im.width
    strip.save(PRE / f"{name}_strip.png")
    print(name, chk, f"{time.time() - t0:.1f}s")
    return {"cell": [cw, ch], "frames": len(frames), "fps": fps}, chk


def sheet_frames(name):
    e = json.loads((HERE / "sprites_entries.json").read_text())[name]
    cw, ch = e["cell"]
    sh = np.asarray(Image.open(OUT / f"{name}.png").convert("RGBA")).astype(float) / 255
    return [sh[:, k * cw:(k + 1) * cw] for k in range(e["frames"])], e["fps"]


def rot_scale(fr, ang, sc):
    im = Image.fromarray((fr * 255).astype(np.uint8))
    w, h = im.size
    if sc != 1:
        im = im.resize((max(1, int(w * sc)), max(1, int(h * sc))), Image.BILINEAR)
    im = im.rotate(-np.degrees(ang), resample=Image.BICUBIC, expand=True)
    return np.asarray(im).astype(float) / 255


def chain(dist=260, fps_out=32):
    """Mô phỏng đúng fx.gd FX_CHAIN["c_2"]: tụ lực fx_tram_kich_tu tại thân (chân+(0,-48)), chờ charge_t 0,12 s
    -> đạn fx_tram_kich_bay từ chân+(0,-50) tới đích+(0,-30), arc 0, life = clamp(d/900, .18, .36), xoay theo hướng,
    lùi `lead`, phóng 0,6->1 trong 15% đầu, 2 bóng mờ (0,12/0,22 · 0,06/0,45), lặp frame -> nổ fx_tram_kich_no tại chân quái."""
    cfg = dict(charge_t=0.12, speed=900.0, tmin=0.18, tmax=0.36, lead=LEAD)
    tu, ftu = sheet_frames("fx_tram_kich_tu")
    bay, fbay = sheet_frames("fx_tram_kich_bay")
    no, fno = sheet_frames("fx_tram_kich_no")
    W, H = dist + 360, 330
    hero_foot = np.array([150.0, 230.0])
    mon_foot = hero_foot + [dist, 0]
    start = hero_foot + [0, -50]
    end = mon_foot + [0, -30]
    life = float(np.clip(np.linalg.norm(end - start) / cfg["speed"], cfg["tmin"], cfg["tmax"]))
    hero, mon = cell0("hero_chien_nam_p1_down.png"), cell0("mon_tinh_chau_lang_ky_down.png")
    bg0 = grass(W, H)

    def arc_at(k):
        kk = k * k * (1.6 - 0.6 * k)
        p = start + (end - start) * kk
        ang = np.arctan2(*(end - start)[::-1])
        return p - np.array([np.cos(ang), np.sin(ang)]) * cfg["lead"], ang

    out = []
    total = cfg["charge_t"] + life + len(no) / fno + 0.3
    nf = int(total * fps_out)
    for k in range(nf):
        t = k / fps_out
        bg = bg0.copy()
        comp_over(bg, hero, hero_foot[0] - 64, hero_foot[1] - 120)
        comp_over(bg, mon, mon_foot[0] - 64, mon_foot[1] - 120)
        fi = int(t * ftu)
        if fi < len(tu):
            f = tu[fi]
            c = hero_foot + [0, -48]
            comp_over(bg, f, c[0] - f.shape[1] / 2, c[1] - f.shape[0] / 2)
        te = t - cfg["charge_t"]
        if 0 <= te < life:
            ka = te / life
            grow = 0.6 + 0.4 * min(1.0, ka / 0.15)
            for g, ga in ((0.12, 0.22), (0.06, 0.45), (0.0, 1.0)):
                if ka - g <= 0 and g > 0:
                    continue
                p, ang = arc_at(max(0.0, ka - g))
                fb = bay[int(max(0.0, te - g * life) * fbay) % len(bay)]
                img = rot_scale(fb, ang, grow)
                comp_over(bg, img, p[0] - img.shape[1] / 2, p[1] - img.shape[0] / 2, ga)
        if te >= life:
            j = int((te - life) * fno)
            if j < len(no):
                f = no[j]
                comp_over(bg, f, mon_foot[0] - f.shape[1] / 2, mon_foot[1] - f.shape[0] / 2)
        out.append(Image.fromarray((bg * 255).astype(np.uint8)))
    out[0].save(PRE / "chain_c2.gif", save_all=True, append_images=out[1:], duration=int(1000 / fps_out), loop=0,
                disposal=2)
    cw_ = out[0].width
    picks = np.linspace(2, nf - 6, 8).astype(int)
    sheet = Image.new("RGB", (cw_ * 2, out[0].height * 4))
    for n_, k in enumerate(picks):
        sheet.paste(out[k], ((n_ % 2) * cw_, (n_ // 2) * out[0].height))
    sheet.save(PRE / "chain_c2.png")
    print("chain", nf, "frames, flight", round(life, 3), "s")


def contact():
    """frame đỉnh mỗi fx trên cỏ."""
    peaks = {"fx_hoanh_tao": 7, "fx_tram_kich_bay": 0, "fx_tram_kich_no": 3, "fx_tram_kich_tu": 2, "fx_thiet_bich": 4}
    ims = []
    for name, k in peaks.items():
        p = PRE / f"{name}_strip.png"
        if not p.exists():
            continue
        e = json.loads((HERE / "sprites_entries.json").read_text())[name]
        st = Image.open(p)
        pw = st.width // e["frames"]
        ims.append(st.crop((k * pw, 0, (k + 1) * pw, st.height)))
    W = sum(i.width for i in ims)
    sh = Image.new("RGB", (W, max(i.height for i in ims)), (20, 20, 20))
    x = 0
    for im in ims:
        sh.paste(im, (x, 0))
        x += im.width
    sh.save(PRE / "contact.png")


def main(names):
    entries_p = HERE / "sprites_entries.json"
    entries = json.loads(entries_p.read_text()) if entries_p.exists() else {}
    checks_p = PRE / "checks.json"
    checks = json.loads(checks_p.read_text()) if checks_p.exists() else {}
    for name in names:
        entries[name], checks[name] = build(name)
        entries_p.write_text(json.dumps(entries, indent=1, ensure_ascii=False))
        checks_p.write_text(json.dumps(checks, indent=1, ensure_ascii=False))
    if all(k in entries for k in ("fx_tram_kich_tu", "fx_tram_kich_bay", "fx_tram_kich_no")):
        chain()
    contact()


if __name__ == "__main__":
    main(sys.argv[1:] or list(EFFECTS))
