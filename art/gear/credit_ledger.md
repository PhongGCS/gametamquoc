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

> 2026-11-06: đợt hoàn thiện trang bị đợt 1 — ngân sách 1.100 (key 2), giữ số dư ≥ 300. Nhánh: P2-chien/muu/cung 70 · P34-chien 100 · P34-muu/cung 135 · cape 150 · icon 20 (tổng 750, dư 350 sửa lỗi).
| 2026-11-06 00:08:35 | K2:P2-chien | gear/P2/chien/nam/source/raw/_wasted/chien_nam_p2_down_sketch.png | nano-banana | 3 | ok — BỎ: lỗi prompt (mô tả trang phục rỗng), ảnh = bản gốc |
| 2026-11-06 00:08:41 | K2:P34-muu | gear/P34/muu/source/raw/muu_nam_p3_down_sketch.png | nano-banana | 3 | ok |
| 2026-11-06 00:08:41 | K2:P34-muu | gear/P34/muu/source/raw/muu_nam_p4_down_sketch.png | nano-banana | 3 | ok |
| 2026-11-06 00:08:44 | K2:P2-muu | gear/P2/muu/source/raw/muu_nam_p2_down_sketch.png | nano-banana | 3 | ok |
| 2026-11-06 00:08:53 | K2:P34-chien | gear/P34/chien/source/raw/chien_nam_p4_down_sketch.png | nano-banana | 3 | ok |
| 2026-11-06 00:08:53 | K2:P34-chien | gear/P34/chien/source/raw/chien_nu_p3_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:08:53 | K2:P34-chien | gear/P34/chien/source/raw/chien_nu_p3_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:08:53 | K2:P34-chien | gear/P34/chien/source/raw/chien_nu_p3_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:09:02 | K2:P2-cung | gear/P2/cung/nam/source/raw/cung_nam_p2_down_sketch.png | nano-banana | 3 | ok |
| 2026-11-06 00:09:10 | K2:P2-chien | gear/P2/chien/nam/source/raw/_wasted/chien_nam_p2_down_v1.png | nano-banana-pro | 9 | ok — BỎ: lỗi prompt (mô tả trang phục rỗng), ảnh = bản gốc |
| 2026-11-06 00:09:12 | K2:P34-cung | gear/P34/cung/source/raw/cung_nam_p4_down_sketch.png | nano-banana | 3 | ok |
| 2026-11-06 00:09:12 | K2:P34-cung | gear/P34/cung/source/raw/cung_nam_p3_down_sketch.png | nano-banana | 3 | ok |
| 2026-11-06 00:09:14 | K2:P2-muu | gear/P2/muu/source/raw/muu_nam_p2_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:09:14 | K2:P2-muu | gear/P2/muu/source/raw/muu_nam_p2_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:09:14 | K2:P2-muu | gear/P2/muu/source/raw/muu_nam_p2_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:09:16 | K2:P34-muu | gear/P34/muu/source/raw/muu_nam_p4_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:09:16 | K2:P34-muu | gear/P34/muu/source/raw/muu_nam_p3_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:09:16 | K2:P34-muu | gear/P34/muu/source/raw/muu_nam_p4_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:09:16 | K2:P34-muu | gear/P34/muu/source/raw/muu_nam_p3_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:09:16 | K2:P34-muu | gear/P34/muu/source/raw/muu_nam_p4_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:09:16 | K2:P34-muu | gear/P34/muu/source/raw/muu_nam_p3_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:09:53 | K2:cape | gear/cape/raw/cape_up_sk.png | nano-banana | 3 | ok |
| 2026-11-06 00:09:53 | K2:cape | gear/cape/raw/cape_side_sk.png | nano-banana | 3 | ok |
| 2026-11-06 00:09:57 | K2:P34-muu | gear/P34/muu/source/raw/muu_nu_p3_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:09:57 | K2:P34-muu | gear/P34/muu/source/raw/muu_nu_p4_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:09:57 | K2:P34-muu | gear/P34/muu/source/raw/muu_nu_p3_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:09:57 | K2:P34-muu | gear/P34/muu/source/raw/muu_nu_p3_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:09:57 | K2:P34-muu | gear/P34/muu/source/raw/muu_nu_p4_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:09:57 | K2:P34-muu | gear/P34/muu/source/raw/muu_nu_p4_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:10:00 | K2:P34-chien | gear/P34/chien/source/raw/chien_nam_p4_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:10:00 | K2:P34-chien | gear/P34/chien/source/raw/chien_nam_p4_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:10:00 | K2:P34-chien | gear/P34/chien/source/raw/chien_nam_p4_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:10:10 | K2:P2-chien | gear/P2/chien/nam/source/raw/chien_nam_p2_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:10:22 | K2:P2-cung | gear/P2/cung/nam/source/raw/cung_nam_p2_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:10:22 | K2:P2-cung | gear/P2/cung/nam/source/raw/cung_nam_p2_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:10:22 | K2:P2-cung | gear/P2/cung/nam/source/raw/cung_nam_p2_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:10:34 | K2:P34-cung | gear/P34/cung/source/raw/cung_nam_p3_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:10:34 | K2:P34-cung | gear/P34/cung/source/raw/cung_nam_p3_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:10:34 | K2:P34-cung | gear/P34/cung/source/raw/cung_nam_p3_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:10:34 | K2:P34-cung | gear/P34/cung/source/raw/cung_nam_p4_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:10:34 | K2:P34-cung | gear/P34/cung/source/raw/cung_nam_p4_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:10:34 | K2:P34-cung | gear/P34/cung/source/raw/cung_nam_p4_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:10:35 | K2:P2-muu | gear/P2/muu/source/raw/muu_nu_p2_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:10:35 | K2:P2-muu | gear/P2/muu/source/raw/muu_nu_p2_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:10:35 | K2:P2-muu | gear/P2/muu/source/raw/muu_nu_p2_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:10:38 | K2:cape | gear/cape/raw/cape_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:11:05 | K2:P2-chien | gear/P2/chien/nam/source/raw/chien_nam_p2_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:11:05 | K2:P2-chien | gear/P2/chien/nu/source/raw/chien_nu_p2_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:11:05 | K2:P2-chien | gear/P2/chien/nam/source/raw/chien_nam_p2_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:11:05 | K2:P2-chien | gear/P2/chien/nu/source/raw/chien_nu_p2_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:11:05 | K2:P2-chien | gear/P2/chien/nu/source/raw/chien_nu_p2_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:11:25 | K2:P34-chien | gear/P34/chien/source/raw/chien_nu_p4_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:11:25 | K2:P34-chien | gear/P34/chien/source/raw/chien_nu_p4_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:11:25 | K2:P34-chien | gear/P34/chien/source/raw/chien_nu_p4_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:11:46 | K2:P34-cung | gear/P34/cung/source/raw/cung_nu_p4_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:11:46 | K2:P34-cung | gear/P34/cung/source/raw/cung_nu_p4_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:11:46 | K2:P34-cung | gear/P34/cung/source/raw/cung_nu_p3_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:11:46 | K2:P34-cung | gear/P34/cung/source/raw/cung_nu_p4_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:11:46 | K2:P34-cung | gear/P34/cung/source/raw/cung_nu_p3_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:11:46 | K2:P34-cung | gear/P34/cung/source/raw/cung_nu_p3_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:11:58 | K2:P2-cung | gear/P2/cung/nam/source/raw/cung_nam_p2_up_v2.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:13:00 | K2:P2-cung | gear/P2/cung/nu/source/raw/cung_nu_p2_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:13:00 | K2:P2-cung | gear/P2/cung/nu/source/raw/cung_nu_p2_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:13:00 | K2:P2-cung | gear/P2/cung/nu/source/raw/cung_nu_p2_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:13:45 | K2:P34-cung | gear/P34/cung/source/raw/cung_nu_p4_side_v2.png | nano-banana-pro | 9 | ok |
| 2026-11-06 00:15:39 | K2:icon | gear/icon2/raw/belts_v1.png | nano-banana | 3 | ok |
| 2026-11-06 00:15:41 | K2:icon | gear/icon2/raw/neck_p1_v1.png | nano-banana | 3 | ok |
> 2026-11-06: cấp thêm 9 (dự phòng) cho P2-chien để vẽ lại chien_nam P2 side (ảnh pro đầu sai góc).
| 2026-11-06 00:46:28 | K2:P2-chien | gear/P2/chien/nam/source/raw/chien_nam_p2_side_v1.png | nano-banana-pro | 9 | ok |

