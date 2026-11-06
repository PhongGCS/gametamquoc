"""
Spec rig cho giáp theo phẩm (KE_HOACH_TRANG_BI §2.1): dùng NGUYÊN đa giác / xương / animation của
art/rig/specs/hero_<hệ>_<giới>.py, chỉ thay ảnh gốc bằng ảnh giáp vẽ lại cùng khung (gear/work/rgba).

Biến thể (cùng rig, khác ảnh gốc) -> 3 lần render, rồi gear/tools/layers.py lấy lớp bằng hiệu ảnh:
  face : giáp, đầu bỏ mũ       -> sheet giáp  hero_<hệ>_<giới>_p<n>_<dir>.png
  full : giáp + mũ phẩm này    -> lớp mũ      helm_<hệ>_p<n>_<dir>.png   (= full khác face)
  hair : giáp + đầu gốc không mũ -> lớp tóc   hair_<hệ>_<giới>_<dir>.png (= hair khác face)
Vũ khí ẩn (visible False): game gắn vũ khí riêng theo hand_anchor.json. Cuốc (gather) giữ nguyên.
"""
import copy
import importlib.util
from pathlib import Path

A = Path(__file__).resolve().parents[5]          # art/

# chiều cao người + gốc chân đo trên ảnh gốc rig cũ (buoc2/work/rgba/<hero>_<dir>_rig_v1.png)
REF = {"chien_nam": {"down": (1038, 1127), "side": (1033, 1123), "up": (1054, 1127)}}


# hướng side: vùng thân sau tay tô phẳng màu chất liệu trung (inpaint loang đỏ viền / da khi tay vung); điểm lấy mẫu trong ảnh _face
SIDE_TORSO = (401, 795)   # ngà bóng #B7AFA0 P6 (ngà trung #D8D2C4 thành mảng phẳng sáng nổi khi tay vung)

# FIX56: vùng tô thân sau tay có hoa văn (FIX56/chien/tools/rig_build_tex.py): dây lưng / viền nối ngang từ lưng
# + đóng dấu vân mây vàng lấy từ ngực ảnh nam P6 side (khung 505,645–562,692). Chỉ có tác dụng khi render qua chain_tex.sh.
SIDE_TEX = {"texture": (505, 645, 562, 692),
            "texture_src": str(A / "gear/P56/chien/nam_p6/work/rgba/chien_nam_p6_side_face.png")}


def load_hero(hero):
    s = importlib.util.spec_from_file_location(f"hero_{hero}", A / f"rig/specs/hero_{hero}.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def make(hero, tier, variant, weapon=None):
    """weapon: ảnh vũ khí (gear/work/rgba/weapon_<loai>_<p>.png) -> hiện vũ khí đó (bản xem trước / đối chiếu)."""
    m = load_hero(hero)
    dirs = {}
    for d, D in m.DIRS.items():
        D = copy.deepcopy(D)
        D["src"] = str(A / f"gear/P56/chien/nam_p6/work/rgba/{hero}_{tier}_{d}_{variant}.png")
        D["fig_h"], D["feet_y"] = REF[hero][d]
        for p in D["parts"]:
            # P4 hướng ngang: vùng thân sau tay gần có dây lưng + viền gấu đỏ cắt ngang -> inpaint loang đỏ;
            # tô phẳng màu thép trung (365,870) — (580,930) sáng quá thành mảng phẳng nổi; lấy mẫu (điểm cũ 540,860 rơi vào da tay -> mảng da trên thân) thay vì inpaint (lộ ra khi tay vung)
            if SIDE_TORSO and d == "side" and p["name"] == "torso":
                p["fills"] = [{"poly": f["poly"], "sample": SIDE_TORSO, **SIDE_TEX} for f in p["fills"]]
            if p["name"] == "weapon":
                if weapon:
                    p["image"] = str(A / weapon)
                else:
                    p["visible"] = False
        dirs[d] = D
    return m, dirs
