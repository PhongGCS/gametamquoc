"""Spec rig NPC dong_trac (GĐ2, chỉ hướng down). Toạ độ: specs/params.py. Xem npc_common.py.
Riêng: người rất rộng -> talk bỏ nghiêng thân (r = 0) để bàn chân không nhấc khỏi đáy y = 119."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from npc_common import ANIM_LIST, make, talk  # noqa: E402
from params import P  # noqa: E402


def talk_flat(f, n, role):
    out = talk(f, n, role)
    out["bones"]["body"]["r"] = 0
    return out


CODE = "npc_dong_trac"
DIRS = make("dong_trac", **P["dong_trac"])
ANIMS = {d: {**ANIM_LIST, "talk": (*ANIM_LIST["talk"][:3], talk_flat)} for d in DIRS}