> 2026-11-06 10:40: chốt đợt 1 — số dư thật key 2 = **2.548** (API /balance) = 3.100 − 552; tổng dòng K2 trong sổ = 552 → **khớp, lệch 0**.

## Đợt 2 — P5 Long Văn + P6 Thiên Tướng (key 2), từ 2026-11-06
> Ngân sách 800 (trần K2 tính cả đợt 1: 552 + 800 = 1.352). Nhánh: P56-chien/muu/cung 115 mỗi nhánh · P56-weapon 40 · P56-cape 25 · P56-icon 30 (tổng 440); dự phòng 360 luồng chính cấp khi làm lại (tối đa 2 lần/ảnh). Số dư đầu đợt 2.548.
| 2026-11-06 11:12:23 | K2:P56-chien | gear/P56/chien/source/raw/chien_nam_p5_down_sketch.png | nano-banana | 3 | ok |
| 2026-11-06 11:12:24 | K2:P56-cape | gear/P56/cape/raw/cape_up_p56_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:12:25 | K2:P56-chien | gear/P56/chien/source/raw/chien_nam_p6_down_sketch.png | nano-banana | 3 | ok |
| 2026-11-06 11:12:40 | K2:P56-cung | gear/P56/cung/source/raw/cung_nam_p5_down_sketch.png | nano-banana | 3 | ok |
| 2026-11-06 11:12:40 | K2:P56-cung | gear/P56/cung/source/raw/cung_nam_p6_down_sketch.png | nano-banana | 3 | ok |
| 2026-11-06 11:12:43 | K2:P56-weapon | gear/P56/weapon/raw/weapon_chien_p5p6_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:12:43 | K2:P56-weapon | gear/P56/weapon/raw/weapon_muu_p5p6_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:12:43 | K2:P56-weapon | gear/P56/weapon/raw/weapon_cung_p5p6_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:12:53 | K2:P56-chien | gear/P56/chien/source/raw/chien_nam_p5_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:12:54 | K2:P56-icon | gear/P56/icon/raw/s1_p5_v1.png | nano-banana | 3 | ok |
| 2026-11-06 11:12:54 | K2:P56-icon | gear/P56/icon/raw/s3_belt_neck_v1.png | nano-banana | 3 | ok |
| 2026-11-06 11:12:54 | K2:P56-icon | gear/P56/icon/raw/s2_p6_v1.png | nano-banana | 3 | ok |
| 2026-11-06 11:12:56 | K2:P56-chien | gear/P56/chien/source/raw/chien_nam_p5_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:13:00 | K2:P56-chien | gear/P56/chien/source/raw/chien_nam_p5_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:13:03 | K2:P56-chien | gear/P56/chien/source/raw/chien_nam_p6_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:13:04 | K2:P56-muu | gear/P56/muu/source/raw/muu_nam_p5_down_sketch.png | nano-banana | 3 | ok |
| 2026-11-06 11:13:04 | K2:P56-muu | gear/P56/muu/source/raw/muu_nam_p6_down_sketch.png | nano-banana | 3 | ok |
| 2026-11-06 11:13:06 | K2:P56-chien | gear/P56/chien/source/raw/chien_nam_p6_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:13:09 | K2:P56-chien | gear/P56/chien/source/raw/chien_nam_p6_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:13:10 | K2:P56-cung | gear/P56/cung/source/raw/cung_nam_p5_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:13:12 | K2:P56-cung | gear/P56/cung/source/raw/cung_nam_p5_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:13:14 | K2:P56-cung | gear/P56/cung/source/raw/cung_nam_p5_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:13:16 | K2:P56-cung | gear/P56/cung/source/raw/cung_nam_p6_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:13:18 | K2:P56-cung | gear/P56/cung/source/raw/cung_nam_p6_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:13:20 | K2:P56-cung | gear/P56/cung/source/raw/cung_nam_p6_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:13:36 | K2:P56-muu | gear/P56/muu/source/raw/muu_nam_p5_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:13:36 | K2:P56-muu | gear/P56/muu/source/raw/muu_nam_p6_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:13:36 | K2:P56-muu | gear/P56/muu/source/raw/muu_nam_p6_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:13:36 | K2:P56-muu | gear/P56/muu/source/raw/muu_nam_p5_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:13:36 | K2:P56-muu | gear/P56/muu/source/raw/muu_nam_p5_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:13:36 | K2:P56-muu | gear/P56/muu/source/raw/muu_nam_p6_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:13:48 | K2:P56-icon | gear/P56/icon/raw/s1_p5_v2.png | nano-banana | 3 | ok |
| 2026-11-06 11:13:48 | K2:P56-icon | gear/P56/icon/raw/s2_p6_v2.png | nano-banana | 3 | ok |
| 2026-11-06 11:14:17 | K2:P56-chien | gear/P56/chien/source/raw/chien_nam_p5_side_v2.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:14:20 | K2:P56-chien | gear/P56/chien/source/raw/chien_nam_p6_side_v2.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:14:36 | K2:P56-muu | gear/P56/muu/source/raw/muu_nu_p5_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:14:36 | K2:P56-muu | gear/P56/muu/source/raw/muu_nu_p5_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:14:36 | K2:P56-muu | gear/P56/muu/source/raw/muu_nu_p5_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:14:36 | K2:P56-muu | gear/P56/muu/source/raw/muu_nu_p6_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:14:36 | K2:P56-muu | gear/P56/muu/source/raw/muu_nu_p6_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:14:36 | K2:P56-muu | gear/P56/muu/source/raw/muu_nu_p6_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:14:37 | K2:P56-icon | gear/P56/icon/raw/s4_fix_v1.png | nano-banana | 3 | ok |
| 2026-11-06 11:14:43 | K2:P56-cung | gear/P56/cung/source/raw/cung_nu_p5_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:14:44 | K2:P56-cung | gear/P56/cung/source/raw/cung_nu_p5_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:14:47 | K2:P56-cung | gear/P56/cung/source/raw/cung_nu_p5_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:14:49 | K2:P56-cung | gear/P56/cung/source/raw/cung_nu_p6_down_v1.png | nano-banana-pro | 9 | ok |
> 11:16 luồng chính cấp dự phòng +18 cho P56-chien (vẽ lại side nam P5/P6 sai góc) → 133.
| 2026-11-06 11:14:51 | K2:P56-cung | gear/P56/cung/source/raw/cung_nu_p6_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:14:53 | K2:P56-cung | gear/P56/cung/source/raw/cung_nu_p6_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:15:16 | K2:P56-chien | gear/P56/chien/source/raw/chien_nam_p5_side_v3.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:15:19 | K2:P56-chien | gear/P56/chien/source/raw/chien_nam_p6_side_v3.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:15:21 | K2:P56-icon | gear/P56/icon/raw/s5_belt_v1.png | nano-banana | 3 | ok |
> 11:17 luồng chính cấp thêm +36 cho P56-chien (pro nữ P5/P6 sau khi side nam tốn 2 lần làm lại) → 169. Dự phòng còn 306.
| 2026-11-06 11:16:13 | K2:P56-chien | gear/P56/chien/source/raw/chien_nu_p5_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:16:16 | K2:P56-chien | gear/P56/chien/source/raw/chien_nu_p5_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:16:19 | K2:P56-chien | gear/P56/chien/source/raw/chien_nu_p5_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:16:22 | K2:P56-chien | gear/P56/chien/source/raw/chien_nu_p6_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:16:25 | K2:P56-chien | gear/P56/chien/source/raw/chien_nu_p6_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:16:28 | K2:P56-chien | gear/P56/chien/source/raw/chien_nu_p6_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 11:25:32 | K2:P56-chien | gear/P56/chien/source/raw/chien_nu_p6_side_v2.png | nano-banana-pro | 9 | ok |
> 2026-11-06 12:20: chốt đợt 2 — tiêu 444 (chien 159 · muu 114 · cung 114 · weapon 27 · cape 9 · icon 21); số dư thật 2.104 = 2.548 − 444, khớp sổ.

