# Sổ credit Meshy — trang bị đợt 1

Trần chung 225 (AD cho dùng hết số dư). Giá cố định: nano-banana 3, pro 9. Ngân sách: A 75 · B-chien/B-muu/B-cung 30 mỗi nhánh · C 25 · D (dự phòng chung, luồng chính) 35.
Ghi bởi `gear/tools/gen.py` (khoá file). Dòng `lỗi` vẫn tính credit (an toàn).

| thời gian | agent | file | model | credit | trạng thái |
|---|---|---|---|---|---|
| 2026-11-05 23:08:17 | B-chien | gear/B/chien/source/raw/chien_nam_p1_down_sketch.png | nano-banana | 0 | lỗi trước khi gọi API (đường dẫn prompt tương đối) |
| 2026-11-05 23:08:26 | B-chien | gear/B/chien/source/raw/chien_nam_p1_down_sketch.png | nano-banana | 3 | ok |
| 2026-11-05 23:08:33 | B-muu | gear/B/muu/source/raw/muu_nam_p1_down_sketch.png | nano-banana | 0 | lỗi đường dẫn prompt, KHÔNG gọi API (0 credit) |
| 2026-11-05 23:08:38 | B-cung | gear/B/cung/source/raw/cung_nam_p1_down_sketch.png | nano-banana | 0 | lỗi đường dẫn prompt, chưa gọi API |
| 2026-11-05 23:08:40 | A | gear/A/raw/weapon_quat_p1-p4_sk.png | nano-banana | 0 | lỗi đường dẫn, chưa gọi API (số dư vẫn 222) |
| 2026-11-05 23:08:40 | A | gear/A/raw/weapon_cung_p1-p4_sk.png | nano-banana | 0 | lỗi đường dẫn, chưa gọi API (số dư vẫn 222) |
| 2026-11-05 23:08:40 | A | gear/A/raw/weapon_thuong_p1-p4_sk.png | nano-banana | 0 | lỗi đường dẫn, chưa gọi API (số dư vẫn 222) |
| 2026-11-05 23:08:40 | A | gear/A/raw/weapon_no_p1-p4_sk.png | nano-banana | 0 | lỗi đường dẫn, chưa gọi API (số dư vẫn 222) |
| 2026-11-05 23:08:40 | A | gear/A/raw/weapon_truong_p1-p4_sk.png | nano-banana | 0 | lỗi đường dẫn, chưa gọi API (số dư vẫn 222) |
| 2026-11-05 23:08:45 | B-muu | gear/B/muu/source/raw/muu_nam_p1_down_sketch.png | nano-banana | 3 | ok |
| 2026-11-05 23:08:48 | B-cung | gear/B/cung/source/raw/cung_nam_p1_down_sketch.png | nano-banana | 3 | ok |
| 2026-11-05 23:08:54 | B-chien | gear/B/chien/source/raw/chien_nam_p1_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-05 23:08:54 | B-chien | gear/B/chien/source/raw/chien_nam_p1_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-05 23:08:54 | B-chien | gear/B/chien/source/raw/chien_nam_p1_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-05 23:08:55 | A | gear/A/raw/weapon_no_p1-p4_sk.png | nano-banana | 3 | ok |
| 2026-11-05 23:08:55 | A | gear/A/raw/weapon_quat_p1-p4_sk.png | nano-banana | 3 | ok |
| 2026-11-05 23:08:55 | A | gear/A/raw/weapon_truong_p1-p4_sk.png | nano-banana | 3 | ok |
| 2026-11-05 23:08:55 | A | gear/A/raw/weapon_thuong_p1-p4_sk.png | nano-banana | 3 | ok |
| 2026-11-05 23:08:55 | A | gear/A/raw/weapon_cung_p1-p4_sk.png | nano-banana | 3 | ok |
| 2026-11-05 23:09:03 | C | gear/C/source/raw/g2_ring_v1.png | nano-banana | 0 | 429 hàng chờ đầy, không tạo task |
| 2026-11-05 23:09:03 | C | gear/C/source/raw/g1_boots_v1.png | nano-banana | 3 | ok |
| 2026-11-05 23:09:03 | C | gear/C/source/raw/g5_p4_v1.png | nano-banana | 0 | 429 hàng chờ đầy, không tạo task |
| 2026-11-05 23:09:03 | C | gear/C/source/raw/g3_glove_v1.png | nano-banana | 0 | 429 hàng chờ đầy, không tạo task |
| 2026-11-05 23:09:03 | C | gear/C/source/raw/g6_belt4_neck_v1.png | nano-banana | 3 | ok |
| 2026-11-05 23:09:03 | C | gear/C/source/raw/g4_belt_v1.png | nano-banana | 0 | 429 hàng chờ đầy, không tạo task |
| 2026-11-05 23:09:18 | B-muu | gear/B/muu/source/raw/muu_nam_p1_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-05 23:09:18 | B-muu | gear/B/muu/source/raw/muu_nam_p1_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-05 23:09:18 | B-muu | gear/B/muu/source/raw/muu_nam_p1_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-05 23:09:31 | B-cung | gear/B/cung/source/raw/cung_nam_p1_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-05 23:09:31 | B-cung | gear/B/cung/source/raw/cung_nam_p1_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-05 23:09:31 | B-cung | gear/B/cung/source/raw/cung_nam_p1_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-05 23:09:33 | A | gear/A/raw/weapon_no_p1-p4_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-05 23:09:46 | C | gear/C/source/raw/g2_ring_v1.png | nano-banana | 3 | ok |
| 2026-11-05 23:10:06 | C | gear/C/source/raw/g3_glove_v1.png | nano-banana | 3 | ok |
| 2026-11-05 23:10:22 | C | gear/C/source/raw/g4_belt_v1.png | nano-banana | 3 | ok |
| 2026-11-05 23:11:01 | C | gear/C/source/raw/g5_p4_v1.png | nano-banana | 3 | ok |
| 2026-11-05 23:12:04 | C | gear/C/source/raw/g7_fix_v1.png | nano-banana | 3 | ok |
| 2026-11-05 23:13:32 | C | gear/C/source/raw/g8_fix_v1.png | nano-banana | 3 | ok |

