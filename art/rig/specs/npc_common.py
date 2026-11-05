"""
Rig chung cho NPC (YEU_CAU_SPRITE §4): chỉ hướng down, 2 hàng idle (4) · talk (4), 10 fps.

Cắt 3 bộ phận từ ảnh gốc đã tách nền (art/npc/work/rgba/npc_<tên>_v1.png):
  head  — đầu (gồm râu / mũ), xoay quanh cổ;
  arm   — tay rảnh bên phải màn hình (tay trái nhân vật), xoay quanh vai: vung khi nói;
  torso — phần còn lại (thân, chân, tay cầm đồ, vũ khí dựng đứng), gắn bone body đặt tại gốc chân
          -> thở bằng co giãn dọc quanh chân, bàn chân không nhấc.
  over  — (tuỳ chọn) vật đeo nằm TRƯỚC tay (kiếm Lưu Bị): gắn thân, vẽ trên tay; chỗ tay bị che được lan màu bù.
Vùng thân bị đầu / tay che (cổ, vai) được lan màu bù để khi gật đầu, giơ tay không lộ lỗ.
"""

from pathlib import Path

A = Path(__file__).resolve().parents[2]
RGBA = A / "npc/work/rgba"


def make(name, feet_x, bottom, neck, head, shoulder, arm, neck_fill, shoulder_fill, over=()):
    parts = [{"name": "head", "bone": "head", "z": 6, "poly": head}]
    for i, poly in enumerate(over):
        parts.append({"name": f"over{i}", "bone": "body", "z": 5, "poly": poly})
    parts += [
        {"name": "arm", "bone": "arm", "z": 4, "poly": arm,
         "fills": [{"poly": arm, "inpaint": True}] if over else []},
        {"name": "torso", "bone": "body", "z": 2, "poly": None,
         "fills": [{"poly": neck_fill, "inpaint": True}, {"poly": shoulder_fill, "inpaint": True}]},
    ]
    D = {
        "src": str(RGBA / f"npc_{name}_v1.png"),
        "feet_x": feet_x,
        "bones": {
            "root": (None, (feet_x, bottom)),
            "body": ("root", (feet_x, bottom)),
            "head": ("body", neck),
            "arm": ("body", shoulder),
        },
        "parts": parts,
        "role": {"dir": "down", "legs": ()},
    }
    return {"down": D}


def idle(f, n, role):
    # thở: thân co giãn quanh gốc chân (chân đứng yên), đầu nhấp nhẹ, tay đung đưa
    return {"bones": {
        "body": {"sy": [1, 0.988, 0.978, 0.988][f], "sx": [1, 1.004, 1.008, 1.004][f]},
        "head": {"y": [0, 0.3, 0.6, 0.3][f], "r": [0, 0.5, 1, 0.5][f]},
        "arm": {"r": [0, -1.5, -2.5, -1.5][f]},
    }}


def talk(f, n, role):
    # nói: tay vung ra ngoài + lên (2 nhịp), đầu gật / nghiêng theo, thân hơi nhún
    return {"bones": {
        "body": {"sy": [1, 0.985, 1, 0.985][f], "r": [0, -1, 0, -1][f]},
        "head": {"r": [0, -4, 1, -3][f], "y": [0, 0.8, 0, 0.8][f]},
        "arm": {"r": [-22, -44, -28, -50][f]},
    }}


ANIM_LIST = {"idle": (4, 10, True, idle), "talk": (4, 10, True, talk)}
