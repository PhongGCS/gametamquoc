"""
gear/tools/strip_armor_hair.py — xoá tóc vẽ dính trong sheet giáp (hero_<hệ>_<giới>_p<n>[_fg]_<hướng>.png):
tóc chỉ lấy từ lớp tóc nhân vật hair_<hệ>_<giới>_<hướng>. Không xoá thì đội mũ (helm thay lớp tóc) chỏm tóc trong giáp lòi ra quanh vành.

Vùng xoá ở khung idle#0 = trên đường trán (mép trên da mặt − 2, như hat_v2) ∩ lớp tóc nở NEAR px;
mỗi khung khác: cùng phép quay + dời của đầu (đo trên lớp tóc như hat_v2.register).

  uv run --with pillow --with numpy python art/gear/tools/strip_armor_hair.py [--dry]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
_argv, sys.argv = sys.argv, sys.argv[:1] + ["/tmp/_unused"]
import hat_v2 as H  # noqa: E402
sys.argv = _argv

DRY = "--dry" in sys.argv
NEAR = 4


def dilate(m, r):
    out = m.copy()
    for _ in range(r):
        g = out.copy()
        g[1:] |= out[:-1]
        g[:-1] |= out[1:]
        g[:, 1:] |= out[:, :-1]
        g[:, :-1] |= out[:, 1:]
        out = g
    return out


def main():
    tot = 0
    for cls in ["chien", "muu", "cung"]:
        for g in ["nam", "nu"]:
            dn = H.head_metrics(cls, g, "down")
            for d in H.DIRS:
                hair, top, hw, cx, cut = H.head_metrics(cls, g, d)
                if cut is None:
                    cut = top + (dn[4] - dn[1])
                ref = H.frame(hair, 0, 0)[..., 3] > 40
                ry0, rx0 = np.nonzero(ref)
                c0 = (rx0.mean(), ry0.mean())
                zone0 = dilate(ref, NEAR)
                zone0[cut:] = False
                xf = {}
                for r in range(hair.shape[0] // H.CELL):
                    for c in range(hair.shape[1] // H.CELL):
                        cur = H.frame(hair, r, c)[..., 3] > 40
                        if cur.sum() >= 20:
                            xf[(r, c)] = H.register(ref, cur)
                for t in range(7):
                    for sfx in ["", "_fg"]:
                        p = H.SPR / f"hero_{cls}_{g}_p{t}{sfx}_{d}.png"
                        if not p.exists():
                            continue
                        a = np.asarray(Image.open(p).convert("RGBA")).copy()
                        n = 0
                        for (r, c), (ang, dx, dy) in xf.items():
                            z = H.rot_mask(zone0, ang, c0)
                            z = np.roll(np.roll(z, int(round(dy)), 0), int(round(dx)), 1)
                            f = a[r * H.CELL:(r + 1) * H.CELL, c * H.CELL:(c + 1) * H.CELL]
                            hit = z & (f[..., 3] > 0)
                            n += int(hit.sum())
                            f[hit, 3] = 0
                        tot += n
                        if n:
                            print(p.name, n)
                            if not DRY:
                                Image.fromarray(a).save(p)
    print("tổng", tot, "(dry)" if DRY else "")


if __name__ == "__main__":
    main()
