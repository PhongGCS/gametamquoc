"""hr_compose <frames_root_ngua> <frames_root_nguoi> <out_root>: ghép frame 4x người cưỡi lên ngựa theo điểm yên từng frame
(HR_SADDLE trong specs_hr/hr_kv_ngua.py), thu cả cụm theo S quanh gốc chân, ra ô 640×512 (= 4x của 160×128).
Thứ tự lớp: down = ngựa, người, đầu ngựa (downfg); up = ngựa, người, mông+đuôi (upfg); side = ngựa, người."""
import importlib.util, sys
from pathlib import Path
import numpy as np
from PIL import Image
Q = Path(__file__).resolve().parents[1]; ART = Q.parents[1]
sys.path.insert(0, str(ART / "tools"))
from process_sprite import resize_premult  # noqa: E402
def load(name, path):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
N = load("ngua", Q / "specs_hr/hr_kv_ngua.py"); C = load("hr", Q / "specs_hr/mon_khan_vang_ky_binh.py")
FN, FP, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
CW, CH = 640, 512; FEET = (320, 472); SAD = (320, 232); HIP = (256, 424); OY = 400
S = C.S
tops = {}
for d in ("down", "up", "side"):
    od = OUT / f"{C.CODE}_{d}"; od.mkdir(parents=True, exist_ok=True)
    for anim, (nf, *_r) in C.ANIM_LIST.items():
        for f in range(nf):
            H = Image.open(FN / f"hr_kv_ngua_{d}/{anim}_{f}.png").convert("RGBA")
            R = Image.open(FP / f"hr_kv_nguoi_{d}/{anim}_{f}.png").convert("RGBA")
            dx, dy, ang = N.HR_SADDLE(d, anim, f)
            sp = (SAD[0] + 4 * dx, SAD[1] + 4 * dy + OY)
            if ang:
                R = R.rotate(-ang, resample=Image.BICUBIC, center=HIP)
            cv = Image.new("RGBA", (CW, CH + OY))
            cv.alpha_composite(H, (0, OY))
            cv.alpha_composite(R, (round(sp[0] - HIP[0]), round(sp[1] - HIP[1])))
            if d in ("down", "up"):
                cv.alpha_composite(Image.open(FN / f"hr_kv_ngua_{d}fg/{anim}_{f}.png").convert("RGBA"), (0, OY))
            a = np.asarray(cv)
            sm = resize_premult(a, (round(CW * S), round((CH + OY) * S)))
            out = Image.new("RGBA", (CW, CH))
            ox = round(FEET[0] - FEET[0] * S); oy = round(FEET[1] - (FEET[1] + OY) * S)
            out.alpha_composite(Image.fromarray(sm).crop((max(0, -ox), max(0, -oy), sm.shape[1], sm.shape[0])), (max(0, ox), max(0, oy)))
            out.save(od / f"{anim}_{f}.png")
            al = np.asarray(out)[..., 3] > 40
            ys = np.nonzero(al.any(1))[0]
            tops.setdefault(d, []).append(int(ys.min()) if len(ys) else 999)
print({d: (min(v), max(v)) for d, v in tops.items()}, "đỉnh (4x, ô 512) min/max")
