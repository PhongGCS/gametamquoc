13:53 | rig S + mon_ran_dam_lay | bắt đầu | đọc brief/docs | tiếp: đọc spec mẫu + rig_build
13:54 | rig S | chuẩn bị | đọc rig_build/preview/assemble, prompt phác side xong | tiếp: gọi nano phác
13:54 | CREDIT: phác rắn side (nano, ref style sói) 3
13:55 | rig S | phác nano v1 | đúng thiết kế: rắn lục nâu, đốm nâu thoi, bụng kem, cổ ngóc, side quay phải, thân duỗi thẳng dễ cắt | tiếp: pro 3 hướng 1 tấm
13:55 | CREDIT: pro sheet 3 hướng (ref phác) 9
13:56 | rig S | pro sheet v1 | đúng thiết kế cả 3 hướng, cùng con; down: thân vòng sau đầu (đè), up: thân vòng phía trước, side duỗi thẳng quay phải — dùng luôn, không vẽ lại (12/45 credit) | tiếp: tách nền + cắt 3 hướng
13:58 | rig S | tách nền 3 hướng | side 587×339, down 342×466, up 453×491 (px gốc) | tiếp: chép rig_build vào nhánh + thêm kiểu khớp chuỗi (chain + overlap)
14:00 | rig S | dựng rig lần 1 | 3 hướng, 8/14/12 đốt, scale chung 0,13 | tiếp: kiểm ảnh cắt đốt
14:01 | rig S | render Python lần 1 | sheet 768×640 ×3; lỗi: up attack#3 rời đầu, die chạm đáy (side/up) | tiếp: xem sheet, chỉnh
14:02 | rig S | chỉnh anim lần 2 | side ổn (walk sóng, mổ f4, die gục đầu); trước/sau: giảm góc đuôi cuộn, cổ vươn đều khi mổ, die cổ sụp đầu ngả; 0 chạm mép/mảnh rời | tiếp: xem idle/hurt/up walk rồi render Godot
14:02 | rig S | render Godot | bắt đầu (khoá toàn cục) | tiếp: so IoU Godot/Python
14:03 | rig S | Godot 15 anim/72 frame | IoU Godot/Python min 0,99935 (side walk_4), TB 0,99987 | tiếp: ghép sheet từ frame Godot + kiểm §10
14:04 | mon_ran_dam_lay | §10 | 0 màu ngoài §6, 0 mảnh rời, không chạm mép, đáy idle y=119, side quay phải, 3 hướng cùng con (1 tấm pro), IoU 0,99935 | tiếp: chép client + sprites_entries + notes
14:04 | mon_ran_dam_lay | GIAO | GIAO client/assets/sprites/mon_ran_dam_lay_down.png mon_ran_dam_lay_side.png mon_ran_dam_lay_up.png (768×640, ô 128, pivot 64,120) + sprites_entries.json + notes.md | tiếp: XONG
14:04 | XONG | rig S + mon_ran_dam_lay xong, 0 tồn | credit thật 12/45 (nano 3 + pro 9) | file: specs/rig_s_common.py, specs/mon_ran_dam_lay.py, tools/rig_build_s.py (chép + kiểu khớp chuỗi), godot/, sprites/ (@2x + GIF), preview_mon_ran_dam_lay_2x.png | AD xem: cỡ rắn (side 80×48), down trườn lắc nhẹ
