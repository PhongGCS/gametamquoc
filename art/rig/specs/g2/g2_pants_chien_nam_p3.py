"""Spec sinh tự động (art/gear_v2/make_spec.py): lớp trang bị v2 cắt theo rig hero_chien_nam."""
import copy, importlib.util
from pathlib import Path
_p = Path(__file__).resolve().parents[1] / "hero_chien_nam.py"
_s = importlib.util.spec_from_file_location("base", _p); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_m).items() if k.isupper()})
CODE = "g2_pants_chien_nam_p3"
ANIMS = _m.ANIMS
DIRS = copy.deepcopy(_m.DIRS)
SRC = {'down': 'pants_chien_nam_p3_down', 'side': 'pants_chien_nam_p3_side', 'up': 'pants_chien_nam_p3_up'}
FIX = {'down': (1038, 1127), 'side': (1033, 1123), 'up': (1054, 1127)}
HEAD_ONLY = False
ARM = {'down': {'arm_l': ([(335, 645), (402, 685), (395, 710), (367, 795), (360, 900), (280, 900), (290, 795)], (362, 660)), 'arm_r': ([(640, 695), (735, 665), (760, 900), (690, 900), (665, 800), (645, 710)], (690, 672))}, 'up': {'arm_l': ([(325, 675), (235, 635), (195, 880), (260, 880), (285, 780), (315, 710)], (280, 650)), 'arm_r': ([(585, 675), (675, 635), (715, 880), (650, 880), (625, 780), (595, 710)], (630, 650))}, 'side': {'arm_n': ([(372, 648), (456, 648), (462, 760), (484, 792), (486, 884), (394, 884), (370, 780)], (414, 628))}}   # make_spec.ARM_FIX: đa giác + xương tay theo thân trọc v2
TFILL = {'side': [{'poly': [(366, 640), (470, 640), (478, 805), (366, 805)], 'sample': (500, 760)}, {'poly': [(366, 805), (478, 805), (492, 892), (366, 892)], 'sample': (530, 850)}]}   # make_spec.TORSO_FILL
PAD_TOP = 0
PAD_X = 0
HEAD_SHIFT = 0
DIE_LIE = 3
DIE_X = 0
DIE_UP = 12
HEIGHT4 = (96 * 2 - 2 * 4) * 2   # = rig_build.HEIGHT4 (4 px ô render = 1 px ô 1x)
if DIE_X:
    def _undo(fn, root, dx):
        def f(i, nf, role):
            fr = fn(i, nf, role); fr = dict(fr); bs = dict(fr.get("bones", {}))
            if i >= DIE_LIE:
                t = dict(bs.get(root, {})); t["y"] = t.get("y", 0.0) - HEAD_SHIFT - DIE_UP; t["x"] = t.get("x", 0.0) + dx
                bs[root] = t; fr["bones"] = bs
            return fr
        return f
    ANIMS = {d: dict(A) for d, A in ANIMS.items()}
    for d, A in ANIMS.items():
        root = next(b for b, (par, _) in DIRS[d]["bones"].items() if par is None)
        nf, fps, loop, fn = A["die"]; A["die"] = (nf, fps, loop, _undo(fn, root, -DIE_X if d == "down" else DIE_X))
for d, D in DIRS.items():
    if not HEAD_ONLY and CODE.startswith("g2_armor_") and d in ("down", "up"):
        # giáp hướng trước / sau: vạt giáp hai bên hông nằm trong đa giác tay của rig → điểm trong bề ngang thân hero gốc
        # (theo từng hàng) trả về thân, không thì giơ tay (cast) xé mảng giáp lộ áo lót (rig_build.cut_parts body)
        D["body_src"] = D["src"]
    D["src"] = "/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gear_v2/out/rigsrc/" + SRC[d] + ".png"
    D["fig_h"], D["feet_y"] = FIX[d]
    if PAD_TOP:   # ảnh nguồn có thêm PAD_TOP hàng trống phía trên → dời mọi toạ độ y của rig xuống tương ứng
        X, Y = PAD_X, PAD_TOP          # = to_rig.py: khung rig rộng thêm PAD_X mỗi bên, cao thêm PAD_TOP phía trên
        D["feet_y"] += Y - round(HEAD_SHIFT * 4 * D["fig_h"] / HEIGHT4)
        D["feet_x"] += X
        D["bones"] = {b: (par, (q[0] + X, q[1] + Y)) for b, (par, q) in D["bones"].items()}
        for p in D["parts"]:
            if p.get("poly"):
                p["poly"] = [(q[0] + X, q[1] + Y) for q in p["poly"]]
            p.pop("fills", None)   # chỉ có ở lớp đầu (HEAD_ONLY) → không cắt theo bộ phận, bỏ vùng lấp
    D["parts"] = [p for p in D["parts"] if not p.get("image")]
    for p in D["parts"]:
        if p.get("name") in ARM.get(d, {}):
            p["poly"], b = ARM[d][p["name"]]
            p.pop("fills", None)
            D["bones"][p["name"]] = (D["bones"][p["name"]][0], b)
        if p.get("name") == "torso" and d in TFILL:
            p["fills"] = TFILL[d]
    # rig_build.cut_parts: mảnh vụn → bộ phận có mảng lớn gần nhất; danh sách = bộ phận được phép của món (mảng rời
    # ở bộ phận khác = rác tách lớp → bỏ)
    D["frag_nearest"] = False if HEAD_ONLY else ['torso', 'leg']
    if HEAD_ONLY:
        # tóc / mũ: KHÔNG cắt theo bộ phận cơ thể (cắt ngang vai, mất phần ngoài tay, nét viền chéo ở đường cắt):
        # cả lớp đi theo xương đầu; các bộ phận khác rỗng
        for p in D["parts"]:
            p.pop("fills", None)
            if p.get("name") == "head":
                p["poly"] = [(-5000, -5000), (5000, -5000), (5000, 5000), (-5000, 5000)]
        D["parts"].sort(key=lambda p: p.get("name") != "head")
    # vùng "đầu" của rig gốc có cạnh trên sát đỉnh đầu trọc → búi tóc / chóp mũ nhô cao bị cắt phẳng: kéo cạnh trên lên mép ảnh
    for p in D["parts"]:
        if p.get("name") == "head" and p.get("poly"):
            top = min(q[1] for q in p["poly"])
            p["poly"] = [(q[0], -2000 if q[1] == top else q[1]) for q in p["poly"]]
