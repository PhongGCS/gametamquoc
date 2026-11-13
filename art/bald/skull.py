"""art/bald/skull.py — SỌ MỘT BẢN: đo sọ trên sheet P1 @2x đã render (bề ngang cách đỉnh 32 px, khung idle#0),
cập nhật hệ số skull.json (nhân dồn) cho mỗi hero × hướng về cỡ chuẩn TARGET. Chạy → render lại P1 → chạy lại tới khi lệch ≤ 1 px.
  uv run --with pillow --with numpy python art/bald/skull.py"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent
TARGET = 73
J = HERE / "skull.json"
sk = json.loads(J.read_text()) if J.exists() else {}
for h in ["chien_nam", "chien_nu", "muu_nam", "muu_nu", "cung_nam", "cung_nu"]:
    for d in ["down", "side", "up"]:
        a = np.asarray(Image.open(HERE / f"out/hero_{h}_p1/hero_{h}_p1_{d}@2x.png"))[:256, :256, 3] > 100
        t = np.nonzero(a.any(1))[0][0]
        w = int(a[t + 32].sum())
        f0 = sk.setdefault(h, {}).get(d, 1.0)
        sk[h][d] = round(f0 * TARGET / w, 4)
        print(f"{h} {d}: W {w} → hệ số {sk[h][d]}")
J.write_text(json.dumps(sk, indent=1))
