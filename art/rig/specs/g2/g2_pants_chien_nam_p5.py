"""Spec sinh tự động (art/gear_v2/make_spec.py): lớp trang bị v2 cắt theo rig hero_chien_nam."""
import copy, importlib.util
from pathlib import Path
_p = Path(__file__).resolve().parents[1] / "hero_chien_nam.py"
_s = importlib.util.spec_from_file_location("base", _p); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_m).items() if k.isupper()})
CODE = "g2_pants_chien_nam_p5"
ANIMS = _m.ANIMS
DIRS = copy.deepcopy(_m.DIRS)
SRC = {'down': 'pants_chien_nam_p5_down', 'side': 'pants_chien_nam_p5_side', 'up': 'pants_chien_nam_p5_up'}
FIX = {'down': (1038, 1127), 'side': (1033, 1123), 'up': (1054, 1127)}
HEAD_ONLY = False
ARM = {'down': {'arm_l': ([(335, 645), (402, 685), (395, 710), (367, 795), (360, 900), (280, 900), (290, 795)], (362, 660)), 'arm_r': ([(640, 695), (735, 665), (760, 900), (690, 900), (665, 800), (645, 710)], (690, 672))}, 'up': {'arm_l': ([(325, 675), (235, 635), (195, 880), (260, 880), (285, 780), (315, 710)], (280, 650)), 'arm_r': ([(585, 675), (675, 635), (715, 880), (650, 880), (625, 780), (595, 710)], (630, 650))}, 'side': {'arm_n': ([(365, 644), (362, 668), (362, 703), (368, 739), (371, 750), (374, 751), (374, 762), (380, 781), (380, 827), (386, 854), (391, 864), (397, 868), (441, 872), (443, 874), (469, 874), (471, 872), (470, 836), (478, 835), (478, 830), (484, 829), (484, 802), (476, 780), (460, 762), (456, 754), (452, 691), (448, 669), (437, 662), (418, 656), (387, 654), (387, 644)], (414, 628))}}   # make_spec.ARM_FIX: đa giác + xương tay theo thân trọc v2
TFILL = {'side': [{'poly': [(356, 636), (490, 636), (490, 805), (356, 805)], 'sample': (500, 760)}, {'poly': [(356, 805), (490, 805), (490, 882), (356, 882)], 'sample': (530, 850)}]}   # make_spec.TORSO_FILL
HEADFIX = {'down': {'head': [(310, -2000), (745, -2000), (745, 468), (640, 468), (630, 471), (615, 482), (600, 490), (585, 499), (565, 501), (545, 506), (520, 509), (490, 506), (470, 500), (460, 495), (445, 490), (430, 479), (415, 468), (310, 468)], 'fill': {'poly': [(415, 440), (640, 440), (640, 468), (630, 471), (615, 482), (600, 490), (585, 499), (565, 501), (545, 506), (520, 509), (490, 506), (470, 500), (460, 495), (445, 490), (430, 479), (415, 468)], 'sample': (525, 525)}}, 'up': {'head': [(220, -2000), (702, -2000), (702, 471), (220, 471)], 'fill': {'poly': [(385, 440), (540, 440), (540, 471), (385, 471)], 'sample': (460, 478)}}, 'side': {'head': [(265, -2000), (684, -2000), (684, 450), (630, 450), (615, 465), (600, 475), (580, 481), (560, 485), (540, 486), (520, 481), (500, 476), (424, 462), (415, 458), (405, 454), (395, 450), (265, 450)], 'fill': {'poly': [(424, 430), (630, 430), (630, 450), (615, 465), (600, 475), (580, 481), (560, 485), (540, 486), (520, 481), (500, 476), (424, 462)], 'sample': (480, 478)}, 'pad': [(320, 470), (450, 470), (465, 530), (482, 600), (476, 640), (468, 680), (440, 670), (397, 661), (353, 655), (320, 655)]}}   # make_spec.HEAD_FIX: mép dưới đầu theo cằm / gáy, dải da cổ sau đầu, ống tay áo (pad)
ARM_NOCUT = True   # lớp trang bị (không phải thân trọc): tay gần không kẻ viền cắt với thân / ống tay áo; vùng tô sau tay lan màu
RIDE_COLORS = {'pants': '#2E2E2E/#252525', 'shin': '#2C2C2C/#232323'}   # make_spec._ride_colors: màu chân ngồi của chính lớp (None = lớp không có chân)
RIDE_HIP = {'down': {'leg_l': (432, 925), 'leg_r': (605, 925)}, 'side': {'leg_f': (480, 925), 'leg_b': (480, 925)}, 'up': {'leg_l': (363, 925), 'leg_r': (548, 925)}}   # ride_hip.py: hông cưỡi (hông thật thân trọc v2)
RIDE_CUT = 925   # hàng ride_*: bộ phận thân bỏ điểm ảnh dưới đường này (ống đứng)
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
if HEAD_SHIFT:
    # hàng ride_*: anims_common._ride đặt root TUYỆT ĐỐI = yên - hông; hông của lớp mũ đã thấp HEAD_SHIFT px (cả lớp dời
    # xuống) → root bị nâng thêm HEAD_SHIFT, xoá mất độ hạ của mũ (client vẫn vẽ cao lên V2_HEAD_SHIFT → mũ bay trên đầu,
    # lông mũ chạm mép trên ô). Trả lại HEAD_SHIFT cho root như các hàng khác.
    def _ride_keep(fn, root):
        def f(i, nf, role):
            fr = dict(fn(i, nf, role)); bs = dict(fr.get("bones", {}))
            t = dict(bs.get(root, {})); t["y"] = t.get("y", 0.0) + HEAD_SHIFT
            bs[root] = t; fr["bones"] = bs
            return fr
        return f
    ANIMS = {d: dict(A) for d, A in ANIMS.items()}
    for d, A in ANIMS.items():
        root = next(b for b, (par, _) in DIRS[d]["bones"].items() if par is None)
        for a in ("ride_idle", "ride_walk"):
            nf, fps, loop, fn = A[a]; A[a] = (nf, fps, loop, _ride_keep(fn, root))
