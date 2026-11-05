# Bước 1 — Ảnh chuẩn (style anchor) — CHỜ DUYỆT

Ngày: 2026-11-05 · Công cụ: Meshy API (text-to-image / image-to-image) + hậu kỳ `art/tools/process_sprite.py`

## Bàn giao

| File (`sprites/`) | Ô | Vật thể ở 1x | Pivot |
|---|---|---|---|
| `hero_chien_nam_down_idle.png` (+`@2x`) | 128×128 | 60×96 | x=64, chân cách đáy 8 px |
| `mon_soi_xam_side_idle.png` (+`@2x`) | 128×128 | 83×60 | x=64 (giữa 4 chân), cách đáy 8 px |
| `prop_cay_dao.png` (+`@2x`) | 256×256 | 240×195 | x=128 (giữa gốc), cách đáy 8 px |
| `tile_co_duong_dat.png` (+`@2x`) | 512×512 (nền liền, không trong suốt) | — | — |

Xem thử: `preview_scene_1x.png` (ghép ở tỉ lệ game), `preview_scene_50pct.png` (50%, như trên điện thoại),
`preview_edges@2x.png` (soi viền trên nền đen / trắng / cỏ).

Tên file đang theo dạng `<mã>_<hướng>_idle.png` vì đây mới là 1 frame. Khi đóng sheet đủ hàng, tên file sẽ đúng quy ước `<mã>_<hướng>.png`.

## Model / seed / prompt

Prompt đầy đủ ở `source/prompts/*.txt`. Từng lần tạo có file `source/raw/*.json` ghi task id, model và prompt.

| Asset | Bản chọn | Model | Tham chiếu | Seed |
|---|---|---|---|---|
| hero_chien_nam | `raw/hero_chien_nam_v1.png` (task `…protest`) | nano-banana-pro, text-to-image, 3:4 | — | không có |
| mon_soi_xam | `raw/mon_soi_xam_v1.png` | nano-banana-pro, image-to-image, 4:3 | hero_v1 | không có |
| prop_cay_dao | `raw/prop_cay_dao_v1.png` | nano-banana-pro, image-to-image, 1:1 | hero_v1 | không có |
| tile_co_duong_dat | `raw/tile_co_duong_dat_v1.png` | nano-banana-pro, image-to-image, 1:1 | hero_v1 | không có |

Bản nháp bằng `nano-banana` (draft1, draft2) vẫn giữ trong `raw/` để so sánh. Model rẻ thường ra ảnh kiểu render 3D, có bóng dưới chân và nền magenta lệch (#D82591 thay vì #FF00FF), nên không dùng cho ảnh chuẩn.

Credit: 1026 → 966 (tốn 60). Mỗi ảnh nano-banana tốn 3 credit, nano-banana-pro tốn 9 credit.

## Hậu kỳ (giống nhau cho mọi asset)

1. Màu nền đo từ viền ảnh (Meshy pro ra khoảng #FC0DF9). Xoá nền bằng cách loang từ mép, rồi xoá thêm các vùng kín gần màu nền.
2. Khử viền hồng 3 px sát nền: điểm ảnh còn ám magenta được đổi về `#2A1A12`.
3. Thu nhỏ bằng Lanczos (alpha premultiplied) về @2x. Nới thêm viền ngoài `#2A1A12` để tổng độ dày khoảng 3 px ở 1x. Bản 1x là bản @2x thu nhỏ một nửa.
4. Ép màu: mỗi điểm ảnh lấy màu gần nhất (không gian Lab) trong các mã hex của STYLE_GUIDE §6, cộng tông bóng (hue −15°, độ sáng −25%) và highlight suy ra theo §5. Kiểm tra lại: 0 màu ngoài bảng, 0 điểm magenta.

## Checklist §10

| | hero | sói | cây | nền |
|---|---|---|---|---|
| Đặt cạnh ảnh chuẩn: viền, bóng, độ đậm giống nhau | ✅ (cùng tham chiếu hero) | ✅ | ✅ | ✅ |
| Màu nằm trong bảng màu | ✅ | ✅ | ✅ | ✅ |
| Nguồn sáng trên-trái | ✅ | ✅ | ✅ | ✅ |
| Chiều cao đúng §3; pivot giữa chân, cách đáy 8 px | ✅ 96 px | ⚠️ 60 cao × 83 dài (yêu cầu ~90 dài) | — (chưa có quy định) | — |
| Nền trong suốt sạch, không lem | ✅ | ✅ | ✅ | n/a |
| Không bóng dưới chân | ✅ | ✅ | ✅ | ✅ |
| Đủ hàng / frame | n/a (Bước 1 chỉ 1 frame idle) | n/a | n/a | n/a |
| Tên file đúng quy ước | ⚠️ thêm hậu tố `_idle` (xem trên) | ⚠️ | ✅ | ✅ |
| Xem ở 50%: vẫn nhận ra nhân vật | ✅ | ✅ | ✅ | ✅ |

## Chỗ chưa chắc / cần hỏi

1. **Phần B "front view, A-pose" mâu thuẫn với góc 3/4 từ trên xuống ở STYLE_GUIDE §2.** Mình giữ khối STYLE nhưng thay đoạn này bằng "3/4 top-down, facing the viewer, relaxed idle". A-pose chỉ hợp khi định dựng 3D.
2. **Meshy API không có seed và không có negative prompt.** Mình ghi task id và dùng ảnh tham chiếu (image-to-image) để giữ đồng bộ. Các nội dung cần tránh được đưa vào prompt chính dưới dạng "no shadow, flat 2D, not 3D".
3. **Kích thước cây đào và mẩu nền chưa có trong tài liệu.** Mình tự chọn: cây trong ô 256, cao khoảng 2 lần nhân vật để người đi khuất được sau tán; mẩu nền 512 px ở tỉ lệ 1x.
4. **Lưỡi đao màu thép xám không có trong bảng.** Bước ép màu đã đưa về gần `#D8D2C4` / `#8C8579`. Có nên thêm 2 màu thép vào §6 không?
5. **Viền nền:** §4 quy định tileset dùng viền 2 px màu tối của vật liệu, nhưng ảnh đang có nét nâu đậm ở mép đường đất.
6. **Nét trong ở 1x mảnh hơn 1.5 px:** ảnh gốc khoảng 1100 px thu xuống 96 px nên nét trong chỉ còn khoảng 0.75 px. Viền ngoài đã được nới lên 3 px. Nếu cần nét trong dày hơn thì phải vẽ tay lại.
7. **Công cụ animation cho Bước 2:** client là Godot. Dùng Godot Skeleton2D (khỏi cần license Spine) hay bắt buộc Spine / DragonBones?
