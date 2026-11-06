"""FIX56/icon/tools/histcmp.py <phẩm> — so màu icon giáp/mũ (trước | sau) với sprite 1x cùng bộ (hero_<hệ>_nam_p<n>_down / helm_<hệ>_p<n>_down):
- khớp% = phần px icon (trừ viền #2A1A12, lòng mũ #2B2321) có màu chiếm ≥ 0,3 % sprite;
- L1 = khoảng cách L1 giữa 2 histogram màu §6 (trừ viền, lòng mũ; sprite trừ màu da/tóc không có trong icon nào) — nhỏ hơn là gần hơn."""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
from PIL import Image

H = Path(__file__).resolve().parents[1]
SP = H.parents[3] / "client/assets/sprites"
SKIP = {(0x2A, 0x1A, 0x12), (0x2B, 0x23, 0x21)}


def hist(p):
    a = np.asarray(Image.open(p).convert("RGBA"))
    c = Counter(map(tuple, a[a[..., 3] > 128][:, :3]))
    for s in SKIP:
        c.pop(s, None)
    t = sum(c.values())
    return {k: v / t for k, v in c.items()}


def cmp(icon, spr):
    hi, hs = hist(icon), hist(spr)
    match = sum(v for k, v in hi.items() if hs.get(k, 0) >= 0.003)
    keys = set(hi)
    hs2 = {k: v for k, v in hs.items() if k in keys}
    t = sum(hs2.values()) or 1
    l1 = sum(abs(hi.get(k, 0) - hs2.get(k, 0) / t) for k in keys)
    return match * 100, l1


n = int(sys.argv[1])
for k in ("chien", "muu", "cung"):
    for slot, spr in (("armor", f"hero_{k}_nam_p{n}_down.png"), ("helmet", f"helm_{k}_p{n}_down.png")):
        name = f"icon_{slot}_{k}_p{n}.png"
        if not (H / "out" / name).exists():
            continue
        b = cmp(H / "before" / name, SP / spr)
        a = cmp(H / "out" / name, SP / spr)
        print(f"{name[:-4]:22s} vs {spr:26s} khớp {b[0]:5.1f}% -> {a[0]:5.1f}% | L1 {b[1]:.2f} -> {a[1]:.2f}")
