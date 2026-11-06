"""P56/cung/tools/fixspeck.py — chạy SAU fixremnant. Vụn ≤ 40 px (1x) / ≤ 160 px (@2x) khi ghép giáp + tóc chung:
điểm vụn của sheet giáp chuyển sang lớp mũ (lớp mũ đã phủ thì chỉ xoá ở sheet) -> giáp + mũ giữ nguyên từng điểm.
  uv run ... python gear/P56/cung/tools/fixspeck.py <hero> <phẩm>"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parents[1]
B = {"cung_nam": HERE.parents[1] / "B/cung/sprites", "cung_nu": HERE.parents[1] / "D/cung_nu/sprites"}
HERO, TIER = sys.argv[1], sys.argv[2]
CODE, HELM = f"hero_{HERO}_{TIER}", f"helm_cung_{TIER}" + ("_nu" if HERO.endswith("_nu") else "")
S = HERE / "sprites"
L = lambda p: np.asarray(Image.open(p).convert("RGBA"))


def over(a, b):
    x = Image.fromarray(a); x.alpha_composite(Image.fromarray(b)); return np.asarray(x)


for d in ("down", "side", "up"):
    for suf, c, lim in (("", 128, 40), ("@2x", 256, 160)):
        base, helm = L(S / f"{CODE}_{d}{suf}.png").copy(), L(S / f"{HELM}_{d}{suf}.png").copy()
        sh = L(B[HERO] / f"hair_{HERO}_{d}{suf}.png")
        before = over(base, helm)
        comp = over(base, sh)
        mv = np.zeros(base.shape[:2], bool)
        for r in range(base.shape[0] // c):
            for f in range(base.shape[1] // c):
                sl = np.s_[r * c:(r + 1) * c, f * c:(f + 1) * c]
                a = comp[sl][..., 3] > 0
                lab, n = nd.label(a, structure=np.ones((3, 3)))
                if n < 2:
                    continue
                sz = nd.sum(a, lab, range(1, n + 1))
                mv[sl] = np.isin(lab, 1 + np.nonzero(sz <= lim)[0]) & (base[sl][..., 3] > 0) & (sh[sl][..., 3] == 0)
        put = mv & (helm[..., 3] == 0)
        helm[put] = base[put]
        base[mv] = 0
        e = np.any(over(base, helm) != before, -1).sum()
        print(f"{d}{suf:4s}: vụn {mv.sum()} px (sang mũ {put.sum()}); giáp+mũ đổi {e} px")
        Image.fromarray(base).save(S / f"{CODE}_{d}{suf}.png")
        Image.fromarray(helm).save(S / f"{HELM}_{d}{suf}.png")
