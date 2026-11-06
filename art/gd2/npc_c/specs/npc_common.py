"""
Rig chung cho NPC (YEU_CAU_SPRITE §4): chỉ hướng down, 2 hàng idle (4) · talk (4), 10 fps.

Cắt các bộ phận từ ảnh gốc đã tách nền (art/npc/work/rgba/npc_<tên>_v1.png):
  head  — đầu (gồm râu / mũ), xoay quanh cổ;
  arm   — bắp tay rảnh bên phải màn hình (tay trái nhân vật), xoay quanh vai;
  forearm — cẳng tay + bàn tay, xoay quanh khuỷu (bone con của arm): gập lên trước ngực khi nói.
          Cắt theo đường `cut` (2 điểm, ngang qua khuỷu `elbow`). Bắp tay vẽ TRÊN cẳng tay và không kẻ viền
          mép cắt -> lúc nghỉ khuỷu liền mạch, không vệt tối. Cẳng tay giữ viền (mép trong đè lên thân vẫn rõ)
          và được lan màu thêm nửa đĩa tròn quanh khuỷu phía trên đường cắt (nằm dưới bắp tay lúc nghỉ,
          khi gập lộ ra thành đầu khuỷu tròn có viền, không lỗ hổng).
  torso — phần còn lại (thân, chân, tay cầm đồ, vũ khí dựng đứng), gắn bone body đặt tại gốc chân
          -> thở bằng co giãn dọc quanh chân, bàn chân không nhấc.
  over  — (tuỳ chọn) vật đeo nằm TRƯỚC tay (kiếm Lưu Bị): gắn thân, vẽ trên tay; chỗ tay bị che được lan màu bù.
Vùng thân bị đầu / tay che (cổ, vai) được lan màu bù để khi gật đầu, giơ tay không lộ lỗ.
"""

import math
from pathlib import Path

A = Path(__file__).resolve().parents[3]
RGBA = A / "gd2/npc_c/work/rgba"


def _clip(poly, a, b, keep_left):
    """Cắt đa giác bởi đường thẳng a->b (Sutherland–Hodgman), giữ phía trái/phải."""
    def side(p):
        v = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        return v if keep_left else -v
    out = []
    for i, cur in enumerate(poly):
        prev = poly[i - 1]
        sc, sp = side(cur), side(prev)
        if (sc >= 0) != (sp >= 0):
            t = sp / (sp - sc)
            out.append((prev[0] + t * (cur[0] - prev[0]), prev[1] + t * (cur[1] - prev[1])))
        if sc >= 0:
            out.append(cur)
    return out


def _inside(pt, poly):
    x, y = pt
    c = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i - 1], poly[i]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


def split_arm(arm, shoulder, cut, elbow=None, elbow_r=None):
    """Trả (upper_poly, forearm_poly, elbow, cap) — cap: nửa đĩa quanh khuỷu phía vai, trong đường bao tay."""
    a, b = cut
    elbow = elbow or ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    # phía chứa vai = bắp tay
    sv = (b[0] - a[0]) * (shoulder[1] - a[1]) - (b[1] - a[1]) * (shoulder[0] - a[0])
    up_left = sv > 0
    upper = _clip(arm, a, b, up_left)
    fore = _clip(arm, a, b, not up_left)
    if elbow_r is None:   # 3/4 nửa bề ngang tay dọc đường cắt (đầu khuỷu gọn, tay áo rộng không xoè cánh)
        pts = [(a[0] + (b[0] - a[0]) * t / 200, a[1] + (b[1] - a[1]) * t / 200) for t in range(201)]
        pts = [p for p in pts if _inside(p, arm)]
        elbow_r = 0.75 * max(math.dist(p, elbow) for p in pts)
    disc = [(elbow[0] + elbow_r * math.cos(2 * math.pi * k / 48), elbow[1] + elbow_r * math.sin(2 * math.pi * k / 48))
            for k in range(48)]
    caps = []
    for keep in (up_left, not up_left):      # nửa đĩa phía vai, nửa đĩa phía bàn tay
        cap = _clip(disc, a, b, keep)
        # giới hạn trong đường bao tay (không loang sang thân)
        cx, cy = sum(p[0] for p in cap) / len(cap), sum(p[1] for p in cap) / len(cap)
        region = list(arm)
        for i in range(len(cap)):
            p, q = cap[i - 1], cap[i]
            left = (q[0] - p[0]) * (cy - p[1]) - (q[1] - p[1]) * (cx - p[0]) > 0
            region = _clip(region, p, q, left)
        caps.append(region)
    return upper, fore, elbow, caps[0]


