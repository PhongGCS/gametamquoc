"""
gear/tools/fg_layer.py — lớp fg: các bộ phận của sheet giáp nằm ĐÈ lên vũ khí (tay cầm, vai, thân...) từng frame.

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/tools/fg_layer.py
  (chạy sau gear/tools/hand_anchor.py; cần render Godot hero_chien_nu_p3mask{a,b})

Cách lấy: 2 bản render cùng rig giáp không mũ (variant face), vũ khí = chữ nhật đặc màu A (#4AA3FF) / B (#E5352B),
grip 74 % chiều cao, ngang 0,35 chiều cao (trùm mọi vũ khí dao/thuong). Trên frame 4x Godot:
  - vũ khí thấy được = 2 bản KHÁC nhau;
  - bị che = trong chữ nhật (tính từ m/x/y của hand_anchor.json, nở 1 px ở 1x) mà 2 bản GIỐNG nhau
    -> đó là bộ phận có z cao hơn vũ khí ở frame đó.
Thu 4x -> 2x / 1x theo tỉ lệ diện tích (≥ 25 % bị che và < 50 % thấy vũ khí), rồi lấy ĐÚNG điểm ảnh của sheet
giáp hero_chien_nu_p3_<dir> ở đó (không ép màu lại -> giữ bảng §6). Frame không có vũ khí: fg rỗng.
Ra gear/sprites/hero_chien_nu_p3_fg_<dir>.png (+@2x).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

A = Path(__file__).resolve().parents[5]   # art/
sys.path.insert(0, str(A / "tools"))
sys.path.insert(0, str(A / "rig"))
from rig_build import HEIGHT4  # noqa: E402

HERO, TIER, KLASS = "chien_nu", "p5", "chien"
DIRS = ("down", "side", "up")
H1 = 0.95 * HEIGHT4 / 4                        # chiều cao vũ khí ở 1x (height_frac 0.95)
RECT = [(-0.175 * H1, -0.74 * H1), (0.175 * H1, -0.74 * H1), (0.175 * H1, 0.26 * H1), (-0.175 * H1, 0.26 * H1)]
GROW = 1.0                                     # nở 1 px (1x)


def rect_poly4(fr):
    m = np.array(fr["m"]).reshape(2, 2)
    # nở đều: thêm GROW / |cột| vào nửa bề ngang / dài theo trục ảnh
    gx = GROW / max(np.hypot(m[0, 0], m[1, 0]), 1e-6)
    gy = GROW / max(np.hypot(m[0, 1], m[1, 1]), 1e-6)
    pts = []
    for (u, v) in RECT:
        u += gx if u > 0 else -gx
        v += gy if v > 0 else -gy
        p = np.array([fr["x"], fr["y"]]) + m @ np.array([u, v])
        pts.append(tuple(p * 4))
    return pts


def pool(m, k):
    h, w = m.shape
    return m.reshape(h // k, k, w // k, k).mean((1, 3))


def main():
    data = json.loads((A / "gear/P56/chien/nu_p5/hand_anchor_chien_nu.json").read_text())
    rows = data["rows"]
    G = A / "gear/P56/chien/nu_p5/godot/frames"
    S = A / "gear/P56/chien/nu_p5/sprites"
    for d in DIRS:
        dd = data["classes"][KLASS]["dirs"][d]
        # lấy điểm từ sheet render Godot GỐC (chưa cấy tóc dưới mũ — tools/layers34.py), để fg không mang tóc cấy đè lên mũ
        GB = A / f"gear/P56/chien/nu_p5/work/godot/hero_{HERO}_{TIER}"
        sheets = {k: np.asarray(Image.open(GB / f"hero_{HERO}_{TIER}_{d}{k}.png").convert("RGBA")) for k in ("", "@2x")}
        outs = {k: np.zeros_like(v) for k, v in sheets.items()}
        n_px = 0
        for r, an in enumerate(rows):
            for f, fr in enumerate(dd["frames"][an]):
                if not fr["visible"]:
                    continue
                fa = np.asarray(Image.open(G / f"hero_{HERO}_{TIER}maska_{d}/{an}_{f}.png").convert("RGBA")).astype(int)
                fb = np.asarray(Image.open(G / f"hero_{HERO}_{TIER}maskb_{d}/{an}_{f}.png").convert("RGBA")).astype(int)
                vis4 = np.any(np.abs(fa - fb) > 8, -1)
                im = Image.new("L", (512, 512), 0)
                ImageDraw.Draw(im).polygon(rect_poly4(fr), fill=255)
                cov4 = (np.asarray(im) > 0) & ~vis4 & (fa[..., 3] > 0)
                for suf, k in (("", 4), ("@2x", 2)):
                    c = cell = 128 * 4 // k
                    cov = (pool(cov4.astype(float), k) >= 0.25) & (pool(vis4.astype(float), k) < 0.5)
                    sl = np.s_[r * c:(r + 1) * c, f * c:(f + 1) * c]
                    src = sheets[suf][sl]
                    m = cov & (src[..., 3] > 0)
                    outs[suf][sl][m] = src[m]
                    if suf == "":
                        n_px += int(m.sum())
                    del cell
        for suf, o in outs.items():
            Image.fromarray(o).save(S / f"hero_{HERO}_{TIER}_fg_{d}{suf}.png")
        print(f"{d}: fg {n_px} px (1x)")


if __name__ == "__main__":
    main()
