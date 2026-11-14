"""make_spec.py <code> <name_down> <name_side> <name_up> → art/rig/specs/g2/<code>.py dựa trên hero_chien_nam:
src = out/rigsrc/<name>.png, khoá fig_h/feet_y/feet_x theo ảnh rig Nam gốc, bỏ bộ phận vũ khí/công cụ (image)."""
import sys, os, numpy as np
from PIL import Image
code, *names = sys.argv[1:]
os.makedirs('../rig/specs/g2', exist_ok=True)
G = os.path.abspath('out/rigsrc')
FIX = {}
for d in ('down', 'side', 'up'):
    a = np.asarray(Image.open(f'../buoc2/work/rgba/chien_nam_{d}_rig_v1.png'))[..., 3] > 127; ys = np.nonzero(a)[0]
    FIX[d] = (int(ys.max() - ys.min() + 1), int(ys.max()))
head_only = 'hair2' in code or 'helmet' in code
PAD_TOP = 480 if head_only else 0   # = to_rig.py PAD_TOP: khung rig tóc / mũ cao thêm phía trên (lông mũ / búi tóc cao không bị cắt)
# mũ: cả lớp vẽ thấp xuống HEAD_SHIFT px (ô 1x) trong ô 128 → thêm chỗ phía trên cho lông mũ / tua cao (ô thân chỉ còn
# ~14 px trên đỉnh đầu ở khung "cast" cao nhất); client (gear_draw.gd V2_HEAD_SHIFT) vẽ lớp mũ cao lên đúng chừng ấy.
# Riêng hàng "die" từ khung DIE_LIE (đã nằm xuống: đầu sát đáy, lông mũ ngả sang trái ra ngoài ô): thay vì dời xuống thì
# dời sang PHẢI HEAD_SHIFT px (bù bằng xương gốc); client dời ngược lại đúng khung đó.
# Tóc: búi / đuôi đã vừa ô, tóc dài chạm đáy nếu dời → không dời.
HEAD_SHIFT = 24 if 'helmet' in code else 0
DIE_LIE = 3   # = gear_draw.gd V2_DIE_LIE
DIE_X = 24 if head_only else 0   # tóc dài / đuôi ngựa cũng ngả ra ngoài ô khi nằm → mọi lớp đầu dời phải ở khung nằm
# hướng "down": xác ngã đầu về bên PHẢI ô → dời sang TRÁI. Mọi hướng: nâng thêm DIE_UP px (đuôi ngựa nằm chạm đáy ô).
DIE_UP = 12   # = gear_draw.gd V2_DIE_UP
# bộ phận được phép của từng món (rig_build.cut_parts frag_nearest). Thắt lưng / dây cổ / ngọc bội: cả lớp đi theo thân
# ('whole'); quần / giày / bao tay: mảng liền phải chạm đa giác chân / tay (thân không có đa giác → không làm mốc được)
ALLOW = {'pants': ['torso', 'leg'], 'boots': ['leg'], 'belt': 'whole', 'neck': 'whole', 'jade': 'whole', 'gloves': ['arm']}
src = dict(zip(('down', 'side', 'up'), names))
# Tay thân trọc v2 (hướng trước / lưng) không trùng đa giác tay của rig hero_chien_nam (tay hero gốc dang xa thân hơn):
# cast hướng lưng tay nữ không giơ, còn "tay ma" đứng yên cạnh hông. Đa giác + xương vai đo trên body_<giới>_<hướng>.png
# (cẳng tay từ dưới mép tay áo tới bàn tay; bắp tay dưới tay áo vẫn thuộc thân như rig gốc). Dùng cho MỌI lớp không phải đầu
# → mọi lớp cùng giới cắt tay giống thân trọc, đi đúng xương tay.
ARM_FIX = {
    ('nu', 'down'): {'arm_l': ([(372, 662), (437, 662), (432, 695), (407, 790), (402, 900), (340, 900), (350, 790)], (400, 662)),
                     'arm_r': ([(620, 670), (705, 650), (735, 900), (675, 900), (662, 805), (632, 700)], (665, 664))},
    ('nam', 'down'): {'arm_l': ([(335, 645), (402, 685), (395, 710), (367, 795), (360, 900), (280, 900), (290, 795)], (362, 660)),
                      'arm_r': ([(640, 695), (735, 665), (760, 900), (690, 900), (665, 800), (645, 710)], (690, 672))},
    ('nu', 'up'): {'arm_l': ([(345, 680), (285, 655), (235, 900), (295, 900), (305, 805), (338, 730)], (315, 662)),
                   'arm_r': ([(560, 680), (620, 655), (670, 900), (610, 900), (600, 805), (567, 730)], (590, 662))},
    ('nam', 'up'): {'arm_l': ([(325, 675), (235, 635), (195, 880), (260, 880), (285, 780), (315, 710)], (280, 650)),
                    'arm_r': ([(585, 675), (675, 635), (715, 880), (650, 880), (625, 780), (595, 710)], (630, 650))},
    # nghiêng: tay gần (arm_n) của rig gốc trùm từ khuỷu xuống tận ống quần, còn tay thân trọc v2 cao hơn (cẳng tay từ mép
    # tay áo ~y645 tới bàn tay ~y880) → vung tay (atk / cast / gather) bê theo cả một khối quần / áo hình chữ nhật.
    # Đa giác ôm sát cẳng tay + bàn tay v2, xương ở vai (dưới tay áo). arm_f vẫn là copy_of arm_n.
    ('nam', 'side'): {'arm_n': ([(372, 648), (456, 648), (462, 760), (484, 792), (486, 884), (394, 884), (370, 780)], (414, 628))},
    ('nu', 'side'): {'arm_n': ([(384, 643), (448, 643), (453, 760), (472, 792), (472, 902), (394, 902), (382, 780)], (416, 623))},
}
# chỗ trống sau tay (nghiêng) khi tay vung đi: tô phẳng màu áo (trên vạt áo) / màu quần (dưới) lấy mẫu trên thân.
# Không "inpaint": lan màu kéo theo viền hồng tím ở mép ảnh thân → vệt tím trên hông.
TORSO_FILL = {('nam', 'side'): [{"poly": [(366, 640), (470, 640), (478, 805), (366, 805)], "sample": (500, 760)},
                                {"poly": [(366, 805), (478, 805), (492, 892), (366, 892)], "sample": (530, 850)}],
              ('nu', 'side'): [{"poly": [(378, 636), (460, 636), (468, 810), (378, 810)], "sample": (495, 720)},
                               {"poly": [(378, 810), (468, 810), (478, 908), (378, 908)], "sample": (520, 870)}]}