## Sửa sau đợt 2 (key 2), từ 2026-11-06
> Ngân sách cứng 50: FIX-chien 32 (vẽ lại side nam chien P5/P6, ≤2 lần/ảnh) · FIX-icon 18 (bao tay P5/P6 thành đôi). Trần K2 = 996 + 50 = 1.046. Số dư đầu 2.104.
| 2026-11-06 12:35:26 | K2:FIX-icon | gear/FIX56/icon/raw/glove_pair_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 12:36:44 | K2:FIX-chien | gear/P56/chien/source/raw/chien_nam_p5_side_v4.png | nano-banana-pro | 9 | ok |
| 2026-11-06 12:36:44 | K2:FIX-chien | gear/P56/chien/source/raw/chien_nam_p6_side_v4.png | nano-banana-pro | 9 | ok |
| 2026-11-06 12:37:45 | K2:FIX-chien | gear/P56/chien/source/raw/chien_nam_p6_side_v5.png | nano-banana-pro | 9 | ok |
> 2026-11-06 13:18: chốt sửa sau đợt 2 — tiêu 36/50 (FIX-chien 27, FIX-icon 9); số dư thật 2.068 = 2.104 − 36, khớp sổ.

## GĐ2 hình ảnh đợt A (key 2), từ 2026-11-06
> Ngân sách 1.200 (vùng 1+2: 700, vùng 3: 500). Nhánh (cứng): quai_v1v2 360 · quai_v3 280 · ran_S 45 · boss 90 (Trương Giác 45 + Lữ Bố 45) · npc 85 · map_v2 130 · map_v3 110 · icon_vfx 25 = 1.125; dự phòng 75 luồng chính cấp. Trần K2 = 1.032 + 1.200 = 2.232. Số dư đầu 2.068; dừng nếu số dư chạm 300.
| 2026-11-06 13:54:23 | K2:gd2-icon_vfx | gd2/icon_vfx/source/raw/quest_a_v1.png | nano-banana | 3 | lỗi |
| 2026-11-06 13:54:32 | K2:gd2-icon_vfx | gd2/icon_vfx/source/raw/quest_a_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:54:46 | K2:gd2-ran_S | gd2/ran_S/source/raw/ran_concept_side_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:54:56 | K2:gd2-map_v3 | gd2/map_v3/raw/terrain_allied_camp.png | nano-banana | 3 | ok |
| 2026-11-06 13:54:58 | K2:gd2-map_v3 | gd2/map_v3/raw/terrain_sishui_road.png | nano-banana | 3 | ok |
| 2026-11-06 13:55:00 | K2:gd2-map_v3 | gd2/map_v3/raw/terrain_luoyang_burning.png | nano-banana | 3 | ok |
| 2026-11-06 13:55:02 | K2:gd2-map_v3 | gd2/map_v3/raw/terrain_hulao.png | nano-banana | 3 | ok |
| 2026-11-06 13:55:04 | K2:gd2-icon_vfx | gd2/icon_vfx/source/raw/chest_b_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:55:06 | K2:gd2-boss | gd2/boss/source/raw/tg_down_sketch_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:55:21 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/tin_do_down_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:55:23 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/luc_si_down_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:55:24 | K2:gd2-ran_S | gd2/ran_S/source/raw/ran_sheet3_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:55:25 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/cung_thu_down_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:55:27 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/dao_si_down_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:55:29 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/quy_binh_down_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:55:30 | K2:gd2-map_v2 | gd2/map_v2/raw/han_tower_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:55:30 | K2:gd2-map_v2 | gd2/map_v2/raw/rice_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:55:30 | K2:gd2-map_v2 | gd2/map_v2/raw/han_a_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:55:34 | K2:gd2-boss | gd2/boss/source/raw/tg_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:55:40 | K2:gd2-npc | gd2/npc/source/raw/npc_lu_thuc_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:55:43 | K2:gd2-npc | gd2/npc/source/raw/npc_dong_trac_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:55:46 | K2:gd2-npc | gd2/npc/source/raw/npc_tao_thao_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:55:49 | K2:gd2-npc | gd2/npc/source/raw/npc_vien_thieu_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:55:52 | K2:gd2-npc | gd2/npc/source/raw/npc_cong_ton_toan_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:55:55 | K2:gd2-npc | gd2/npc/source/raw/npc_ton_kien_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:55:58 | K2:gd2-npc | gd2/npc/source/raw/npc_quan_y_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:56:01 | K2:gd2-npc | gd2/npc/source/raw/npc_tram_dich_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:56:02 | K2:gd2-map_v2 | gd2/map_v2/raw/rice_hut_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:56:02 | K2:gd2-map_v2 | gd2/map_v2/raw/swamp_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:56:02 | K2:gd2-map_v2 | gd2/map_v2/raw/talisman_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:56:19 | K2:gd2-map_v2 | gd2/map_v2/raw/tram_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:56:19 | K2:gd2-map_v2 | gd2/map_v2/raw/gz_altar_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:56:19 | K2:gd2-map_v2 | gd2/map_v2/raw/gz_gate_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:56:26 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/tin_do_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:56:26 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/luc_si_down_v2.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:56:27 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/cung_thu_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:56:28 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/dao_si_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:56:29 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/quy_binh_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:56:38 | K2:gd2-boss | gd2/boss/source/raw/tg_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:56:41 | K2:gd2-boss | gd2/boss/source/raw/tg_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:56:50 | K2:gd2-quai_v3 | gd2/quai_v3/source/raw/tay_luong_binh_down_rig.png | nano-banana | 3 | ok |
| 2026-11-06 13:57:11 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/tin_do_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:57:12 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/cung_thu_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:57:13 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/dao_si_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:57:14 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/quy_binh_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:57:16 | K2:gd2-quai_v3 | gd2/quai_v3/source/raw/no_thu_ho_lao_down_rig.png | nano-banana | 3 | ok |
| 2026-11-06 13:57:25 | K2:gd2-npc | gd2/npc/source/raw/prop_xe_tu_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:57:29 | K2:gd2-quai_v3 | gd2/quai_v3/source/raw/thich_khach_down_rig.png | nano-banana | 3 | ok |
| 2026-11-06 13:57:42 | K2:gd2-boss | gd2/boss/source/raw/tg_sword_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:57:46 | K2:gd2-quai_v3 | gd2/quai_v3/source/raw/thiet_ve_dong_gia_down_rig.png | nano-banana | 3 | ok |
| 2026-11-06 13:57:57 | K2:gd2-npc | gd2/npc/source/raw/prop_xe_tu_v2.png | nano-banana | 3 | ok |
| 2026-11-06 13:58:02 | K2:gd2-quai_v3 | gd2/quai_v3/source/raw/hoan_quan_down_rig.png | nano-banana | 3 | ok |
| 2026-11-06 13:58:08 | K2:gd2-map_v3 | gd2/map_v3/raw/decal_allied_camp.png | nano-banana | 3 | ok |
| 2026-11-06 13:58:10 | K2:gd2-map_v3 | gd2/map_v3/raw/decal_sishui_road.png | nano-banana | 3 | ok |
| 2026-11-06 13:58:12 | K2:gd2-map_v3 | gd2/map_v3/raw/decal_luoyang_burning.png | nano-banana | 3 | ok |
| 2026-11-06 13:58:14 | K2:gd2-map_v3 | gd2/map_v3/raw/decal_ruined_palace.png | nano-banana | 3 | ok |
| 2026-11-06 13:58:16 | K2:gd2-map_v3 | gd2/map_v3/raw/decal_hulao.png | nano-banana | 3 | ok |
| 2026-11-06 13:58:28 | K2:gd2-map_v2 | gd2/map_v2/raw/rice_hut_v2.png | nano-banana | 3 | ok |
| 2026-11-06 13:58:30 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/luc_si_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:58:30 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/luc_si_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:58:30 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/quy_binh_up_v2.png | nano-banana-pro | 9 | ok |
| 2026-11-06 13:58:32 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/w_club_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:58:33 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/w_bow_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:58:34 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/w_peach_sword_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:58:35 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/w_paper_sabre_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:58:36 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/w_bell_staff_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:58:37 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/w_big_dao_v1.png | nano-banana | 3 | ok |
| 2026-11-06 13:59:43 | K2:gd2-map_v3 | gd2/map_v3/raw/props_allied_camp.png | nano-banana | 3 | ok |
| 2026-11-06 13:59:45 | K2:gd2-map_v3 | gd2/map_v3/raw/prop_allied_command_tent.png | nano-banana | 3 | ok |
| 2026-11-06 13:59:48 | K2:gd2-map_v3 | gd2/map_v3/raw/props_sishui_road.png | nano-banana | 3 | ok |
| 2026-11-06 13:59:50 | K2:gd2-map_v3 | gd2/map_v3/raw/props_luoyang_burning.png | nano-banana | 3 | ok |
| 2026-11-06 13:59:52 | K2:gd2-map_v3 | gd2/map_v3/raw/props_ruined_palace.png | nano-banana | 3 | ok |
| 2026-11-06 13:59:54 | K2:gd2-map_v3 | gd2/map_v3/raw/props_hulao.png | nano-banana | 3 | ok |
| 2026-11-06 13:59:56 | K2:gd2-map_v3 | gd2/map_v3/raw/prop_hulao_gate.png | nano-banana-pro | 9 | ok |
| 2026-11-06 14:00:08 | K2:gd2-quai_v3 | gd2/quai_v3/source/raw/tay_luong_binh_up_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 14:00:10 | K2:gd2-quai_v3 | gd2/quai_v3/source/raw/tay_luong_binh_side_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 14:00:17 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/lon_rung_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 14:00:18 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/gau_nau_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 14:00:19 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/hac_ho_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 14:00:20 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/phu_thuy_down_v1.png | nano-banana | 3 | ok |
| 2026-11-06 14:00:20 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/luc_si_up_v2.png | nano-banana-pro | 9 | ok |
| 2026-11-06 14:00:32 | K2:gd2-quai_v3 | gd2/quai_v3/source/raw/no_thu_ho_lao_side_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 14:00:50 | K2:gd2-quai_v3 | gd2/quai_v3/source/raw/no_thu_ho_lao_up_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 14:01:04 | K2:gd2-map_v3 | gd2/map_v3/raw/props_luoyang_houses_v2.png | nano-banana | 3 | ok |
| 2026-11-06 14:01:13 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/lon_rung_down_v1.png | nano-banana | 3 | ok |
| 2026-11-06 14:01:13 | K2:gd2-quai_v3 | gd2/quai_v3/source/raw/thich_khach_up_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 14:01:14 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/lon_rung_up_v1.png | nano-banana | 3 | ok |
| 2026-11-06 14:01:15 | K2:gd2-quai_v3 | gd2/quai_v3/source/raw/thich_khach_side_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 14:01:15 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/gau_nau_down_v1.png | nano-banana | 3 | ok |
| 2026-11-06 14:01:16 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/gau_nau_up_v1.png | nano-banana | 3 | ok |
| 2026-11-06 14:01:17 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/hac_ho_down_v1.png | nano-banana | 3 | ok |
| 2026-11-06 14:01:18 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/hac_ho_up_v1.png | nano-banana | 3 | ok |
| 2026-11-06 14:01:19 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/phu_thuy_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 14:01:19 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/phu_thuy_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 14:01:36 | K2:gd2-quai_v3 | gd2/quai_v3/source/raw/thiet_ve_dong_gia_up_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 14:01:44 | K2:gd2-quai_v3 | gd2/quai_v3/source/raw/thiet_ve_dong_gia_side_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 14:02:12 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/gau_nau_up_v2.png | nano-banana | 3 | ok |
| 2026-11-06 14:02:13 | K2:gd2-quai_v3 | gd2/quai_v3/source/raw/hoan_quan_side_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 14:02:18 | K2:gd2-quai_v3 | gd2/quai_v3/source/raw/hoan_quan_up_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 14:02:27 | K2:gd2-quai_v3 | gd2/quai_v3/source/raw/tay_luong_binh_side_rig_v2.png | nano-banana | 3 | ok |
| 2026-11-06 14:02:55 | K2:gd2-map_v3 | gd2/map_v3/raw/prop_hulao_cliff.png | nano-banana | 3 | ok |
| 2026-11-06 14:03:36 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/gau_nau_up_v3.png | nano-banana | 3 | ok |
| 2026-11-06 14:05:09 | K2:gd2-quai_v3 | gd2/quai_v3/source/raw/tay_luong_binh_side_rig_v3.png | nano-banana | 3 | ok |
| 2026-11-06 14:10:13 | K2:gd2-boss | gd2/boss/source/raw/lb_down_sketch_v1.png | nano-banana | 3 | ok |
| 2026-11-06 14:11:04 | K2:gd2-boss | gd2/boss/source/raw/lb_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 14:12:06 | K2:gd2-boss | gd2/boss/source/raw/lb_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 14:12:09 | K2:gd2-boss | gd2/boss/source/raw/lb_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 14:12:40 | K2:gd2-quai_v3 | gd2/quai_v3/source/raw/dagger.png | nano-banana | 3 | ok |
| 2026-11-06 14:12:55 | K2:gd2-quai_v3 | gd2/quai_v3/source/raw/whisk.png | nano-banana | 3 | ok |
| 2026-11-06 14:13:03 | K2:gd2-boss | gd2/boss/source/raw/lb_halberd_v1.png | nano-banana | 3 | ok |
> 14:14 tách nhánh cho nhanh: quai_v1b 45 (vùng 1 bổ sung, lấy từ quai_v1v2 360→330), quai_v3b 30 (HR + 2 tinh anh, lấy từ quai_v3 280→265; thêm 15 từ dự phòng). Dự phòng còn 60.
| 2026-11-06 14:16:28 | K2:gd2-quai_v3b | gd2/quai_v3b/source/raw/ly_giac_down.png | nano-banana | 3 | ok |
| 2026-11-06 14:16:28 | K2:gd2-quai_v3b | gd2/quai_v3b/source/raw/hoa_hung_down.png | nano-banana | 3 | ok |
| 2026-11-06 14:16:45 | K2:gd2-quai_v3b | gd2/quai_v3b/source/raw/ly_giac_up.png | nano-banana | 3 | ok |
| 2026-11-06 14:16:45 | K2:gd2-quai_v3b | gd2/quai_v3b/source/raw/hoa_hung_up.png | nano-banana | 3 | ok |
| 2026-11-06 14:17:01 | K2:gd2-quai_v3b | gd2/quai_v3b/source/raw/ly_giac_side.png | nano-banana | 3 | ok |
| 2026-11-06 14:17:02 | K2:gd2-quai_v3b | gd2/quai_v3b/source/raw/hoa_hung_side.png | nano-banana | 3 | ok |
| 2026-11-06 14:17:24 | K2:gd2-quai_v1b | gd2/quai_v1b/source/raw/dau_muc_down_v1.png | nano-banana | 3 | ok |
| 2026-11-06 14:17:24 | K2:gd2-quai_v1b | gd2/quai_v1b/source/raw/dau_muc_up_v1.png | nano-banana | 3 | ok |
| 2026-11-06 14:17:24 | K2:gd2-quai_v1b | gd2/quai_v1b/source/raw/dau_muc_side_v1.png | nano-banana | 3 | ok |
| 2026-11-06 14:18:07 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/w_flag_dia_v1.png | nano-banana | 3 | ok |
| 2026-11-06 14:18:07 | K2:gd2-quai_v1v2 | gd2/quai_v1v2/source/raw/w_flag_nhan_v1.png | nano-banana | 3 | ok |
| 2026-11-06 14:33:49 | K2:gd2-tonghop | CHỐT GĐ2 đợt A: ok 624 (quai_v1v2 228 · quai_v3 117 · boss 66 · npc 66 · map_v3 60 · map_v2 42 · quai_v3b 18 · ran_S 12 · quai_v1b 9 · icon_vfx 6); dòng lỗi 1 (icon_vfx 3, API không trừ); số dư K2 2068 → 1444 (trừ 624) khớp sổ | — | 0 | chốt |
| 2026-11-06 15:52:51 | K2:gd2-npc_b | gd2/npc_b/source/raw/npc_dao_khiem_v1.png | nano-banana | 3 | ok |
| 2026-11-06 15:52:53 | K2:gd2-boss_b | gd2/boss_b/source/raw/vt_sword_v1.png | nano-banana | 3 | ok |
| 2026-11-06 15:52:53 | K2:gd2-boss_b | gd2/boss_b/source/raw/vt_down_sketch_v1.png | nano-banana | 3 | ok |
| 2026-11-06 15:52:53 | K2:gd2-npc_b | gd2/npc_b/source/raw/npc_mi_truc_v1.png | nano-banana | 3 | ok |
| 2026-11-06 15:52:55 | K2:gd2-npc_b | gd2/npc_b/source/raw/npc_tran_dang_v1.png | nano-banana | 3 | ok |
| 2026-11-06 15:53:25 | K2:gd2-boss_b | gd2/boss_b/source/raw/vt_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 15:53:28 | K2:gd2-quai_v4b | gd2/quai_v4b/source/raw/tran_cung_down.png | nano-banana | 3 | ok |
| 2026-11-06 15:53:28 | K2:gd2-quai_v4b | gd2/quai_v4b/source/raw/cao_thuan_down.png | nano-banana | 3 | ok |
| 2026-11-06 15:53:28 | K2:gd2-map_v4b | gd2/map_v4b/raw/props_hapi.png | nano-banana | 3 | ok |
| 2026-11-06 15:53:30 | K2:gd2-map_v4b | gd2/map_v4b/raw/prop_hapi_wall_ruin.png | nano-banana | 3 | ok |
| 2026-11-06 15:53:32 | K2:gd2-map_v4b | gd2/map_v4b/raw/prop_shouchun_throne.png | nano-banana | 3 | ok |
| 2026-11-06 15:53:34 | K2:gd2-map_v4b | gd2/map_v4b/raw/props_shouchun.png | nano-banana | 3 | ok |
| 2026-11-06 15:53:36 | K2:gd2-map_v4b | gd2/map_v4b/raw/props_shouchun_b.png | nano-banana | 3 | ok |
| 2026-11-06 15:53:44 | K2:gd2-quai_v4b | gd2/quai_v4b/source/raw/tran_cung_up.png | nano-banana | 3 | ok |
| 2026-11-06 15:53:47 | K2:gd2-quai_v4b | gd2/quai_v4b/source/raw/cao_thuan_up.png | nano-banana | 3 | ok |
| 2026-11-06 15:53:52 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/ca_sau_side_rig.png | nano-banana | 3 | ok |
| 2026-11-06 15:53:52 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/quan_vien_thuat | nano-banana | 3 | lỗi |
| 2026-11-06 15:53:52 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/quan_vien_thuat | nano-banana-pro | 9 | lỗi |
| 2026-11-06 15:54:00 | K2:gd2-boss_b | gd2/boss_b/source/raw/vt_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 15:54:00 | K2:gd2-boss_b | gd2/boss_b/source/raw/vt_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 15:54:01 | K2:gd2-map_v4 | gd2/map_v4/raw/props_xuzhou.png | nano-banana | 3 | ok |
| 2026-11-06 15:54:01 | K2:gd2-quai_v4b | gd2/quai_v4b/source/raw/tran_cung_side.png | nano-banana | 3 | ok |
| 2026-11-06 15:54:01 | K2:gd2-quai_v4b | gd2/quai_v4b/source/raw/cao_thuan_side.png | nano-banana | 3 | ok |
| 2026-11-06 15:54:05 | K2:gd2-map_v4 | gd2/map_v4/raw/props_huai.png | nano-banana | 3 | ok |
| 2026-11-06 15:54:09 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/w_lao_moc.png | nano-banana | 3 | ok |
| 2026-11-06 15:54:10 | K2:gd2-map_v4 | gd2/map_v4/raw/props_mangdang.png | nano-banana | 3 | ok |
| 2026-11-06 15:54:12 | K2:gd2-quai_v4b | gd2/quai_v4b/source/raw/lang_ky_down.png | nano-banana | 3 | ok |
| 2026-11-06 15:54:14 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/quan_vien_thuat_down_rig.png | nano-banana | 3 | ok |
| 2026-11-06 15:54:14 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/quan_vien_thuat_side_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 15:54:25 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/w_khien.png | nano-banana | 3 | ok |
| 2026-11-06 15:54:25 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/ca_sau_down_rig.png | nano-banana | 3 | ok |
| 2026-11-06 15:54:31 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/dao_tac_mang_dang_down_rig.png | nano-banana | 3 | ok |
| 2026-11-06 15:54:35 | K2:gd2-quai_v4b | gd2/quai_v4b/source/raw/lang_ky_up.png | nano-banana | 3 | ok |
| 2026-11-06 15:54:41 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/dao_tac_mang_dang_side_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 15:54:41 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/w_dao_ngan.png | nano-banana | 3 | ok |
| 2026-11-06 15:54:41 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/ca_sau_up_rig.png | nano-banana | 3 | ok |
| 2026-11-06 15:54:47 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/thuy_tac_hoai_ha_down_rig.png | nano-banana | 3 | ok |
| 2026-11-06 15:54:54 | K2:gd2-quai_v4b | gd2/quai_v4b/source/raw/lang_ky_side.png | nano-banana | 3 | ok |
| 2026-11-06 15:54:57 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/w_kiem_dao.png | nano-banana | 3 | ok |
| 2026-11-06 15:55:04 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/ham_tran_doanh_down_rig.png | nano-banana | 3 | ok |
| 2026-11-06 15:55:06 | K2:gd2-quai_v4b | gd2/quai_v4b/source/raw/tran_cung_up.png | nano-banana | 3 | ok |
| 2026-11-06 15:55:10 | K2:gd2-map_v4b | gd2/map_v4b/raw/props_hapi_v2.png | nano-banana | 3 | ok |
| 2026-11-06 15:55:12 | K2:gd2-map_v4 | gd2/map_v4/raw/props_huai_v2.png | nano-banana | 3 | ok |
| 2026-11-06 15:55:16 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/thuy_tac_hoai_ha_side_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 15:55:17 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/phuong_si_vien_thuat_down_rig.png | nano-banana | 3 | ok |
| 2026-11-06 15:55:31 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/quan_vien_thuat_up_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 15:55:49 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/ham_tran_doanh_side_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 15:56:13 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/dao_tac_mang_dang_up_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 15:56:25 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/phuong_si_vien_thuat_side_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 15:56:39 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/ham_tran_doanh_up_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 15:56:39 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/thuy_tac_hoai_ha_up_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 15:57:05 | K2:gd2-quai_v4 | gd2/quai_v4/source/raw/phuong_si_vien_thuat_up_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:11:14 | K2:gd2-npc_b | gd2/npc_b/source/raw/npc_truong_lieu_v1.png | nano-banana | 3 | ok |
| 2026-11-06 16:11:16 | K2:gd2-npc_b | gd2/npc_b/source/raw/npc_hua_du_v1.png | nano-banana | 3 | ok |
| 2026-11-06 16:11:18 | K2:gd2-npc_b | gd2/npc_b/source/raw/npc_tuan_du_v1.png | nano-banana | 3 | ok |
| 2026-11-06 16:11:27 | K2:gd2-boss_b | gd2/boss_b/source/raw/vth_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:12:09 | K2:gd2-boss_b | gd2/boss_b/source/raw/vth_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:12:09 | K2:gd2-boss_b | gd2/boss_b/source/raw/vth_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:12:14 | K2:gd2-map_v5 | gd2/map_v5/raw/props_guandu_a.png | nano-banana | 3 | ok |
| 2026-11-06 16:12:14 | K2:gd2-map_v5 | gd2/map_v5/raw/props_guandu_b.png | nano-banana | 3 | ok |
| 2026-11-06 16:12:14 | K2:gd2-map_v5 | gd2/map_v5/raw/props_yanjin.png | nano-banana | 3 | ok |
| 2026-11-06 16:12:14 | K2:gd2-map_v5 | gd2/map_v5/raw/props_baima.png | nano-banana | 3 | ok |
| 2026-11-06 16:12:25 | K2:gd2-map_v5b | gd2/map_v5b/raw/props_wuchao.png | nano-banana | 3 | ok |
| 2026-11-06 16:12:35 | K2:gd2-quai_v5 | gd2/quai_v5/source/raw/w_kich.png | nano-banana | 3 | ok |
| 2026-11-06 16:12:35 | K2:gd2-quai_v5 | gd2/quai_v5/source/raw/ha_bac_kich_binh | nano-banana-pro | 9 | lỗi |
| 2026-11-06 16:12:35 | K2:gd2-quai_v5 | gd2/quai_v5/source/raw/ha_bac_kich_binh | nano-banana | 3 | lỗi |
| 2026-11-06 16:12:42 | K2:gd2-quai_v5 | gd2/quai_v5/source/raw/ha_bac_kich_binh_down_rig.png | nano-banana | 3 | ok |
| 2026-11-06 16:12:42 | K2:gd2-quai_v5 | gd2/quai_v5/source/raw/ha_bac_kich_binh_side_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:12:46 | K2:gd2-quai_v5b | gd2/quai_v5b/source/raw/nhan_luong_down.png | nano-banana | 3 | ok |
| 2026-11-06 16:12:46 | K2:gd2-quai_v5b | gd2/quai_v5b/source/raw/o_hoan_down.png | nano-banana | 3 | ok |
| 2026-11-06 16:12:46 | K2:gd2-quai_v5b | gd2/quai_v5b/source/raw/van_su_down.png | nano-banana | 3 | ok |
| 2026-11-06 16:12:47 | K2:gd2-map_v5b | gd2/map_v5b/raw/props_ye.png | nano-banana | 3 | ok |
| 2026-11-06 16:12:49 | K2:gd2-quai_v5b | gd2/quai_v5b/source/raw/nhan_luong_side.png | nano-banana | 3 | ok |
| 2026-11-06 16:12:49 | K2:gd2-quai_v5b | gd2/quai_v5b/source/raw/van_su_side.png | nano-banana | 3 | ok |
| 2026-11-06 16:12:49 | K2:gd2-quai_v5b | gd2/quai_v5b/source/raw/o_hoan_side.png | nano-banana | 3 | ok |
| 2026-11-06 16:12:51 | K2:gd2-quai_v5b | gd2/quai_v5b/source/raw/nhan_luong_up.png | nano-banana | 3 | ok |
| 2026-11-06 16:12:51 | K2:gd2-quai_v5b | gd2/quai_v5b/source/raw/van_su_up.png | nano-banana | 3 | ok |
| 2026-11-06 16:12:51 | K2:gd2-quai_v5b | gd2/quai_v5b/source/raw/o_hoan_up.png | nano-banana | 3 | ok |
| 2026-11-06 16:12:51 | K2:gd2-quai_v5 | gd2/quai_v5/source/raw/w_dai_kich.png | nano-banana | 3 | ok |
| 2026-11-06 16:12:59 | K2:gd2-quai_v5 | gd2/quai_v5/source/raw/tien_dang_no_thu_down_rig.png | nano-banana | 3 | ok |
| 2026-11-06 16:13:07 | K2:gd2-quai_v5 | gd2/quai_v5/source/raw/w_binh_dau.png | nano-banana | 3 | ok |
| 2026-11-06 16:13:08 | K2:gd2-quai_v5 | gd2/quai_v5/source/raw/tien_dang_no_thu_side_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:13:15 | K2:gd2-quai_v5 | gd2/quai_v5/source/raw/dai_kich_si_down_rig.png | nano-banana | 3 | ok |
| 2026-11-06 16:13:23 | K2:gd2-quai_v5 | gd2/quai_v5/source/raw/w_the_tre.png | nano-banana | 3 | ok |
| 2026-11-06 16:13:30 | K2:gd2-map_v5b | gd2/map_v5b/raw/props_wuchao_v2.png | nano-banana | 3 | ok |
| 2026-11-06 16:13:31 | K2:gd2-quai_v5 | gd2/quai_v5/source/raw/dai_kich_si_side_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:13:31 | K2:gd2-quai_v5 | gd2/quai_v5/source/raw/hoa_cong_o_sao_down_rig.png | nano-banana | 3 | ok |
| 2026-11-06 16:13:38 | K2:gd2-map_v5 | gd2/map_v5/raw/props_baima_v2.png | nano-banana | 3 | ok |
| 2026-11-06 16:13:48 | K2:gd2-quai_v5 | gd2/quai_v5/source/raw/muu_si_vien_gia_down_rig.png | nano-banana | 3 | ok |
| 2026-11-06 16:14:10 | K2:gd2-quai_v5 | gd2/quai_v5/source/raw/hoa_cong_o_sao_side_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:14:36 | K2:gd2-quai_v5 | gd2/quai_v5/source/raw/muu_si_vien_gia_side_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:15:17 | K2:gd2-quai_v5 | gd2/quai_v5/source/raw/ha_bac_kich_binh_up_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:15:50 | K2:gd2-quai_v5 | gd2/quai_v5/source/raw/tien_dang_no_thu_up_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:16:19 | K2:gd2-quai_v5 | gd2/quai_v5/source/raw/dai_kich_si_up_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:16:48 | K2:gd2-quai_v5 | gd2/quai_v5/source/raw/hoa_cong_o_sao_up_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:17:14 | K2:gd2-quai_v5 | gd2/quai_v5/source/raw/muu_si_vien_gia_up_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:25:55 | K2:gd2-tonghop_b | CHỐT GĐ2 đợt B (vùng 4+5) + sửa Lữ Bố: ok 432 (quai_v4 126 · quai_v5 117 · boss_b 60 · quai_v4b 30 · quai_v5b 27 · npc_b 18 · map_v4b 18 · map_v5 15 · map_v4 12 · map_v5b 9 · icon_vfx_b 0 · lubo_fix 0); số dư K2 1444 → 1012 (API) khớp sổ | — | 0 | chốt |
| 2026-11-06 16:42:48 | K2:gd2-map_v6b | gd2/map_v6b/raw/chibi_small.png | nano-banana | 3 | ok |
| 2026-11-06 16:42:48 | K2:gd2-map_v6b | gd2/map_v6b/raw/props_jiangling.png | nano-banana | 3 | ok |
| 2026-11-06 16:42:48 | K2:gd2-map_v6b | gd2/map_v6b/raw/chibi_cliff.png | nano-banana | 3 | ok |
| 2026-11-06 16:42:48 | K2:gd2-map_v6b | gd2/map_v6b/raw/chibi_chained.png | nano-banana | 3 | ok |
| 2026-11-06 16:42:52 | K2:gd2-boss_c | gd2/boss_c/source/raw/tt_down_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:43:04 | K2:gd2-npc_c | gd2/npc_c/source/raw/npc_gia_cat_luong_v1.png | nano-banana | 3 | ok |
| 2026-11-06 16:43:06 | K2:gd2-npc_c | gd2/npc_c/source/raw/npc_trieu_van_v1.png | nano-banana | 3 | ok |
| 2026-11-06 16:43:08 | K2:gd2-npc_c | gd2/npc_c/source/raw/npc_tu_thu_v1.png | nano-banana | 3 | ok |
| 2026-11-06 16:43:10 | K2:gd2-npc_c | gd2/npc_c/source/raw/npc_dong_tu_long_trung_v1.png | nano-banana | 3 | ok |
| 2026-11-06 16:43:12 | K2:gd2-quai_v6 | gd2/quai_v6/source/raw/giao_long_sheet3.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:43:12 | K2:gd2-quai_v6 | gd2/quai_v6/source/raw/thanh_chau_binh | nano-banana | 3 | lỗi |
| 2026-11-06 16:43:12 | K2:gd2-quai_v6 | gd2/quai_v6/source/raw/thanh_chau_binh | nano-banana-pro | 9 | lỗi |
| 2026-11-06 16:43:12 | K2:gd2-npc_c | gd2/npc_c/source/raw/npc_bang_thong_v1.png | nano-banana | 3 | ok |
| 2026-11-06 16:43:14 | K2:gd2-npc_c | gd2/npc_c/source/raw/prop_that_tinh_dan_v1.png | nano-banana | 3 | ok |
| 2026-11-06 16:43:28 | K2:gd2-quai_v6 | gd2/quai_v6/source/raw/thanh_chau_binh_down_rig.png | nano-banana | 3 | ok |
| 2026-11-06 16:43:28 | K2:gd2-quai_v6 | gd2/quai_v6/source/raw/thanh_chau_binh_side_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:43:35 | K2:gd2-boss_c | gd2/boss_c/source/raw/tt_up_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:43:38 | K2:gd2-boss_c | gd2/boss_c/source/raw/tt_side_v1.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:43:48 | K2:gd2-quai_v6 | gd2/quai_v6/source/raw/thuy_quan_kinh_chau_down_rig.png | nano-banana | 3 | ok |
| 2026-11-06 16:43:54 | K2:gd2-npc_c | gd2/npc_c/source/raw/prop_that_tinh_dan_v2.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:43:54 | K2:gd2-quai_v6 | gd2/quai_v6/source/raw/thuy_quan_kinh_chau_side_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:44:04 | K2:gd2-quai_v6 | gd2/quai_v6/source/raw/thiet_lien_binh_down_rig.png | nano-banana | 3 | ok |
| 2026-11-06 16:44:11 | K2:gd2-quai_v6b | gd2/quai_v6b/source/raw/ha_hau_down | nano-banana | 3 | lỗi |
| 2026-11-06 16:44:12 | K2:gd2-quai_v6b | gd2/quai_v6b/source/raw/ha_hau_side | nano-banana | 3 | lỗi |
| 2026-11-06 16:44:13 | K2:gd2-quai_v6b | gd2/quai_v6b/source/raw/ha_hau_up | nano-banana | 3 | lỗi |
| 2026-11-06 16:44:14 | K2:gd2-quai_v6b | gd2/quai_v6b/source/raw/hua_chu_down | nano-banana | 3 | lỗi |
| 2026-11-06 16:44:15 | K2:gd2-quai_v6b | gd2/quai_v6b/source/raw/hua_chu_side | nano-banana | 3 | lỗi |
| 2026-11-06 16:44:16 | K2:gd2-quai_v6b | gd2/quai_v6b/source/raw/hua_chu_up | nano-banana | 3 | lỗi |
| 2026-11-06 16:44:17 | K2:gd2-quai_v6b | gd2/quai_v6b/source/raw/ho_bao_down | nano-banana | 3 | lỗi |
| 2026-11-06 16:44:18 | K2:gd2-quai_v6b | gd2/quai_v6b/source/raw/ho_bao_side | nano-banana | 3 | lỗi |
| 2026-11-06 16:44:19 | K2:gd2-quai_v6b | gd2/quai_v6b/source/raw/ho_bao_up | nano-banana | 3 | lỗi |
| 2026-11-06 16:44:20 | K2:gd2-quai_v6 | gd2/quai_v6/source/raw/cung_thu_chien_thuyen_down_rig.png | nano-banana | 3 | ok |
| 2026-11-06 16:44:23 | K2:gd2-quai_v6 | gd2/quai_v6/source/raw/thiet_lien_binh_side_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:44:37 | K2:gd2-quai_v6 | gd2/quai_v6/source/raw/hoa_thuyen_cam_tu_down_rig.png | nano-banana | 3 | ok |
| 2026-11-06 16:44:49 | K2:gd2-quai_v6 | gd2/quai_v6/source/raw/cung_thu_chien_thuyen_side_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:44:57 | K2:gd2-quai_v6b | gd2/quai_v6b/source/raw/ha_hau_down.png | nano-banana | 3 | ok |
| 2026-11-06 16:44:58 | K2:gd2-quai_v6b | gd2/quai_v6b/source/raw/ha_hau_side.png | nano-banana | 3 | ok |
| 2026-11-06 16:44:59 | K2:gd2-quai_v6b | gd2/quai_v6b/source/raw/ha_hau_up.png | nano-banana | 3 | ok |
| 2026-11-06 16:45:00 | K2:gd2-quai_v6b | gd2/quai_v6b/source/raw/hua_chu_down.png | nano-banana | 3 | ok |
| 2026-11-06 16:45:01 | K2:gd2-quai_v6b | gd2/quai_v6b/source/raw/hua_chu_side.png | nano-banana | 3 | ok |
| 2026-11-06 16:45:02 | K2:gd2-quai_v6b | gd2/quai_v6b/source/raw/hua_chu_up.png | nano-banana | 3 | ok |
| 2026-11-06 16:45:03 | K2:gd2-quai_v6b | gd2/quai_v6b/source/raw/ho_bao_down.png | nano-banana | 3 | ok |
| 2026-11-06 16:45:22 | K2:gd2-quai_v6 | gd2/quai_v6/source/raw/hoa_thuyen_cam_tu_side_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:45:22 | K2:gd2-map_v6 | gd2/map_v6/raw/props_xinye.png | nano-banana | 3 | ok |
| 2026-11-06 16:45:22 | K2:gd2-map_v6 | gd2/map_v6/raw/props_bowang.png | nano-banana | 3 | ok |
| 2026-11-06 16:45:22 | K2:gd2-map_v6 | gd2/map_v6/raw/props_bowang_cliff.png | nano-banana | 3 | ok |
| 2026-11-06 16:45:22 | K2:gd2-map_v6 | gd2/map_v6/raw/prop_changban_bridge.png | nano-banana | 3 | ok |
| 2026-11-06 16:45:22 | K2:gd2-map_v6 | gd2/map_v6/raw/props_changban.png | nano-banana | 3 | ok |
| 2026-11-06 16:46:24 | K2:gd2-quai_v6b | gd2/quai_v6b/source/raw/ho_bao_up.png | nano-banana | 3 | ok |
| 2026-11-06 16:46:24 | K2:gd2-quai_v6b | gd2/quai_v6b/source/raw/ho_bao_side.png | nano-banana | 3 | ok |
| 2026-11-06 16:47:13 | K2:gd2-quai_v6b | gd2/quai_v6b/source/raw/hua_chu_down2.png | nano-banana | 3 | ok |
| 2026-11-06 16:47:53 | K2:gd2-quai_v6 | gd2/quai_v6/source/raw/thanh_chau_binh_up_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:48:29 | K2:gd2-quai_v6 | gd2/quai_v6/source/raw/thuy_quan_kinh_chau_up_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:48:56 | K2:gd2-quai_v6b | gd2/quai_v6b/source/raw/hua_chu_down3.png | nano-banana | 3 | ok |
| 2026-11-06 16:49:14 | K2:gd2-quai_v6 | gd2/quai_v6/source/raw/thiet_lien_binh_up_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:49:47 | K2:gd2-quai_v6 | gd2/quai_v6/source/raw/cung_thu_chien_thuyen_up_rig.png | nano-banana-pro | 9 | ok |
| 2026-11-06 16:50:13 | K2:gd2-quai_v6 | gd2/quai_v6/source/raw/hoa_thuyen_cam_tu_up_rig.png | nano-banana-pro | 9 | ok |
