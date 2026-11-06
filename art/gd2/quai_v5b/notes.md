# quai_v5b — ghi chú (vùng 5: 2 tinh anh Hà Bắc + kỵ binh HR Ô Hoàn)

## Giao
| mã | loại | sheet 1x (client/assets/sprites) | ô / pivot | hàng |
|---|---|---|---|---|
| mon_nhan_luong | tinh anh, cấp 97 | mon_nhan_luong_{down,up,side}.png 1024×768 | 128×128 / (64,120) | idle4 walk6 atk6 hurt2 dead6 skill8 |
| mon_van_su | tinh anh, cấp 105 | mon_van_su_{down,up,side}.png 1024×768 | 128×128 / (64,120) | idle4 walk6 atk6 hurt2 dead6 skill8 |
| mon_o_hoan_ky | HR kỵ binh, cấp 102 | mon_o_hoan_ky_{down,up,side}.png 960×640 | 160×128 / (80,120) | idle4 walk6 attack6 hurt2 die6 (không skill) |

sprites_entries.json: 9 mục (tinh anh có `rows` + skill [5,8]; HR `{"cell":[160,128],"pivot":[80,120]}`). Tên file chưa có trước khi chép.
Tool/spec chép từ quai_v4b (đổi đường dẫn). Spec quái gốc đọc từ `quai_v3/specs` (chỉ đọc).

## mon_nhan_luong (thượng tướng Hà Bắc)
- Rig = mon_thiet_ve_dong_gia + ảnh nano sửa (giáp vàng đất viền đồng, mũ đồng chùm lông vàng ngắn, râu quai nón đen), căn tools/align.py (IoU thân 0,976–0,992).
- Vũ khí đại đao w_dai_dao (từ quai_v3b). Đòn: bổ đao (chop). Skill `skill_spin` "chém xoáy" 8f: nâng đao → xoay 1 vòng trên đầu → bổ (frame 6 trúng) → thu.
- §10: idle cao 99–102, đáy idle 119, 0 màu ngoài bảng, 0 chạm mép/mảnh rời. Side skill/attack có lưỡi đao xuống 120–122 (vũ khí, không phải chân). Godot IoU min 0,9998.

## mon_van_su (thượng tướng, ngang tài Nhan Lương)
- Rig = mon_thiet_ve_dong_gia + ảnh nano sửa (giáp thép dây lam đậm, mũ thép chóp nhọn + 2 cánh, ria rủ + râu dê). Side: ảnh căn nâng 4 px (đáy idle 120 → 119).
- Vũ khí thương w_thuong (0,84 thân). Đòn: đâm (thrust). Skill MỚI `elite_common.skill_charge` "đâm xung phong" 8f: lùi lấy đà → lao tới chân chạy nhanh, thương chĩa trước → đâm mạnh người vươn (frame 6 trúng) → thu.
- Khác Nhan Lương: màu thép xám/lam vs vàng đồng, mũ chóp + cánh vs chùm lông, thương vs đao. §10: idle cao 97–104, đáy idle 119. Godot IoU min 0,9998.

## mon_o_hoan_ky (HR)
- Người: specs/hr_oh_nguoi.py = rig tay_luong_binh + ảnh nano Ô Hoàn (mũ nỉ viền lông cáo, tua đỏ, áo da du mục viền lông, bím tóc), chân ngồi.
  Cung w_bow_v1 (quai_v1b) cao 0,78, luôn dựng đứng; đòn `bow` = bắn cung theo hero_cung_nam.attack (nâng 1 → kéo 2–3 → THẢ frame 4 → thu 5).
  down/up: tay cầm cung giương CHẾCH RA NGOÀI vai để cung không bị đầu ngựa che; side: đẩy tay ra trước ngực. Đạn = fx_mon_mui_ten có sẵn (client).
- Ngựa: specs/hr_oh_ngua.py = rig Ngựa Nâu + ảnh NGỰA XÁM (tools/recolor_xam.py tô lại ngua_nau: lông #7F8287/#9AA3AD/#C7C3BA, bờm/đuôi #5E6670,
  yên #8A5A34, chăn #8E3B32, khoá #C9873A — đều trong §6) → khác Ngựa Ô (tay_luong_ky) và Ngựa Nâu (lang_ky). Ảnh: work/rgba/ngua_xam_*.png.
- Ghép: tools/hr_compose.py bản v4b (down/up người thu 0,84 + dịch → ngựa lộ rõ), K 0,8. Chạy: `sh tools/hr.sh` (Python, bản giao) / `sh tools/hr.sh godot`.
- §10: idle cao 102–104 / 97–99 / 107–109 (down/up/side), đáy idle 119, 0 màu ngoài bảng, 0 chạm mép/mảnh rời, side quay phải. Godot IoU min 0,9997.

## Render
Bản giao = render Python; Godot (render_locked, tools/godot_all.sh) chỉ đối chiếu IoU — đều ≥ 0,9997.

## Ảnh duyệt
`preview_quai_v5b.png` (3 món × 3 hướng cạnh hero P1, có hàng skill); từng món preview/preview_<mã>.png; GIF từng hàng preview/<mã>_<hàng>.gif (tools/combine.py).

## Credit
Sổ K2:gd2-quai_v5b: 27 (9 nano × 3, không vẽ lại, không pro). Ngựa xám, cung, vũ khí: 0 credit.

## AD cần xem
- o_hoan_ky down/up: tư thế bắn chếch ra ngoài vai (không chĩa thẳng xuống camera) để cung không bị đầu ngựa che.
- van_su màu lam đậm sau ép bảng §6 trông thiên xám thép; thân thương đỏ (w_thuong gốc).
- nhan_luong side: lưỡi đao chạm xuống dưới đáy chân 1–3 px ở vài frame đòn/skill.
