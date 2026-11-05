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