gender = 'nu' if ('_nu_' in code or code.endswith('_nu')) else 'nam'
ARM = {} if head_only else {d: v for (g, d), v in ARM_FIX.items() if g == gender}
TFILL = {} if head_only else {d: v for (g, d), v in TORSO_FILL.items() if g == gender}
open(f'../rig/specs/g2/{code}.py', 'w').write(f'''"""Spec sinh tự động (art/gear_v2/make_spec.py): lớp trang bị v2 cắt theo rig hero_chien_nam."""
import copy, importlib.util
from pathlib import Path
_p = Path(__file__).resolve().parents[1] / "hero_chien_nam.py"
_s = importlib.util.spec_from_file_location("base", _p); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
globals().update({{k: v for k, v in vars(_m).items() if k.isupper()}})
CODE = "{code}"
ANIMS = _m.ANIMS
DIRS = copy.deepcopy(_m.DIRS)
SRC = {src!r}
FIX = {FIX!r}
HEAD_ONLY = {head_only!r}
ARM = {ARM!r}   # make_spec.ARM_FIX: đa giác + xương tay theo thân trọc v2
TFILL = {TFILL!r}   # make_spec.TORSO_FILL
PAD_TOP = {PAD_TOP}
PAD_X = {300 if head_only else 0}
HEAD_SHIFT = {HEAD_SHIFT}
DIE_LIE = {DIE_LIE}
DIE_X = {DIE_X}
DIE_UP = {DIE_UP}
HEIGHT4 = (96 * 2 - 2 * 4) * 2   # = rig_build.HEIGHT4 (4 px ô render = 1 px ô 1x)
if DIE_X:
    def _undo(fn, root, dx):
        def f(i, nf, role):
            fr = fn(i, nf, role); fr = dict(fr); bs = dict(fr.get("bones", {{}}))
            if i >= DIE_LIE:
                t = dict(bs.get(root, {{}})); t["y"] = t.get("y", 0.0) - HEAD_SHIFT - DIE_UP; t["x"] = t.get("x", 0.0) + dx
                bs[root] = t; fr["bones"] = bs
            return fr
        return f
    ANIMS = {{d: dict(A) for d, A in ANIMS.items()}}
    for d, A in ANIMS.items():
        root = next(b for b, (par, _) in DIRS[d]["bones"].items() if par is None)
        nf, fps, loop, fn = A["die"]; A["die"] = (nf, fps, loop, _undo(fn, root, -DIE_X if d == "down" else DIE_X))
for d, D in DIRS.items():
    if not HEAD_ONLY and CODE.startswith("g2_armor_") and d in ("down", "up"):
        # giáp hướng trước / sau: vạt giáp hai bên hông nằm trong đa giác tay của rig → điểm trong bề ngang thân hero gốc
        # (theo từng hàng) trả về thân, không thì giơ tay (cast) xé mảng giáp lộ áo lót (rig_build.cut_parts body)
        D["body_src"] = D["src"]
    D["src"] = "{G}/" + SRC[d] + ".png"
    D["fig_h"], D["feet_y"] = FIX[d]
    if PAD_TOP:   # ảnh nguồn có thêm PAD_TOP hàng trống phía trên → dời mọi toạ độ y của rig xuống tương ứng
        X, Y = PAD_X, PAD_TOP          # = to_rig.py: khung rig rộng thêm PAD_X mỗi bên, cao thêm PAD_TOP phía trên
        D["feet_y"] += Y - round(HEAD_SHIFT * 4 * D["fig_h"] / HEIGHT4)
        D["feet_x"] += X
        D["bones"] = {{b: (par, (q[0] + X, q[1] + Y)) for b, (par, q) in D["bones"].items()}}
        for p in D["parts"]:
            if p.get("poly"):
                p["poly"] = [(q[0] + X, q[1] + Y) for q in p["poly"]]
            p.pop("fills", None)   # chỉ có ở lớp đầu (HEAD_ONLY) → không cắt theo bộ phận, bỏ vùng lấp
    D["parts"] = [p for p in D["parts"] if not p.get("image")]
    for p in D["parts"]:
        if p.get("name") in ARM.get(d, {{}}):
            p["poly"], b = ARM[d][p["name"]]
            p.pop("fills", None)
            D["bones"][p["name"]] = (D["bones"][p["name"]][0], b)
        if p.get("name") == "torso" and d in TFILL:
            p["fills"] = TFILL[d]
    # rig_build.cut_parts: mảnh vụn → bộ phận có mảng lớn gần nhất; danh sách = bộ phận được phép của món (mảng rời
    # ở bộ phận khác = rác tách lớp → bỏ)
    D["frag_nearest"] = False if HEAD_ONLY else {ALLOW.get(code.split("_")[1], True)!r}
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
''')
print('spec', code)