def make(name, feet_x, bottom, neck, head, shoulder, arm, neck_fill, shoulder_fill, cut, elbow=None,
         elbow_r=None, over=(), talk=None, height_px=None):
    upper, fore, elbow, cap = split_arm(arm, shoulder, cut, elbow, elbow_r)
    parts = [{"name": "head", "bone": "head", "z": 9, "poly": head}]
    for i, poly in enumerate(over):
        parts.append({"name": f"over{i}", "bone": "body", "z": 6, "poly": poly})
    parts += [
        # cẳng tay đứng trước trong danh sách -> giành điểm ảnh dưới đường cắt; lan màu thêm đầu khuỷu tròn
        # phía trên đường cắt (nằm dưới bắp tay lúc nghỉ, lộ ra khi gập)
        {"name": "forearm", "bone": "forearm", "z": 4, "poly": fore,
         "fills": [{"poly": cap, "inpaint": True}] + ([{"poly": fore, "inpaint": True}] if over else [])},
        # bắp tay vẽ trên cẳng tay, không kẻ viền mép cắt -> lúc nghỉ không có vệt ở khuỷu
        {"name": "arm", "bone": "arm", "z": 5, "poly": arm, "cut_outline": False,
         "fills": [{"poly": upper, "inpaint": True}] if over else []},
        {"name": "torso", "bone": "body", "z": 2, "poly": None,
         "fills": [{"poly": neck_fill, "inpaint": True}, {"poly": shoulder_fill, "inpaint": True}]},
    ]
    D = {
        "src": str(RGBA / f"npc_{name}_v1.png"),
        "feet_x": feet_x,
        **({"height_px": height_px} if height_px else {}),
        "bones": {
            "root": (None, (feet_x, bottom)),
            "body": ("root", (feet_x, bottom)),
            "head": ("body", neck),
            "arm": ("body", shoulder),
            "forearm": ("arm", tuple(elbow)),
        },
        "parts": parts,
        "role": {"dir": "down", "legs": (), "talk": talk or {}},
    }
    return {"down": D}


def idle(f, n, role):
    # thở: thân co giãn quanh gốc chân (chân đứng yên), đầu nhấp nhẹ, tay đung đưa, cẳng tay lắc rất nhẹ
    return {"bones": {
        "body": {"sy": [1, 0.988, 0.978, 0.988][f], "sx": [1, 1.004, 1.008, 1.004][f]},
        "head": {"y": [0, 0.3, 0.6, 0.3][f], "r": [0, 0.5, 1, 0.5][f]},
        "arm": {"r": [0, -1.5, -2.5, -1.5][f]},
        "forearm": {"r": [0, 1, 2, 1][f]},
    }}


# talk: bắp tay hơi dang ra, cẳng tay gập khuỷu đưa lên trước ngực rồi phẩy theo 2 nhịp
# (co cao / hạ thấp xen kẽ); sy < 1 = cẳng tay chĩa ra phía trước (rút ngắn phối cảnh).
# Spec có thể đổi riêng qua make(..., talk={"arm": [...], "fore": [...], "fore_sy": [...], "z": {...}}).
TALK = {"arm": [-18, -26, -20, -28], "fore": [112, 134, 120, 142], "fore_sy": [0.92, 0.86, 0.9, 0.85]}


def talk(f, n, role):
    # nói: tay gập khuỷu phẩy 2 nhịp, đầu gật / nghiêng theo, thân hơi nhún
    t = {**TALK, **role.get("talk", {})}
    return {"bones": {
        "body": {"sy": [1, 0.985, 1, 0.985][f], "r": [0, -1, 0, -1][f]},
        "head": {"r": [0, -4, 1, -3][f], "y": [0, 0.8, 0, 0.8][f]},
        "arm": {"r": t["arm"][f]},
        "forearm": {"r": t["fore"][f], "sy": t["fore_sy"][f]},
    }, "z": t.get("z", TALK_Z)}


# khi nói tay đưa lên trước ngực -> vẽ trên vật đeo hông (kiếm Lưu Bị, z 6), vẫn dưới đầu (z 9)
TALK_Z = {"arm": 8, "forearm": 7}


ANIM_LIST = {"idle": (4, 10, True, idle), "talk": (4, 10, True, talk)}
