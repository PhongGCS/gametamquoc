"""
gear/D/muu_nu/tools/fg.py — lớp fg (bộ phận đè lên vũ khí) cho giáp P1 muu_nu, KHÔNG cần hand_anchor.json.

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/D/muu_nu/tools/fg.py

3 bản render Godot 4x cùng rig giáp không khăn (variant face), vũ khí = chữ nhật đặc (gear_muu.MASK_FRAC):
  maska / maskb : 2 màu, z vũ khí như animation thật -> vũ khí THẤY = 2 bản khác nhau;
  maskhi        : như maska nhưng vũ khí luôn z 50     -> VÙNG chữ nhật = maskhi khác bản face (không vũ khí).
Bị che = trong vùng chữ nhật mà không thấy ở maska/maskb -> bộ phận có z cao hơn vũ khí ở frame đó.
Thu 4x -> 2x / 1x theo diện tích (≥ 25 % bị che và < 50 % thấy), lấy ĐÚNG điểm ảnh sheet giáp ở đó.
Ra sprites/hero_muu_nu_p1_fg_<dir>.png (+@2x).
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

B = Path(__file__).resolve().parents[1]
HERO, TIER = "muu_nu", __import__("os").environ["TIER"]
DIRS = ("down", "side", "up")
ROWS = [("idle", 4), ("walk", 6), ("attack", 6), ("cast", 6), ("hurt", 2), ("die", 6), ("gather", 4),
        ("ride_idle", 4), ("ride_walk", 6)]


def pool(m, k):
    h, w = m.shape
    return m.reshape(h // k, k, w // k, k).mean((1, 3))


def frame(code, d, an, f):
    p = B / f"godot/frames/{code}_{d}/{an}_{f}.png"
    if not p.exists():   # biến thể mask: Godot treo -> dùng render Python (IoU Python/Godot ≥ 0,998)
        p = B / f"godot/frames_py/{code}_{d}/{an}_{f}.png"
    return np.asarray(Image.open(p).convert("RGBA")).astype(int) if p.exists() else None


def main():
    S = B / "sprites"
    code = f"hero_{HERO}_{TIER}"
    for d in DIRS:
        # fg lấy từ sheet render Godot GỐC (work/orig_sheets, trước khi cấy tóc) và bỏ điểm vụn mũ đã chuyển khỏi sheet giao
        O = B / "work/orig_sheets"
        sheets = {}
        for k in ("", "@2x"):
            o = np.asarray(Image.open(O / f"{code}_{d}{k}.png").convert("RGBA")).copy()
            dl = np.asarray(Image.open(S / f"{code}_{d}{k}.png").convert("RGBA"))
            o[dl[..., 3] == 0] = 0
            sheets[k] = o
        outs = {k: np.zeros_like(v) for k, v in sheets.items()}
        n_px = 0
        for r, (an, nf) in enumerate(ROWS):
            for f in range(nf):
                fa, fb = frame(code + "maska", d, an, f), frame(code + "maskb", d, an, f)
                fh, f0 = frame(code + "maskhi", d, an, f), frame(code, d, an, f)
                if fa is None:
                    continue
                vis4 = np.any(np.abs(fa - fb) > 8, -1)
                rect4 = np.any(np.abs(fh - f0) > 8, -1)
                if not rect4.any():                       # vũ khí ẩn ở frame này (gather)
                    continue
                cov4 = rect4 & ~vis4 & (fa[..., 3] > 0)
                for suf, k in (("", 4), ("@2x", 2)):
                    c = 128 * 4 // k
                    cov = (pool(cov4.astype(float), k) >= 0.25) & (pool(vis4.astype(float), k) < 0.5)
                    sl = np.s_[r * c:(r + 1) * c, f * c:(f + 1) * c]
                    src = sheets[suf][sl]
                    m = cov & (src[..., 3] > 0)
                    outs[suf][sl][m] = src[m]
                    if suf == "":
                        n_px += int(m.sum())
        for suf, o in outs.items():
            Image.fromarray(o).save(S / f"{code}_fg_{d}{suf}.png")
        print(f"{d}: fg {n_px} px (1x)")


if __name__ == "__main__":
    main()