> 2026-11-05: đối chiếu Meshy — 28 task từ 23:08 tổng 144; 2 task nano 23:14:19 / 23:14:48 (6 credit, "golden bodhi leaf") là việc khác dùng chung tài khoản, không thuộc game. Game đã tiêu 138 (khớp sổ). Số dư thật 81 → trần chung hạ còn 219; quỹ D: giáp P1 nữ, mỗi hero 27 (3 pro, không phác — dùng ảnh pro nam P1 làm tham chiếu thiết kế).
| 2026-11-05 23:34:36 | D-muu_nu | gear/D/muu_nu/source/raw/muu_nu_p1_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-05 23:34:36 | D-muu_nu | gear/D/muu_nu/source/raw/muu_nu_p1_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-05 23:34:36 | D-muu_nu | gear/D/muu_nu/source/raw/muu_nu_p1_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-05 23:34:43 | D-cung_nu | gear/D/cung_nu/source/raw/cung_nu_p1_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-05 23:34:43 | D-cung_nu | gear/D/cung_nu/source/raw/cung_nu_p1_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-05 23:34:43 | D-cung_nu | gear/D/cung_nu/source/raw/cung_nu_p1_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-05 23:34:43 | D-chien_nu | gear/D/chien_nu/source/raw/chien_nu_p1_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-05 23:34:45 | D-chien_nu | gear/D/chien_nu/source/raw/chien_nu_p1_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-05 23:34:47 | D-chien_nu | gear/D/chien_nu/source/raw/chien_nu_p1_up_v1.png | nano-banana-pro | 9 | ok |

## Tài khoản 2 (MESHY_API_KEY2) — từ 2026-11-05, số dư đầu 3.100
Dòng agent "K2:<tên>" tính vào trần riêng 3.100. Tài khoản 1 đã về 0.

| thời gian | agent | file | model | credit | trạng thái |
|---|---|---|---|---|---|
| 2026-11-05 23:42:02 | K2:thuong | gear/A/raw/weapon_thuong_p1-p4_v2sk.png | nano-banana | 3 | ok |
| 2026-11-05 23:42:33 | K2:thuong | gear/A/raw/weapon_thuong_p1-p4_v2.png | nano-banana-pro | 9 | ok |
