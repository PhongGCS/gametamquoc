"""Vùng 7: Tào Tháo Hán Trung = boss_tao_thao đổi màu (0 credit). Trước: python tools/recolor_variant.py
  rồi: sh art/gd2/boss_c/run.sh boss_tao_thao_han_trung [godot]"""
import os
from pathlib import Path
os.environ["TT_VARIANT"] = "han_trung"
exec(compile((Path(__file__).resolve().parent / "boss_tao_thao.py").read_text(), "boss_tao_thao.py", "exec"))
