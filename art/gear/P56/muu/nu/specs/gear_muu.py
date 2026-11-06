"""
Spec rig giáp theo phẩm cho muu_nu (nhánh D-muu_nu) — tổng quát từ gear/specs/gear_common.py (M0).
Dùng NGUYÊN đa giác / xương / animation của art/rig/specs/hero_muu_nu.py, chỉ thay ảnh gốc.
Biến thể: face (sheet giáp) · full (giáp + khăn) · hair (giáp + đầu gốc) · fan (xem trước: full + quạt gốc)
          maska / maskb (face + vũ khí = chữ nhật đặc 2 màu) · maskhi (maska, vũ khí luôn z 50 -> vùng chữ nhật đủ)
Chữ nhật mask: height_frac 1.0, grip_frac 0.70, ngang 0,35 chiều cao -> trùm cả quạt (0.30 / 0.88) lẫn trượng.
"""
import copy
import importlib.util
from pathlib import Path

import numpy as np
from PIL import Image

A = Path(__file__).resolve().parents[5]          # art/
B = Path(__file__).resolve().parents[1]          # art/gear/P56/muu/nu
HERO = "muu_nu"
TORSO_SAMPLE = {"p5": (442, 666), "p6": (595, 993)}    # P5 đen #2B2A30, P6 ngà sáng
MASK_FRAC = {"height_frac": 1.0, "grip_frac": 0.70}


def load_hero():
    s = importlib.util.spec_from_file_location(f"hero_{HERO}", A / f"rig/specs/hero_{HERO}.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def ref(d):
    a = np.asarray(Image.open(A / f"buoc2/work/rgba/{HERO}_{d}_rig_v1.png").convert("RGBA"))[..., 3] > 127
    ys = np.nonzero(a.any(1))[0]
    return int(ys.max() - ys.min() + 1), int(ys.max())


def make(tier, variant):
    m = load_hero()
    src_v = {"fan": "full", "maska": "face", "maskb": "face", "maskhi": "face"}.get(variant, variant)
    dirs = {}
    for d, D in m.DIRS.items():
        D = copy.deepcopy(D)
        D["src"] = str(B / f"work/rgba/{HERO}_{tier}_{d}_{src_v}.png")
        D["fig_h"], D["feet_y"] = ref(d)
        D["crop_full"] = True     # lưới lấy mẫu cố định -> thân giống hệt giữa các biến thể (lớp hiệu ảnh sạch)
        for p in D["parts"]:
            if d == "side" and p["name"] == "torso" and tier in TORSO_SAMPLE:
                # vùng thân sau tay (side): inpaint loang vàng/ngọc thành mảng nâu -> tô phẳng màu chất liệu trung
                p["fills"] = [{"poly": p["fills"][0]["poly"], "sample": TORSO_SAMPLE[tier]}] + p["fills"][1:]
            if p["name"] != "weapon":
                continue
            if variant == "fan":                                 # xem trước: quạt cùng phẩm của nhánh A
                w = A / f"gear/P56/weapon/work/rgba/weapon_quat_{tier}.png"     # quạt P5/P6 của nhánh P56-weapon
                p["image"] = str(w if w.exists() else A / "gear/A/work/rgba/weapon_quat_p4.png")
                p.update({"height_frac": 0.3, "grip_frac": 0.88})
            elif variant.startswith("mask"):
                col = "b" if variant == "maskb" else "a"
                p["image"] = str(B / f"work/rgba/weapon_mask_{col}.png")
                p.update(MASK_FRAC)
            else:
                p["visible"] = False
        dirs[d] = D
    anims = m.ANIMS
    alist = m.ANIM_LIST
    if variant == "maskhi":
        def hi(fn):
            def g(f, n, role):
                fr = fn(f, n, role)
                fr = dict(fr)
                fr["z"] = {**fr.get("z", {}), "weapon": 50}
                return fr
            return g
        alist = {k: (v[0], v[1], v[2], hi(v[3])) for k, v in m.ANIM_LIST.items()}
        anims = {d: alist for d in dirs}
    return m, dirs, anims, alist
