14:14 | nhánh quai_v1b | bắt đầu | đọc BRIEF + STATUS/specs nhánh gốc (lon_rung/gau_nau/phu_thuy đã có spec nháp ở quai_v1v2) | tiếp: chép tool/spec về nhánh, dựng 3 con có ảnh
14:14 | lon_rung/gau_nau/phu_thuy | chép spec+cutout từ quai_v1v2, render python lần 1 | lợn OK 0 chạm mép; gấu down/die#4-5 + side/atk#3 chạm mép; phù thuỷ die chạm đáy | tiếp: soát sheet, sửa
14:15 | gau_nau | sửa: H 72→66, body/tail cut_outline False (hết vạch ngang/khung đuôi), vồ side ngắn lại, die down hạ ít | render python 0 chạm mép/mảnh rời | tiếp: phù thuỷ
14:16 | phu_thuy | die_lift 32 down/up (khăn chạm đáy) | python 0 chạm mép | tiếp: Godot đối chiếu 3 con (nền, khoá), song song làm spec son_tac_dau_muc
14:17 | CREDIT: nano sửa ảnh son_tac → đầu mục (đổi màu + băng sắt + áo choàng + cờ lưng), 3 hướng giữ khung rig 9 | | tiếp: chờ ảnh
14:20 | son_tac_dau_muc | ảnh nano v1 3 hướng: ĐÚNG khung/tư thế rig son_tac (IoU thân dưới 0,8–0,97), đúng thiết kế đầu mục; chữ trên cờ méo (không đọc được ở 1x, chấp nhận) | tiếp: spec (đa giác bám silhouette cũ) + render
14:21 | ĐÃ NHẬN: xoá chữ méo trên cờ lưng đầu mục, viết 1 chữ phồn thể bằng font OFL LXGWWenKaiTC (山, nét ít để đọc được ở 1x) | | tiếp: tools/dm_flag.py → ảnh v2
14:22 | son_tac_dau_muc | cờ: xoá chữ AI, viết 山 (font LXGW WenKai TC) → ảnh v2; spec: áo choàng tô bù theo mảnh cùng phía (hết mảng đen khi vung tay) | python 1024×768 0 chạm mép | tiếp: Godot đối chiếu + IoU 3 con đầu
14:24 | lon_rung | §10: 0 màu ngoài bảng, 0 chạm mép/mảnh rời, đáy idle y=119, side quay phải, Godot IoU min 0,9996 | GIAO mon_lon_rung_{down,up,side}.png (client 1x + sprites_entries) | tiếp: gấu/phù thuỷ chờ Godot lượt 2
14:24 | son_tac_dau_muc | §10 OK (1024×768, 6 hàng, skill 8 frame 'Bổ Sơn' nhảy bổ rìu, frame 5 trúng), Godot IoU min 0,9997 | GIAO mon_son_tac_dau_muc_{down,up,side}.png (rows có skill) | tiếp: kỵ binh khăn vàng (đọc art/mount)
14:26 | gau_nau | §10 OK (cao 66, đáy idle 119, 0 màu ngoài bảng), head down nới lên đỉnh (hết vòng viền trên đầu khi vồ), Godot IoU min 0,9998 | GIAO mon_gau_nau_{down,up,side}.png | tiếp: phù thuỷ
14:26 | khan_vang_phu_thuy | gậy chuông 0.72/grip 0.65 (đầu gậy không lòi dưới chân: đáy idle 119), die_lift 32; Godot IoU min 0,9997; fx dùng fx_mon_bua_bay/fx_mon_bua_no có sẵn | GIAO mon_khan_vang_phu_thuy_{down,up,side}.png | tiếp: kỵ binh (đã khôi phục cutout ngựa nâu từ mount/source/raw, khớp grid gốc 0 px khác)
14:28 | khan_vang_ky_binh | rig ngựa (mount_common + chăn vàng, thêm attack/hurt/die/skill, yên tính lại từ hàm anim) + rig người (khan_vang ngồi yên, đâm giáo / gục / xung phong) dựng xong, render python | tiếp: ghép người lên ngựa, ô 160×128
14:30 | khan_vang_ky_binh | (chạy lại) chạy hr_run.sh python: dựng rig + render + ghép + assemble | tiếp: qc §10
14:32 | khan_vang_ky_binh | ghép+assemble 1280×768 ×3; sửa down/attack lòi đáy 1px (hạ ở body thay root) | §10: 0 màu ngoài bảng, 0 chạm mép, 0 mảnh rời, đáy idle 119, idle cao 96–102 | tiếp: xem ảnh duyệt, giao
14:32 | khan_vang_ky_binh | chép 1x client + 3 mục sprites_entries (cell 160×128, pivot 80,120, rows có skill) | ảnh duyệt preview/duyet_mon_khan_vang_ky_binh.png | GIAO mon_khan_vang_ky_binh_{down,up,side}.png
14:32 | XONG | quai_v1b: 5/5 món giao (lon_rung, son_tac_dau_muc, gau_nau, khan_vang_phu_thuy, khan_vang_ky_binh), credit 0; tồn: Godot IoU cho kỵ binh chưa chạy | notes.md | -
