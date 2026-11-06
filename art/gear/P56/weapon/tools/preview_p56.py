"""gear/P56/weapon/tools/preview_p56.py — §10 + ảnh duyệt preview_weapons_p56.png (P4 | P5 | P6 từng loại + cầm tay 3 hướng).
  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/P56/weapon/tools/preview_p56.py
Cầm tay: sheet giáp P4 nam trong client + mũ + fg, thứ tự vẽ theo note hand_anchor.json (client, không sửa)."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

A = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(A / "tools"))
sys.path.insert(0, str(A / "gear/A/tools"))
from process_sprite import palette_from_style_guide, resize_premult  # noqa: E402
from hand_anchor_a import place  # noqa: E402

W = A / "gear/P56/weapon"
S4 = A / "gear/A/sprites"
S56 = W / "sprites"
C = A.parent / "client/assets/sprites"
KL = {"dao": "chien", "thuong": "chien", "quat": "muu", "truong": "muu", "cung": "cung", "no": "cung"}
TYPES = list(KL)
GRASS = (125, 179, 90, 255)
PAL = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}


def src(t, p):
    return (S4 if p <= 4 else S56) / f"weapon_{t}_p{p}"


def sec10():
    bad = []
    for t in TYPES:
        for p in (5, 6):
            for suf in ("", "@2x"):
                im = np.asarray(Image.open(f"{src(t, p)}{suf}.png").convert("RGBA"))
                n = sum(1 for c in map(tuple, im[im[..., 3] > 0][:, :3]) if c not in PAL)
                edge = im[0, :, 3].any() or im[-1, :, 3].any() or im[:, 0, 3].any() or im[:, -1, 3].any()
                if n or edge:
                    bad.append((t, p, suf, n, edge))
    print("§10: 12 vũ khí × (1x, @2x):", "đạt (0 màu ngoài §6, không chạm mép)" if not bad else bad)


def main():
    sec10()
    anchor = json.loads((C / "hand_anchor.json").read_text())
    rows = anchor["rows"]
    picks = {"down": ("idle", 0), "side": ("attack", 4), "up": ("cast", 3)}
    Z, T = 3, 192                         # vũ khí 1x ×3 ; ô cầm tay 128 -> 192
    cw = 32 * Z + 12
    lab = 60
    Wd = lab + 3 * cw + 16 + 9 * T
    Hd = 24 + len(TYPES) * T
    out = Image.new("RGB", (Wd, Hd), (40, 40, 40))
    d = ImageDraw.Draw(out)
    for j, p in enumerate((4, 5, 6)):
        d.text((lab + j * cw + 30, 6), f"P{p} 1x×3", fill=(255, 255, 255))
        for k, dr in enumerate(("down", "side", "up")):
            d.text((lab + 3 * cw + 16 + (j * 3 + k) * T + 6, 6), f"P{p} {dr} {picks[dr][0]}#{picks[dr][1]}", fill=(255, 255, 255))
    for i, t in enumerate(TYPES):
        y0 = 24 + i * T
        d.text((6, y0 + T // 2), t, fill=(255, 255, 255))
        cls = anchor["classes"][KL[t]]
        for j, p in enumerate((4, 5, 6)):
            im = Image.open(f"{src(t, p)}.png").convert("RGBA")
            meta = json.loads(Path(f"{src(t, p)}.json").read_text())
            tile = Image.new("RGBA", (cw, T), GRASS)
            big = im.resize((32 * Z, 112 * Z), Image.NEAREST)
            sc = T / (112 * Z)
            big = big.resize((round(32 * Z * sc), T), Image.NEAREST)
            tile.alpha_composite(big, ((cw - big.width) // 2, 0))
            gy = meta["grip_px"][1] * Z * sc
            ImageDraw.Draw(tile).line([(0, gy), (6, gy)], fill=(255, 255, 0), width=2)
            out.paste(tile.convert("RGB"), (lab + j * cw, y0))
            w2 = Image.open(f"{src(t, p)}@2x.png").convert("RGBA")
            grip2 = [v * 2 for v in meta["grip_px"]]
            for k, dr in enumerate(("down", "side", "up")):
                an, f = picks[dr]
                fr = cls["dirs"][dr]["frames"][an][f]
                box = (f * 128, rows.index(an) * 128, f * 128 + 128, rows.index(an) * 128 + 128)
                k_ = KL[t]
                sh = Image.open(C / f"hero_{k_}_nam_p4_{dr}.png").convert("RGBA").crop(box)
                hm = Image.open(C / f"helm_{k_}_p4_{dr}.png").convert("RGBA").crop(box)
                fg = Image.open(C / f"hero_{k_}_nam_p4_fg_{dr}.png").convert("RGBA").crop(box)
                rot = meta.get("dir_rot", {}).get(dr, 0)
                w1 = Image.fromarray(resize_premult(place(w2, grip2, fr, extra_rot=rot), (128, 128)))
                cell = Image.new("RGBA", (128, 128), GRASS)
                lays = [sh, w1, fg, hm] if fr["helm_over_weapon"] else [sh, hm, w1, fg]
                if not fr.get("visible", True):
                    lays = [sh, hm]
                for lay in lays:
                    cell.alpha_composite(lay)
                out.paste(cell.resize((T, T), Image.NEAREST).convert("RGB"), (lab + 3 * cw + 16 + (j * 3 + k) * T, y0))
    out.save(W / "preview_weapons_p56.png")
    print("->", W / "preview_weapons_p56.png", out.size)


if __name__ == "__main__":
    main()
