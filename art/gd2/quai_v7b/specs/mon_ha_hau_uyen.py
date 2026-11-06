"""
mon_ha_hau_uyen (Hạ Hầu Uyên, HR TINH ANH vùng 7 cấp 172, Định Quân Sơn) — SHEET GHÉP:
  người = specs/hr_hhu_nguoi.py (rig tay_luong_binh + nano giáp đen viền vàng, đại đao, chân ngồi) + ngựa = specs/hr_hhu_ngua.py (Ngựa Bạch chấm)
  -> tools/hr_compose.py -> art/mount/tools/assemble.py (ô 160×128, pivot (80,120), 6 hàng có skill 8f). Chạy: sh tools/hr.sh
"""
DIRS = {"down": None, "up": None, "side": None}
ANIM_LIST = {
    "idle": (4, 10, True, None),
    "walk": (6, 10, True, None),
    "attack": (6, 12, False, None),
    "hurt": (2, 10, False, None),
    "die": (6, 10, False, None),
    "skill": (8, 12, False, None),
}
