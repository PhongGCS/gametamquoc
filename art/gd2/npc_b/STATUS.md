15:52 | setup | chép tool/spec từ gd2/npc sang npc_b, đổi đường dẫn | ok, 3 NPC chưa có trong client | tiếp: viết prompt 3 NPC
15:52 | prompt | viết prompt 3 NPC (dao_khiem gậy, mi_truc túi tiền, tran_dang quạt — đều tay bên TRÁI màn hình như GĐ1) | ok | tiếp: gen nano ×3
CREDIT: npc_dao_khiem v1 nano (ref Lưu Bị) 3
CREDIT: npc_mi_truc v1 nano (ref Lưu Bị) 3
CREDIT: npc_tran_dang v1 nano (ref Lưu Bị) 3
15:53 | gen | 3 nano xong (sổ 9/70) | tự đánh giá: cả 3 cầm đồ bên TRÁI màn hình, tay phải rảnh, chính diện 3/4 đúng GĐ1, KHÔNG cần lật. Đào Khiêm tóc ra đen (râu bạc đúng) → đổi tóc sang bạc #D8D2C4 bằng script; Trần Đăng có ria nhỏ (chấp nhận) | tiếp: tách nền + flatten
15:54 | rig | tách nền+flatten 3 NPC, đổi tóc Đào Khiêm sang bạc (38k px), params rig v1 | soi overlay | tiếp: chỉnh đa giác rồi render
15:55 | sửa gốc | fix_v4.py: quạt Trần Đăng hết tím (574 px), áo Mi Trúc ra nâu phẳng 2 tông (khử hoa văn gấm) | ok | tiếp: render Python 3 NPC
15:55 | render | Python 3/3 ok (không chạm mép, không mảnh rời), soi talk ổn | tiếp: render Godot (khoá) 3 NPC
15:56 | render | Godot 1/3 npc_dao_khiem | exit 0, OK: không frame nào chạm mép ô hay có mảnh rời. | tiếp: món kế
15:56 | render | Godot 2/3 npc_mi_truc | exit 0, OK: không frame nào chạm mép ô hay có mảnh rời. | tiếp: món kế
15:56 | render | Godot 3/3 npc_tran_dang | exit 0, OK: không frame nào chạm mép ô hay có mảnh rời. | tiếp: món kế
15:57 | kiểm | check.py: 0 px ngoài §6, cao 96, đáy 119, IoU ≥ 0,9998 cả 3 | đạt §10 | tiếp: chép client + preview
GIAO npc_dao_khiem_down.png npc_mi_truc_down.png npc_tran_dang_down.png (client/assets/sprites) + sprites_entries.json + preview_npc_v4.png
V4 XONG | 3/3 NPC vùng 4, credit 9/70 (3 nano, 0 vẽ lại), không lật ảnh (cả 3 cầm đồ bên trái màn hình như GĐ1), §10 đạt | AD xem: Trần Đăng có ria nhỏ; tóc bạc Đào Khiêm đổi bằng script; áo Mi Trúc bỏ hoa văn | ảnh duyệt gd2/npc_b/preview_npc_v4.png
16:11 | V5 | ĐÃ NHẬN: giao vùng 5 (truong_lieu, hua_du, tuan_du) | đọc kịch bản | tiếp: prompt + 3 nano
CREDIT: npc_truong_lieu v1 nano (ref Lưu Bị) 3
CREDIT: npc_hua_du v1 nano (ref Lưu Bị) 3
CREDIT: npc_tuan_du v1 nano (ref Lưu Bị) 3
16:11 | V5 gen | 3 nano xong (sổ 18/70) | tự đánh giá: cả 3 cầm đồ bên TRÁI màn hình, không cần lật; Hứa Du chân trần đúng; Trương Liêu vũ khí ra dạng đao-thương cán dài (ok 'kích hoặc đao') | tiếp: tách nền + flatten + params
16:12 | V5 rig | tách nền+flatten 3 NPC (cao gốc 1066–1090), params v1 | soi overlay | tiếp: render Python
16:12 | V5 render | Python 3/3 ok, soi idle/talk @2x ổn (Hứa Du chân trần rõ) | tiếp: Godot 3 NPC
16:12 | V5 render | Godot 1/3 npc_truong_lieu | exit 0, OK: không frame nào chạm mép ô hay có mảnh rời. | tiếp: món kế
16:13 | V5 render | Godot 2/3 npc_hua_du | exit 0, OK: không frame nào chạm mép ô hay có mảnh rời. | tiếp: món kế
16:13 | V5 render | Godot 3/3 npc_tuan_du | exit 0, OK: không frame nào chạm mép ô hay có mảnh rời. | tiếp: món kế
16:13 | V5 kiểm | check.py: 0 px ngoài §6, cao 96, đáy 119, IoU ≥ 0,9998 cả 3 | đạt §10 | tiếp: chép client + preview
GIAO npc_truong_lieu_down.png npc_hua_du_down.png npc_tuan_du_down.png (client/assets/sprites) + sprites_entries.json (6 mục) + preview_npc_v5.png
V5 XONG | 3/3 NPC vùng 5, credit vùng 5 = 9 (cả nhánh 18/70), không lật ảnh, §10 đạt | AD xem: giáp Trương Liêu vân ô nhỏ, binh khí đao-thương thay kích | ảnh duyệt gd2/npc_b/preview_npc_v5.png
