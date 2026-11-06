"""
mon_tay_luong_ky (Tây Lương Kỵ, HR vùng 3 cấp 42) — SHEET GHÉP, không phải rig riêng:
  người cưỡi = specs/hr_tlk_nguoi.py (rig tay_luong_binh, thương, chân ngồi) + ngựa = specs/hr_tlk_ngua.py (rig Ngựa Ô)
  -> tools/hr_compose.py (hông người = điểm yên ngựa mỗi frame, lớp phủ đầu/mông ngựa, thu nhỏ 0.8 vừa ô 160×128)
  -> art/mount/tools/assemble.py (ô 160×128, pivot (80,120)). Chạy: sh tools/hr.sh
File này chỉ khai báo hàng / hướng cho assemble.
"""
DIRS = {"down": None, "up": None, "side": None}
ANIM_LIST = {
    "idle": (4, 10, True, None),
    "walk": (6, 10, True, None),
    "attack": (6, 12, False, None),
    "hurt": (2, 10, False, None),
    "die": (6, 10, False, None),
}
