"""Dựng 4 sprite Hỏa Long: sprites/ (1x + @2x), preview/*.gif, preview/contact.png, sprites_entries.json, preview/checks.json.
uv run -q --python 3.12 --with pillow --with numpy --with scipy python tools/build.py [fx_tên ...]"""
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from effects import EFFECTS  # noqa: E402
from lib import FIRE, PAL_ALL, finalize  # noqa: E402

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


def hero():
    im = Image.open(SPR / "hero_chien_nam_p1_down.png").convert("RGBA").crop((0, 0, 128, 128))
    return np.asarray(im).astype(float) / 255


def comp_over(bg, img, x, y):
    h, w = img.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(bg.shape[1], x + w), min(bg.shape[0], y + h)
    s = img[y0 - y:y1 - y, x0 - x:x1 - x]
    a = s[..., 3:4]
    bg[y0:y1, x0:x1] = s[..., :3] * a + bg[y0:y1, x0:x1] * (1 - a)


def comp_add(bg, img, x, y):
    h, w = img.shape[:2]
    s = img
    bg[y:y + h, x:x + w] = np.clip(bg[y:y + h, x:x + w] + s[..., :3] * s[..., 3:4], 0, 1)


def scene(name, fr, mode, anchor):
    """fr: frame 1x uint8. Vẽ như client: tâm ô tại điểm neo, hero pivot (64,120) tại chân."""
    ch, cw = fr.shape[:2]
    pad = 40
    W, H = cw + 2 * pad, ch + 2 * pad
    bg = grass(W, H)
    cx, cy = W // 2, H // 2
    foot = (cx, cy) if anchor == "foot" else (cx, cy + 48)
    f = fr.astype(float) / 255
    hx, hy = foot[0] - 64, foot[1] - 120
    if mode == "normal":          # lớp mặt đất dưới nhân vật
        comp_over(bg, f, cx - cw // 2, cy - ch // 2)
        comp_over(bg, hero(), hx, hy)
    else:                          # ADD trên nhân vật
        comp_over(bg, hero(), hx, hy)
        comp_add(bg, f, cx - cw // 2, cy - ch // 2)
    return Image.fromarray((bg * 255).astype(np.uint8))


def main(names):
    entries_p = HERE / "sprites_entries.json"
    entries = json.loads(entries_p.read_text()) if entries_p.exists() else {}
    checks_p = PRE / "checks.json"
    checks = json.loads(checks_p.read_text()) if checks_p.exists() else {}
    peaks = {}
    for name in names:
        t0 = time.time()
        fn, mode, anchor = EFFECTS[name]
        frames, (cw, ch), fps = fn()
        pal = FIRE if mode == "add" else PAL_ALL
        one, two = zip(*[finalize(f, 6, pal) for f in frames])
        sheet1 = np.concatenate(one, 1)
        sheet2 = np.concatenate(two, 1)
        Image.fromarray(sheet1).save(OUT / f"{name}.png", optimize=True)
        Image.fromarray(sheet2).save(OUT / f"{name}@2x.png", optimize=True)
        entries[name] = {"cell": [cw, ch], "frames": len(frames), "fps": fps}
        # kiểm tra
        al = [f[..., 3].astype(float) / 255 for f in one]
        edge = max(int(max(f[0, :, 3].max(), f[-1, :, 3].max(), f[:, 0, 3].max(), f[:, -1, 3].max())) for f in one)
        cols = {tuple(c) for f in one for c in f[f[..., 3] > 0][:, :3].tolist()}
        purple = [c for c in cols if c[2] > c[1] + 20]
        checks[name] = {"cell": [cw, ch], "frames": len(frames), "fps": fps, "sheet": list(sheet1.shape[:2][::-1]),
                        "alpha_mean_max": round(max(a.mean() for a in al), 3), "edge_alpha_max": edge,
                        "colors": len(cols), "purple_like": len(purple),
                        "loop_delta": round(float(np.abs(al[-1] - al[0]).mean()), 4),
                        "step_delta": round(float(np.mean([np.abs(al[k + 1] - al[k]).mean() for k in range(len(al) - 1)])), 4)}
        imgs = [scene(name, f, mode, anchor) for f in one]
        imgs[0].save(PRE / f"{name}.gif", save_all=True, append_images=imgs[1:], duration=int(1000 / fps), loop=0, disposal=2)
        pk = int(np.argmax([a.mean() for a in al]))
        peaks[name] = imgs[pk]
        imgs[pk].save(PRE / f"{name}_peak.png")
        # dải frame để tự xem
        strip = Image.new("RGB", (sum(i.width for i in imgs), imgs[0].height))
        x = 0
        for im in imgs:
            strip.paste(im, (x, 0))
            x += im.width
        strip.save(PRE / f"{name}_strip.png")
        print(name, checks[name], f"{time.time() - t0:.1f}s")
    entries_p.write_text(json.dumps(entries, indent=1, ensure_ascii=False))
    checks_p.write_text(json.dumps(checks, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:] or list(EFFECTS))
