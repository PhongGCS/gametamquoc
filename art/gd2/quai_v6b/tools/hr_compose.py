"""Ghép HR (kỵ binh) ở độ phân giải render 4x: ngựa (640×512) -> người cưỡi (512, hông đặt đúng điểm yên của frame,
tính từ xương body ngựa) -> lớp phủ ngựa (down: đầu, up: mông + đuôi) -> thu nhỏ K quanh gốc chân để vừa ô 160×128.
  python tools/hr_compose.py <code> <rider_code> <horse_code> <rider_frames> <horse_frames> <out_frames> [K]
Ghi <out_frames>/<code>_<dir>/<anim>_<f>.png (640×512) — ghép tiếp bằng art/mount/tools/assemble.py."""
import json
import math
import sys
from pathlib import Path
import numpy as np
from PIL import Image

code, rc, hc, RF, HF, OUT = sys.argv[1:7]
K = float(sys.argv[7]) if len(sys.argv) > 7 else 0.8
Q = Path(__file__).resolve().parents[1]
RG, HG = Q / "godot", Q / "godot_ngua"
FEET = (320, 472)              # gốc chân ngựa trong ô 4x (mount rig_build FEET4)
PADX, TOP = 200, 360
# quai_v6b (AD: ngựa bị người che ở down/up): người thu nhỏ RS quanh hông + dịch DY (4x) ở down/up
import os
RS = {"down": float(os.environ.get("RS", 0.84)), "up": float(os.environ.get("RS", 0.84)), "side": 1.0}
DY = {"down": int(os.environ.get("DYD", -14)), "up": int(os.environ.get("DYU", 10)), "side": 0}


def mat(pos, rot, scl):
    c, s = math.cos(rot), math.sin(rot)
    return np.array([[c * scl[0], -s * scl[1], pos[0]], [s * scl[0], c * scl[1], pos[1]], [0, 0, 1]])


def bone_glob(d, anim, f, bone):
    parent = {b: p for b, p, _ in d["bones"]}
    rest = {b: tuple(pos) for b, _, pos in d["bones"]}
    tr = d["anims"][anim]["tracks"]
    path = d["bone_path"]

    def g(b):
        p = path[b]
        pos = tr.get(f"{p}:position", [rest[b]] * (f + 1))[f]
        rot = tr.get(f"{p}:rotation", [0] * (f + 1))[f]
        scl = tr.get(f"{p}:scale", [(1, 1)] * (f + 1))[f]
        base = mat(d["feet4"], 0, (1, 1)) if parent[b] is None else g(parent[b])
        return base @ mat(pos, rot, scl)
    m = g(bone)
    return m[0, 2], m[1, 2]


for dname in ("down", "up", "side"):
    rd = json.loads((RG / f"rigdata_{rc}_{dname}.json").read_text())
    hd = json.loads((HG / f"rigdata_{hc}_{dname}.json").read_text())
    legs = [(b, pos) for b, p, pos in rd["bones"] if b.startswith("leg")]
    hip = (rd["feet4"][0] + sum(p[0] for _, p in legs) / len(legs),
           rd["feet4"][1] + sum(p[1] for _, p in legs) / len(legs))
    fgdir = Path(HF) / f"{hc}_{dname}fg"
    o = Path(OUT) / f"{code}_{dname}"
    o.mkdir(parents=True, exist_ok=True)
    lim = None                 # đáy chân ngựa idle (4x) — die/ngã không được lòi quá (§10 đáy y=119)
    for anim, a in sorted(hd["anims"].items(), key=lambda kv: kv[0] != "idle"):
        for f in range(a["frames"]):
            sx, sy = bone_glob(hd, anim, f, "body")
            C = Image.new("RGBA", (640 + 2 * PADX, 512 + TOP), (0, 0, 0, 0))
            C.alpha_composite(Image.open(Path(HF) / f"{hc}_{dname}" / f"{anim}_{f}.png").convert("RGBA"), (PADX, TOP))
            rider = Image.open(Path(RF) / f"{rc}_{dname}" / f"{anim}_{f}.png").convert("RGBA")
            rs = RS[dname]
            if rs != 1.0:          # thu quanh hông: điểm hip -> hip
                rider = rider.transform(rider.size, Image.AFFINE,
                                        (1 / rs, 0, hip[0] - hip[0] / rs, 0, 1 / rs, hip[1] - hip[1] / rs),
                                        resample=Image.BICUBIC)
            C.alpha_composite(rider, (round(PADX + sx - hip[0]), round(TOP + sy - hip[1] + DY[dname])))
            if fgdir.exists():
                C.alpha_composite(Image.open(fgdir / f"{anim}_{f}.png").convert("RGBA"), (PADX, TOP))
            # thu nhỏ K quanh gốc chân: điểm (PADX+FEET) -> FEET
            cx, cy = PADX + FEET[0], TOP + FEET[1]
            out = C.transform((640, 512), Image.AFFINE,
                              (1 / K, 0, cx - FEET[0] / K, 0, 1 / K, cy - FEET[1] / K), resample=Image.BICUBIC)
            al = np.asarray(out)[..., 3] > 0
            bot = int(np.nonzero(al.any(1))[0].max()) if al.any() else 0
            if lim is None:
                lim = bot
            elif bot > lim:
                sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
                sh.alpha_composite(out, (0, lim - bot))
                out = sh
            out.save(o / f"{anim}_{f}.png")
print("ghép xong", code, "K", K)
