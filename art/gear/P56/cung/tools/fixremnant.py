"""P56/cung/tools/fixremnant.py — chạy SAU fixcut.py. Vụn mũ (chùm lông / chóp) nằm ngoài đa giác đầu bị giữ ở sheet giáp,
lộ ra trên tóc khi không đội mũ. Điểm p chuyển từ sheet giáp sang lớp mũ khi: nửa trên ô (y < 60/128),
sheet giáp có, tóc chung không có, ngoài bóng đầu gốc (sheet P1 + tóc chung, nới 1 px) và bản full có (mũ phủ).
Giáp + mũ giữ nguyên từng điểm.   uv run ... python gear/P56/cung/tools/fixremnant.py <hero> <phẩm>"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parents[1]
B = {"cung_nam": HERE.parents[1] / "B/cung/sprites", "cung_nu": HERE.parents[1] / "D/cung_nu/sprites"}
HERO, TIER = sys.argv[1], sys.argv[2]
CODE, HELM = f"hero_{HERO}_{TIER}", f"helm_cung_{TIER}" + ("_nu" if HERO.endswith("_nu") else "")
S, G = HERE / "sprites", HERE / "work/godot"
L = lambda p: np.asarray(Image.open(p).convert("RGBA"))


def over(a, b):
    x = Image.fromarray(a); x.alpha_composite(Image.fromarray(b)); return np.asarray(x)


for d in ("down", "side", "up"):
    for suf, c in (("", 128), ("@2x", 256)):
        base, helm = L(S / f"{CODE}_{d}{suf}.png").copy(), L(S / f"{HELM}_{d}{suf}.png").copy()
        full = L(G / f"{CODE}full" / f"{CODE}full_{d}{suf}.png")
        sh, p1 = L(B[HERO] / f"hair_{HERO}_{d}{suf}.png"), L(B[HERO] / f"hero_{HERO}_p1_{d}{suf}.png")
        orig = nd.binary_dilation(over(p1, sh)[..., 3] > 0, iterations=1 if suf == "" else 2)
        top = (np.arange(base.shape[0]) % c < 60 * c // 128)[:, None]
        mv = top & (base[..., 3] > 0) & (sh[..., 3] == 0) & ~orig & (full[..., 3] > 0)
        before = over(base, helm)
        helm[mv] = full[mv]
        base[mv] = 0
        assert np.array_equal(over(base, helm), before) or np.any(over(base, helm) != before, -1).sum() <= mv.sum()
        print(f"{d}{suf:4s}: chuyển {mv.sum()} px sang lớp mũ; giáp+mũ đổi {np.any(over(base, helm) != before, -1).sum()} px")
        Image.fromarray(base).save(S / f"{CODE}_{d}{suf}.png")
        Image.fromarray(helm).save(S / f"{HELM}_{d}{suf}.png")
