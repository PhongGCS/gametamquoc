13:53 | boss | khởi động | đọc BRIEF, boss/notes.md, mount/notes.md | tiếp: đọc spec boss_trinh_vien_chi + kịch bản
13:55 | truong_giac | dựng thư mục nhánh | tools/ boss copy + vá đường dẫn, godot/ riêng, ref TVC lấy từ meshy_archive | tiếp: phác down nano
13:55 | truong_giac | CREDIT: phác down Trương Giác (nano, ref style tvc_down_v2) 3 | | tiếp: chờ ảnh
13:55 | truong_giac | phác down nano xong | đúng thiết kế (mũ vàng, râu bạc, áo đạo bát quái, tay áo tách thân); đầu hơi quay 3/4, đuôi khăn lệch 1 bên | tiếp: pro down
13:55 | truong_giac | CREDIT: down chính Trương Giác (pro, ref phác + tvc_down_v2) 9 | | tiếp: chờ ảnh
13:56 | truong_giac | down pro v1 xong | gần y hệt phác: đúng thiết kế, đầu hơi lệch 3/4, đuôi khăn bay sang phải (giữ, sẽ cho đuôi khăn lắc) — CHỌN làm down | tiếp: pro up + pro side song song
13:56 | truong_giac | CREDIT: up Trương Giác (pro, ref down_v1 + tvc_up_v1) 9 + side (pro, ref CHỈ tvc_side_v3) 9 | | tiếp: chờ 2 ảnh
13:57 | truong_giac | up v1 + side v1 xong | up: đúng (lưng, búi tóc đen + mũ, khăn buộc sau, bát quái lưng) CHỌN · side: đúng hướng phải/1 tay/tư thế, nhưng tóc bạc (down/up tóc đen) + tay áo hẹp → sửa màu tóc bằng script (0 credit), không vẽ lại | tiếp: kiếm gỗ đào nano
13:57 | truong_giac | CREDIT: kiếm gỗ đào (nano, ref style tvc_mace_v1) 3 | | tiếp: chờ ảnh; song song tách nền 3 hướng
13:58 | truong_giac | kiếm v1 nano xong + tách nền 3 hướng | kiếm đúng (lưỡi gỗ đào, chuôi quấn đỏ, tua đỏ), cao 1105, cầm y≈920 | tiếp: soi lưới, viết spec rig
13:59 | truong_giac | ĐÃ NHẬN: cấm âm dương — soi bát quái ngực (down) / lưng (up) | | tiếp: soi phóng to
13:59 | truong_giac | soi bát quái | down + up chỉ có vạch quẻ + khung bát giác, KHÔNG có âm dương → giữ | tiếp: tô tóc đen side
14:01 | truong_giac | tô tóc side xong | tóc sau gáy + đỉnh đầu → đen #2B2321 (20k px), râu/tóc mai giữ bạc như down | tiếp: viết spec rig specs/boss_truong_giac.py
14:01 | truong_giac | spec viết xong + overlay 3 hướng | đầu+râu, đuôi khăn (xương riêng), 2 tay áo, 2 bàn chân, kiếm | tiếp: render Python xem nhanh
14:04 | truong_giac | render Python lượt 1 | đủ 6 hàng 3 hướng; lỗi: kiếm dựng đứng khi chết, kiếm chạm mép hurt/die/skill#7, kiếm side lúc nghỉ bị râu che → sửa góc | tiếp: render lại
14:07 | truong_giac | render Python lượt 3 | 0 chạm mép, 0 mảnh rời; die kiếm rơi nằm ngang; soi @2x ổn | tiếp: render Godot (khoá)
14:08 | truong_giac | Godot render xong (56 s, 18 anim) | 0 chạm mép | tiếp: check §10
14:09 | truong_giac | §10 + chép client | màu ngoài bảng 0, cao idle 200–204, đáy 247, chạm mép 0, mảnh rời 0, IoU min 0.9997; ảnh duyệt preview_boss_truong_giac.png + 18 GIF | tiếp: GIAO, sang Lữ Bố
14:09 | truong_giac | GIAO boss_truong_giac_{down,up,side}.png (client 1x, 2048×1536) + @2x/GIF ở art/gd2/boss/sprites + sprites_entries.json; fx cần: fx_boss_loi_kich (sét đánh xuống, phát ở frame 5 hàng skill) | credit thật 33 (nano 3+3, pro 9×3) | tiếp: Lữ Bố
14:09 | lu_bo | khởi động | đọc mount/notes + mount_common (rig ngựa, điểm yên body); hướng: sinh ảnh Lữ Bố CƯỠI Xích Thố với ảnh mount_xich_tho làm ref (giữ đúng ngựa), cắt rig 1 khối người+ngựa, xương/animation ngựa theo mount_common | tiếp: làm ref đệm khoảng trống phía trên
14:10 | lu_bo | CREDIT: phác down Lữ Bố cưỡi Xích Thố (nano, ref xt_down_pad + tvc_down_v2) 3 | | tiếp: chờ ảnh
14:11 | lu_bo | phác down nano xong | ngựa giữ đúng Xích Thố, người ngồi sau đầu ngựa, 2 tay tách thân, 2 lông trĩ; giáp đỏ chìm vào ngựa đỏ, mũ sọc đỏ chưa ra mũ kim quan | tiếp: pro down (mũ vàng, giáp ngực vàng tương phản)
14:11 | lu_bo | CREDIT: down chính Lữ Bố (pro, ref phác + xt_down_pad) 9 | | tiếp: chờ ảnh
14:12 | lu_bo | down pro v1 xong | đúng: mũ kim quan vàng + tua đỏ, 2 lông trĩ dài cong, giáp đỏ ngực vàng nổi trên ngựa đỏ, đối xứng, 2 tay tách thân; ngựa vẽ lại gần đúng Xích Thố (bờm vàng) — CHỌN | tiếp: pro up + side song song
14:12 | lu_bo | CREDIT: up Lữ Bố (pro, ref down_v1 + xt_up_pad) 9 + side (pro, ref CHỈ xt_side_pad) 9 | | tiếp: chờ 2 ảnh
14:13 | lu_bo | up v1 + side v1 xong | up: đúng (lưng áo choàng đỏ, mũ vàng, 2 lông trĩ, ngựa sau giữ đúng) CHỌN · side: đúng hướng phải, 1 tay 1 chân, lông trĩ cong ra sau trong khung; khác nhẹ: mũ kim quan nhỏ trên tóc đen (down là mũ đỏ có kim quan) → ghi AD xem, không vẽ lại | tiếp: kích nano
14:13 | lu_bo | CREDIT: Phương Thiên Họa Kích (nano, ref style tvc_mace_v1) 3 | | tiếp: chờ ảnh; song song tách nền 3 hướng
14:13 | lu_bo | kích v1 + tách nền | kích đúng (mũi giáo + 2 lưỡi trăng khuyết, tua đỏ, cán đỏ khoen vàng); xoá 1 đốm rác góc ảnh | tiếp: soi lưới, spec Lữ Bố
14:15 | lu_bo | soi lưới 3 hướng | chia bộ phận: ngựa (thân=yên, đầu, đuôi, 2–4 chân) + người (thân+áo choàng+chân bàn đạp, đầu, 2 lông trĩ xương riêng, tay, kích) | tiếp: viết specs/boss_lu_bo.py
14:17 | lu_bo | spec + overlay xong | 12 xương down/up, 15 side; ngựa: thân(yên) đầu đuôi chân; người: thân, đầu, lông trĩ, tay, kích | tiếp: render Python
14:19 | lu_bo | render Python lượt 1 | đủ hàng; lỗi: kích chạm mép (down attack/die, up die, side skill#2/die), tua mũ tách rời khi chết (side), kích side lúc nghỉ bị khuất → sửa góc + đường cắt | tiếp: render lại
14:23 | lu_bo | render Python lượt 4 | 0 chạm mép, 0 mảnh rời; side chân ngựa theo thân khi chồm; kích side thế thủ chéo trước ngực | tiếp: render Godot (khoá)
14:24 | lu_bo | Godot + §10 | màu ngoài bảng 0, cao idle down/side 221–222 · up 207–208, đáy 247, chạm mép 0, mảnh rời 0 (1x), IoU min 0.9996 | tiếp: chép client + ảnh duyệt
14:25 | lu_bo | GIAO boss_lu_bo_{down,up,side}.png (client 1x, 2048×1536, người liền ngựa, pivot đáy chân ngựa 128,248) + @2x/GIF + sprites_entries.json + preview_boss_lu_bo.png; fx cần: fx_boss_quet_kich (skill f5 / attack f4), fx_boss_bui_vo (tuỳ chọn) | credit thật 33 | tiếp: notes + XONG
14:25 | boss | XONG | xong: boss_truong_giac, boss_lu_bo (3 hướng, 6 hàng, §10 đạt, IoU ≥ 0.9996) · tồn: 0 · credit thật 66/90 (4 nano + 6 pro, không vẽ lại) · file mới: client 6 sheet 1x; art/gd2/boss/{sprites,specs,tools,godot,source,notes.md,sprites_entries.json,preview_boss_*.png} · fx cần (icon_vfx): fx_boss_loi_kich, fx_boss_quet_kich (+ tuỳ chọn fx_boss_loi_tu, fx_boss_bui_vo) · AD xem: side TG tóc tô lại/tay áo hẹp; side LB mũ kim quan nhỏ, ngựa vẽ lại theo ref Xích Thố | tiếp: —