for d, D in DIRS.items():
    # hàng ride_*: xương hông cưỡi (gốc root) + chân ngồi v2 (rig_build D["ride"], art/gear_v2/ride_hip.py)
    _root = next(b for b, (par, _) in D["bones"].items() if par is None)
    for _lg, _q in RIDE_HIP[d].items():
        D["bones"]["rh_" + _lg] = (_root, _q)
    D["ride"] = {"bones": {_lg: "rh_" + _lg for _lg in RIDE_HIP[d]}, "cut": RIDE_CUT, "cut_parts": ["torso"],
                 "shape": "_v2", "z_side": (4, 0)}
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
        if D["ride"]["cut"] is not None:
            D["ride"]["cut"] += Y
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
    if d in HEADFIX:   # lớp không phải đầu: đầu cắt theo cằm / gáy, vai + cổ áo thuộc thân (make_spec.HEAD_FIX)
        for p in D["parts"]:
            if p.get("name") == "head":
                p["poly"] = HEADFIX[d]["head"]; p["cut_outline"] = False; p.pop("fills", None)
            elif p.get("name") == "pad":
                p["poly"] = HEADFIX[d]["pad"]; p["no_cut_with"] = ["torso"] + (["arm_n"] if ARM_NOCUT else []); p.pop("fills", None)
            elif p.get("name") == "arm_n" and ARM_NOCUT:
                # lớp trang bị: mép đa giác tay (đo trên tay trần thân trọc) cắt qua tay áo dài / vạt giáp → không kẻ viền
                # cắt với thân / ống tay áo (vạch tối ngắn trên vạt giáp nghiêng). Thân trọc giữ viền cắt: đa giác ôm sát
                # nét viền tay có sẵn, viền cắt trùng nét đó (bỏ đi thì mép cẳng tay mảnh đi khi vung qua áo)
                p["no_cut_with"] = ["torso", "pad"]
            elif p.get("name") == "torso":
                # thay dải lấp dưới cằm hero gốc. Lớp trang bị: vùng tô sau tay lấy màu lan từ chính lớp (inpaint) — điểm
                # mẫu cố định đo trên thân trọc (áo / quần) rơi vào nét viền gấu áo dài → cả mảng tô màu viền, thành
                # khấc tối ở mép dưới vạt áo khi tay vung đi
                p["fills"] = [dict(f, inpaint=True) if ARM_NOCUT else f for f in TFILL.get(d, [])] + [HEADFIX[d]["fill"]]
                p["no_cut_with"] = ["head", "pad"]
        # tay xa (arm_f = bản sao tay gần tô tối, sau thân) chỉ lộ ra từng mẩu không ra hình tay: mảng nâu mờ ở eo (cast
        # khung 2–4, gather 0–1), cục lủng lẳng dưới tay gần (atk 1–2), dải sau lưng (walk 4–5), dưới thân nằm (die).
        # Lớp v2 không có ống tay áo xa / vai xa để ghép thành tay thật → bỏ: tay xa coi như bị thân che.
        D["parts"] = [p for p in D["parts"] if p.get("name") != "arm_f"]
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
