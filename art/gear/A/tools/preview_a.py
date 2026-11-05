"""gear/A/tools/preview_a.py — ảnh duyệt nhánh A + kiểm tra §10 cho 24 vũ khí.
  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/A/tools/preview_a.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

A = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(A / "tools"))
sys.path.insert(0, str(A / "gear/A/tools"))
from process_sprite import palette_from_style_guide, resize_premult  # noqa: E402
from hand_anchor_a import place  # noqa: E402

S = A / "gear/A/sprites"
TYPES = ["dao", "thuong", "quat", "truong", "cung", "no"]
GRASS = (125, 179, 90, 255)
PAL = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}


def sec10():
    bad = []
    for t in TYPES:
        for p in range(1, 5):
            for suf in ("", "@2x"):
                im = np.asarray(Image.open(S / f"weapon_{t}_p{p}{suf}.png").convert("RGBA"))
                n = sum(1 for c in map(tuple, im[im[..., 3] > 0][:, :3]) if c not in PAL)
                edge = im[0, :, 3].any() or im[-1, :, 3].any() or im[:, 0, 3].any() or im[:, -1, 3].any()
                if n or edge:
                    bad.append((t, p, suf, n, edge))
    print("§10: 24 vũ khí × (1x, @2x):", "đạt (0 màu ngoài §6, không chạm mép)" if not bad else bad)


def weapons_sheet():
    cw, ch, lab = 32 * 2 + 16, 112 * 2, 70
    W = Image.new("RGBA", (lab + 4 * cw, 24 + len(TYPES) * ch), (240, 236, 226, 255))
    d = ImageDraw.Draw(W)
    for j in range(4):
        d.text((lab + j * cw + 24, 6), f"P{j + 1}", fill=(40, 30, 20))
    for i, t in enumerate(TYPES):
        d.text((6, 24 + i * ch + ch // 2), t, fill=(40, 30, 20))
        for j in range(4):
            tile = Image.new("RGBA", (cw, ch), GRASS)
            im = Image.open(S / f"weapon_{t}_p{j + 1}.png").convert("RGBA").resize((64, 224), Image.NEAREST)
            tile.alpha_composite(im, (8, 0))
            W.alpha_composite(tile, (lab + j * cw, 24 + i * ch))
    W.convert("RGB").save(A / "gear/A/preview_weapons.png")


def anchor_sheet():
    """mỗi hệ: 3 hướng × (idle#0, attack#4, cast#3) với vũ khí loại A P3 và loại B P4 gắn theo JSON."""
    C = A.parent / "client/assets/sprites"
    jobs = [("chien", json.loads((C / "hand_anchor.json").read_text())["classes"]["chien"], ("dao_p3", "thuong_p4"),
             lambda d: (A / f"gear/sprites/hero_chien_nam_p3_{d}.png", A / f"gear/sprites/helm_chien_p3_{d}.png",
                        A / f"gear/sprites/hero_chien_nam_p3_fg_{d}.png"))]
    for k, w in (("muu", ("quat_p3", "truong_p4")), ("cung", ("cung_p3", "no_p4"))):
        jobs.append((k, json.loads((A / f"gear/A/hand_anchor_{k}.json").read_text())["classes"][k], w,
                     lambda d, k=k: (A / f"gear/A/work/py/hero_{k}_nam_nowpn/hero_{k}_nam_nowpn_{d}.png", None, None)))
    picks = {"down": ("idle", 0), "side": ("attack", 4), "up": ("cast", 3)}
    rows = ["idle", "walk", "attack", "cast", "hurt", "die", "gather", "ride_idle", "ride_walk"]
    T = 256
    W = Image.new("RGB", (6 * T, len(jobs) * T), (40, 40, 40))
    for ji, (k, cls, wnames, srcs) in enumerate(jobs):
        col = 0
        for wn in wnames:
            w2 = Image.open(S / f"weapon_{wn}@2x.png").convert("RGBA")
            grip2 = [v * 2 for v in json.loads((S / f"weapon_{wn}.json").read_text())["grip_px"]]
            for d in ("down", "side", "up"):
                sheet_p, helm_p, fg_p = srcs(d)
                an, f = picks[d]
                fr = cls["dirs"][d]["frames"][an][f]
                box = (f * 128, rows.index(an) * 128, f * 128 + 128, rows.index(an) * 128 + 128)
                sh = Image.open(sheet_p).convert("RGBA").crop(box)
                rot = json.loads((S / f"weapon_{wn}.json").read_text()).get("dir_rot", {}).get(d, 0)
                w1 = Image.fromarray(resize_premult(place(w2, grip2, fr, extra_rot=rot), (128, 128)))
                t = Image.new("RGBA", (128, 128), GRASS)
                if fg_p:                  # chien: quy tắc lớp đầy đủ (sheet, mũ, vũ khí, fg)
                    hm = Image.open(helm_p).convert("RGBA").crop(box)
                    fg = Image.open(fg_p).convert("RGBA").crop(box)
                    lays = [sh, w1, fg, hm] if fr["helm_over_weapon"] else [sh, hm, w1, fg]
                else:                     # muu / cung: chưa có fg
                    lays = [sh, w1] if fr["front"] else [w1, sh]
                for lay in lays:
                    t.alpha_composite(lay)
                W.paste(t.resize((T, T), Image.NEAREST).convert("RGB"), (col * T, ji * T))
                ImageDraw.Draw(W).text((col * T + 4, ji * T + 4), f"{k} {wn} {d} {an}#{f}", fill=(255, 255, 255))
                col += 1
    W.save(A / "gear/A/preview_anchor.png")


if __name__ == "__main__":
    sec10()
    weapons_sheet()
    anchor_sheet()
