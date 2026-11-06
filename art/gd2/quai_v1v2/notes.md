# quai_v1v2 — ghi chú nhánh (GĐ2 vùng 1–2)

## Phạm vi
- Vùng 2, quái thường (đã GIAO): mon_tin_do_thai_binh, mon_cung_thu_khan_vang, mon_luc_si_khan_vang, mon_dao_si_hoang_can, mon_quy_binh_phu_chu, mon_hac_ho.
- Vùng 2, tinh anh (đã GIAO): mon_truong_bao, mon_truong_luong.
- 5 quái vùng 1 (lon_rung, gau_nau, son_tac_dau_muc, phu_thuy, ky_binh) đã chuyển sang nhánh quai_v1b (xem STATUS 14:14 về bàn giao).

## Cách làm
- Người (H): ảnh nano/pro 3 hướng → cutout (work/rgba) → spec ánh xạ toạ độ từ rig khan_vang/son_tac (specs/h_common.py); lực sĩ dùng đa giác vẽ tay riêng.
- Thú: specs/q_common.py (khuôn sói).
- Bản giao = render Python (`tools/py.sh <code>` → rig/run_py.sh); Godot 1 lượt/quái (`tools/godot_iou.sh`, qua khoá toàn cục) chỉ để đối chiếu IoU.
- Tinh anh = rig quái thường cùng vùng, đổi màu + cờ lưng + vũ khí riêng + hàng 6 "skill" 8 frame (sheet 1024×768):
  - Trương Bảo = rig đạo sĩ, áo vàng → đỏ sẫm (tools/recolor.py), cờ lưng 地, gậy chuông, skill = đại phép (skill_cast8: giơ gậy, phóng phép).
  - Trương Lương = rig lực sĩ, quần nâu → đỏ sẫm, cờ lưng 人, đại đao, skill = nhảy đập đất (skill_smash8).
  - Cờ: nano vẽ cán + vải (1 ảnh mỗi cờ); chữ nano vẽ SAI (地 có bộ 王 thay vì 土) → xoá chữ và viết lại cả 2 bằng font OFL LXGWWenKaiTC-Medium (art/ui/fonts/lxgwwenkaitc), tools/flag_text.py.
  - Trương Lương die: cờ chạm mép khi ngã (up lệch trái, down lệch phải) → dịch root vào giữa 3–6 px ở die#2–5 (spec die_, deepcopy frame).

## Số đo §10 (bản giao)
| quái | màu ngoài §6 1x/@2x | cao idle | đáy idle | chạm mép/mảnh rời | IoU Godot/Py min |
|---|---|---|---|---|---|
| 6 thường vùng 2 | 0/0 | 94–97 (hổ 62–64) | 119 | 0 | ≥0,999 |
| mon_truong_bao | 0/0 | 96–100 | 119 | 0 | 0,9997 |
| mon_truong_luong | 0/0 | 101–105 | 119 | 0 | 0,9998 |
- Walk/attack/skill đáy có thể nhích 120–121 do bob bước chân (cùng hành vi rig GĐ1); die rơi tự do.

## Sprites entries
- sprites_entries.json: 24 mục (18 thường `{"cell":[128,128],"pivot":[64,120]}` + 6 tinh anh có `rows` idle[0,4] walk[1,6] atk[2,6] hurt[3,2] dead[4,6] skill[5,8]). Chưa gộp vào client sprites.json (luồng chính gộp).

## FX cần (nhánh icon_vfx / luồng chính)
- Trương Bảo skill đại phép: fx_mon_bua_bay (bùa vàng bay ra từ đầu gậy, frame 3–6) và/hoặc fx_mon_gio_cat (lốc cát bụi quanh mục tiêu).
- Trương Lương skill đập đất: fx đập đất (nứt đất + bụi toả vòng tại điểm đao chạm đất, frame 4–5 của hàng skill).

## Credit thật (sổ K2:gd2-quai_v1v2)
- 40 lượt, 228 credit, 0 lỗi (gồm 6 credit 2 cờ lưng). Lượt chạy lại (hoàn tất tinh anh): 0 credit.

## Ảnh duyệt
- work/review/duyet_tinh_anh_v2.png — hero chiến nam P1 (cột 1) + Trương Bảo (idle, attack, skill ×4) + Trương Lương (idle, attack, skill ×4), 3 hàng down/up/side, phóng 2×.
- work/review/<code>_<dir>_<anim>.gif — GIF từng hàng cho 2 tinh anh.
- work/sv_<code>.png — sheet đủ 3 hướng mỗi quái.

## AD cần xem
- Trương Lương cao idle 101–105 (lực sĩ to hơn hero ~10%) — chủ ý cho tinh anh, game còn phóng 1,2×.
- Chữ cờ đúng nét phồn thể (地, 人) nhưng nhỏ ở 1x; đọc rõ ở @2x.
