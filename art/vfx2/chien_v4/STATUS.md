# STATUS: chien_v4 (Mãnh Tướng: chém lửa, bỏ rồng)

Đã chép 1x vào `client/assets/sprites/`:
- `fx_hoanh_tao`, `fx_thiet_bich`: ghi đè, bản cũ để trong `old/`;
- `fx_tram_kich_bay`, `fx_tram_kich_no`, `fx_tram_kich_tu`: file mới;
- `skill_c_1..3`: ghi đè, bản cũ để trong `old/`.

| file | ô | frame | fps |
|---|---|---|---|
| fx_hoanh_tao | 384×384 | 16 | 16 |
| fx_tram_kich_bay | 256×192 | 6 (lặp) | 16 |
| fx_tram_kich_no | 256×256 | 10 | 16 |
| fx_tram_kich_tu | 192×192 | 4 | 16 |
| fx_thiet_bich | 256×256 | 12 (lặp) | 16 |
| skill_c_1..3 | 96×96 | | |

Credit: 9 / 25 (K2:skill_v4-chien, 1 lần nano-banana-pro cho tờ icon). Mọi fx dựng bằng script, 0 credit.

## Việc cần lập trình / luồng chính
1. Gộp `sprites_entries.json` vào `sprites.json`. `fx_hoanh_tao` đổi từ 12 lên 16 frame. `fx_thiet_bich` đổi fps từ 12 lên 16.
2. Đạn: lead = 42 (mép trước ở x=170). Khớp `FX_CHAIN["c_2"]` hiện có, không cần sửa.
3. `FX_BY_SKILL["c_2"]` vẫn là `fx_dot_kich`. Chuỗi c_2 chạy qua `FX_CHAIN`, nên `fx_dot_kich` không còn dùng.
4. Đổi tên và mô tả chiêu (c_1 Cuồng Phong Trảm, c_2 Trảm Kích, c_3 Chiến Thần Giáng Lâm) nếu chưa đổi.

## Kiểm tra (`preview/checks.json`)
- Mép ô alpha = 0, không có màu ngả tím.
- Alpha trung bình lớn nhất: hoanh_tao 0,09 · bay 0,11 · no 0,05 · tu 0,04 · thiet_bich 0,17.
- Đạn và hào quang lặp liền: chênh frame cuối→đầu bằng chênh giữa 2 frame liền nhau.

## Chưa ưng
- Đạn: lưỡi lửa phía sau hơi lượn sóng như khói, chưa thành sợi lửa sắc như ảnh mẫu. Khi client vẽ 2 bóng mờ trên cỏ, phần đuôi hơi nhoè.
- c_1: lúc vệt quét qua phía trước người, người bị che khoảng 1 frame. Vòng lửa dưới chân khá đậm.
- c_3: tia sáng thẳng đứng, đều. Chưa có cột sáng lớn bùng lên như ảnh mẫu (vì là hiệu ứng lặp).
- Icon c_2: lưỡi liềm cam trên đĩa đỏ cam, độ tương phản vừa phải.

XONG
