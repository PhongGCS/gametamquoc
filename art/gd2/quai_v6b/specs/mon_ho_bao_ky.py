"""
mon_ho_bao_ky (Hổ Báo kỵ, HR vùng 6 cấp 129) — SHEET GHÉP, không phải rig riêng:
  người cưỡi = specs/hr_hb_nguoi.py (rig tay_luong_binh + ảnh nano Hổ Báo, thương cán đen, chân ngồi) + ngựa = specs/hr_hb_ngua.py (Ngựa Hắc)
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
