"""P34/cung/tools/fgcheck.py — đo px lớp fg nằm trong vùng điểm cấy của fixcut (sheet giao khác sheet gốc work/orig_sheets)."""
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parents[1]
S, O = HERE / "sprites", HERE / "work/orig_sheets"
L = lambda p: np.asarray(Image.open(p).convert("RGBA"))
tot = 0
for h in ("cung_nam", "cung_nu"):
    for t in ("p3", "p4"):
        for d in ("down", "side", "up"):
            for suf, c in (("", 128), ("@2x", 256)):
                code = f"hero_{h}_{t}"
                b, o, fg = L(S / f"{code}_{d}{suf}.png"), L(O / f"{code}_{d}{suf}.png"), L(S / f"{code}_fg_{d}{suf}.png")
                ins = np.any(b != o, -1) & (b[..., 3] > 0)          # điểm cấy (đang có trong sheet giao)
                hit = ins & (fg[..., 3] > 0) & np.all(fg == b, -1)   # fg mang màu điểm cấy (không phải màu gốc)
                same_o = int((ins & (fg[..., 3] > 0) & np.all(fg == o, -1)).sum())
                fr = sorted({(y // c, x // c) for y, x in zip(*np.nonzero(hit))})
                tot += int(hit.sum()) if suf == "" else 0
                print(f"{code} {d}{suf}: fg mang điểm cấy {int(hit.sum())} px ({len(fr)} frame); fg ở vị trí cấy nhưng giữ màu gốc {same_o} px")
print("TỔNG 1x:", tot)
