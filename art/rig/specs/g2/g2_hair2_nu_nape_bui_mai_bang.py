"""Spec sinh tự động (art/gear_v2/make_spec.py): lớp trang bị v2 cắt theo rig hero_chien_nam."""
import copy, importlib.util
from pathlib import Path
_p = Path(__file__).resolve().parents[1] / "hero_chien_nam.py"
_s = importlib.util.spec_from_file_location("base", _p); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_m).items() if k.isupper()})
CODE = "g2_hair2_nu_nape_bui_mai_bang"
ANIMS = _m.ANIMS
DIRS = copy.deepcopy(_m.DIRS)
SRC = {'down': 'hair2_nu_nape_bui_mai_bang_down', 'side': 'hair2_nu_nape_bui_mai_bang_side', 'up': 'hair2_nu_nape_bui_mai_bang_up'}
FIX = {'down': (1038, 1127), 'side': (1033, 1123), 'up': (1054, 1127)}
HEAD_ONLY = True
ARM = {}   # make_spec.ARM_FIX: đa giác + xương tay theo thân trọc v2
TFILL = {}   # make_spec.TORSO_FILL
HEADFIX = {}   # make_spec.HEAD_FIX: mép dưới đầu theo cằm / gáy, dải da cổ sau đầu, ống tay áo (pad)
LEGS = {}   # make_spec.LEG_FIX: chân nghiêng nữ = 1 cụm + bản sao tối phía sau
ARM_NOCUT = True   # lớp trang bị (không phải thân trọc): tay gần không kẻ viền cắt với thân / ống tay áo
RIDE_COLORS = None   # make_spec._ride_colors: màu chân ngồi của chính lớp (None = lớp không có chân)
RIDE_HIP = {'down': {'leg_l': (457, 925), 'leg_r': (603, 925)}, 'side': {'leg_f': (459, 925), 'leg_b': (459, 925)}, 'up': {'leg_l': (377, 925), 'leg_r': (533, 925)}}   # ride_hip.py: hông cưỡi (hông thật thân trọc v2)
RIDE_CUT = None   # hàng ride_*: bộ phận thân bỏ điểm ảnh dưới đường này (ống đứng)
PAD_TOP = 480
PAD_X = 300
HEAD_SHIFT = 0
DIE_LIE = 3
DIE_X = 24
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
    if d in LEGS:   # make_spec.LEG_FIX: cụm chân vẽ sẵn = 1 bộ phận, chân kia = bản sao tối phía sau, cùng điểm xoay
        _L = LEGS[d]
        for p in D["parts"]:
            if p.get("name") == _L["main"]:
                p["poly"] = _L["poly"]; p["fills"] = _L["fills"]
            elif p.get("name") == _L["copy"]:
                p.pop("poly", None); p.pop("fills", None)
                p.update(copy_of=_L["main"], darken=_L["darken"], z=_L["z"])
        for _b in (_L["main"], _L["copy"]):
            D["bones"][_b] = (D["bones"][_b][0], _L["bone"])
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
                p["fills"] = list(TFILL.get(d, [])) + [HEADFIX[d]["fill"]]   # thay dải lấp dưới cằm hero gốc
                p["no_cut_with"] = ["head", "pad"]
        # tay xa (arm_f = bản sao tay gần tô tối, sau thân) chỉ lộ ra từng mẩu không ra hình tay: mảng nâu mờ ở eo (cast
        # khung 2–4, gather 0–1), cục lủng lẳng dưới tay gần (atk 1–2), dải sau lưng (walk 4–5), dưới thân nằm (die).
        # Lớp v2 không có ống tay áo xa / vai xa để ghép thành tay thật → bỏ: tay xa coi như bị thân che.
        D["parts"] = [p for p in D["parts"] if p.get("name") != "arm_f"]
    # rig_build.cut_parts: mảnh vụn → bộ phận có mảng lớn gần nhất; danh sách = bộ phận được phép của món (mảng rời
    # ở bộ phận khác = rác tách lớp → bỏ)
    D["frag_nearest"] = False if HEAD_ONLY else True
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
