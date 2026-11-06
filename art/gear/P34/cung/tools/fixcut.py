"""
P34/cung/tools/fixcut.py — sửa đường cắt đầu của sheet giáp P3/P4 cho khớp lớp tóc CHUNG hair_<hero>_<dir>.

Lớp tóc chung là hiệu ảnh (bản hair P1) − (sheet P1), nên nó trong suốt ở những điểm đầu gốc mà sheet P1 giữ lại
(tóc gáy, tai, mép tóc quanh mặt). Sheet P3/P4 cắt phẳng chỉ còn mặt -> ghép với tóc chung bị thủng / lốm đốm.
Cách sửa: cấy vào sheet P3/P4 đúng các điểm đó, lấy màu từ bản render hair P3/P4 (đầu gốc, cùng rig):
  điểm p được cấy khi  tóc_chung.alpha(p)==0  và  sheet_P1.alpha(p)>0  và  sheet_P1(p)==bản_hair_P3/P4(p)
(tức là điểm đầu gốc giống hệt nhau ở cả hai bản, mà sheet P1 giữ). Lớp mũ được tính lại = hiệu(sheet mới, bản full)
để giáp + mũ vẫn == bản full ở mọi điểm mũ phủ.

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/P34/cung/tools/fixcut.py <hero> <phẩm> [--dry]
"""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[3]
B = {"cung_nam": HERE.parents[1] / "B/cung/sprites", "cung_nu": HERE.parents[1] / "D/cung_nu/sprites"}
HERO, TIER = sys.argv[1], sys.argv[2]
DRY = "--dry" in sys.argv
STRICT = "--strict" in sys.argv
CODE = f"hero_{HERO}_{TIER}"
HELM = f"helm_cung_{TIER}" + ("_nu" if HERO.endswith("_nu") else "")
G = HERE / "work/godot"
S = HERE / "sprites"
ORIG = HERE / "work/orig_sheets"


def load(p):
    return np.asarray(Image.open(p).convert("RGBA"))


def over(a, b):
    x = Image.fromarray(a)
    x.alpha_composite(Image.fromarray(b))
    return np.asarray(x)


for d in ("down", "side", "up"):
    for suf in ("", "@2x"):
        ORIG.mkdir(parents=True, exist_ok=True)
        keep = ORIG / f"{CODE}_{d}{suf}.png"
        if not keep.exists():           # giữ sheet trước khi sửa (chạy lại được nhiều lần)
            Image.open(S / f"{CODE}_{d}{suf}.png").save(keep)
        base = load(keep).copy()
        full = load(G / f"{CODE}full" / f"{CODE}full_{d}{suf}.png")
        hv = load(G / f"{CODE}hair" / f"{CODE}hair_{d}{suf}.png")
        sh = load(B[HERO] / f"hair_{HERO}_{d}{suf}.png")
        p1 = load(B[HERO] / f"hero_{HERO}_p1_{d}{suf}.png")
        before = over(base, sh)
        m = (sh[..., 3] == 0) & (p1[..., 3] > 0) & np.any(base != hv, -1)
        m &= np.all(p1 == hv, -1) if STRICT else (hv[..., 3] > 0)
        base[m] = hv[m]
        # điểm cấy lòi ra ngoài mũ thành vụn (thành phần ≤ lim px khi ghép giáp + mũ-full): bỏ cấy ở đó
        c, lim = (128, 40) if suf == "" else (256, 160)
        unfix = 0
        for _ in range(3):
            comp = base.copy()
            fm = full[..., 3] > 0
            comp[fm] = full[fm]
            kill = np.zeros(m.shape, bool)
            for r in range(full.shape[0] // c):
                for f in range(full.shape[1] // c):
                    sl = np.s_[r * c:(r + 1) * c, f * c:(f + 1) * c]
                    a = comp[sl][..., 3] > 0
                    lab, n = ndimage.label(a, structure=np.ones((3, 3)))
                    if n < 2:
                        continue
                    sz = ndimage.sum(a, lab, range(1, n + 1))
                    kill[sl] = np.isin(lab, 1 + np.nonzero(sz <= lim)[0]) & m[sl] & ~fm[sl]
            if not kill.any():
                break
            base[kill] = load(keep)[kill]
            m &= ~kill
            unfix += int(kill.sum())
        helm = np.zeros_like(full)
        hm = np.any(base != full, -1)
        helm[hm] = full[hm]
        comp_hair, comp_helm = over(base, sh), over(base, helm)
        holes0 = ((hv[..., 3] > 0) & (before[..., 3] == 0)).sum()
        holes1 = ((hv[..., 3] > 0) & (comp_hair[..., 3] == 0)).sum()
        e_hair = np.any(comp_hair != hv, -1).sum()
        e_helm = np.any(comp_helm != full, -1).sum()
        print(f"{d}{suf:4s}: cấy {m.sum()} px (bỏ {unfix} px vụn ngoài mũ); giáp+tóc chung vs bản hair lệch {np.any(before != hv, -1).sum()} -> {e_hair} px, "
              f"thủng {holes0} -> {holes1}; giáp+mũ vs bản full lệch {e_helm} px (lộ thêm dưới mũ)")
        if not DRY:
            Image.fromarray(base).save(S / f"{CODE}_{d}{suf}.png")
            Image.fromarray(helm).save(S / f"{HELM}_{d}{suf}.png")
