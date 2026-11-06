# STATUS — nhánh cung (VFX Cung Thủ v2)

| File | Ô | Frame | fps | Ghi chú |
|---|---|---|---|---|
| fx_lien_tien | 256×96 | 4 (lặp) | 12 | đạn ADD, 3 mũi |
| fx_tien_vu | 320×480 | 10 | 12 | mặt đất, blend thường, 0,83 s |
| fx_ung_nhan | 192×192 | 8 (lặp) | 12 | thân, ADD |
| fx_xuyen_van | 384×176 | 6 (lặp) | 12 | đạn ADD |
| fx_arrow | 64×16 | 1 | 12 | đạn ADD (tùy chọn) |

1x đã chép vào `client/assets/sprites/` (bản cũ ở `old/`). Meta ở `sprites_entries.json` (chưa gộp vào sprites.json).

Credit Meshy (K2:skill_v2-cung): **33/50** — 3× nano-banana-pro (arrow_h, arrow_big, wind) + 2× nano-banana (arrow_down, leaves). Không vẽ lại lần nào.

## Cần lập trình (luồng chính)
- Gộp `sprites_entries.json` vào `sprites.json` (ô mới: lien_tien 256×96, tien_vu 320×480, xuyen_van 384×176; nếu không gộp, client đoán ô = chiều cao → sai số frame).
- Đổi tên chiêu hiển thị: k_1 Xuyên Tâm Tiễn, k_2 Vạn Tiễn Tề Phát, k_3 Ảnh Bộ, k_4 Thiên Tiễn Giáng Thế.
- Đạn cung trúng đích đang nổ `fx_hit` (màu Chém); nên đổi sang chớp lục/vàng (Pal.FX_WIND → dải lục `#3E8E4E/#7EE07E/#F0FFE0` + vàng `#E8C547`) — procedural `rain`/`spark`/`arrow` của cung vẫn màu gió xanh lam cũ.
- `fx_tien_vu` dài 0,83 s, tên chạm đất frame 2–6 (0,17–0,5 s): nếu server tính sát thương ngay lúc cast thì có thể trễ hình ~0,2 s.

## Chưa ưng
- Trên cỏ sáng, ADD làm lục bị bạc trắng (tính chất blend); xuyen_van đầu mũi khá chói.
- Tàn ảnh ung_nhan dùng dáng hero_cung_nam p1 hướng xuống, không theo hướng/giới tính/trang bị thật.
- Mũi tên cắm đất ở tien_vu trông như lưỡi lá lục hơn là tên có lông đuôi.

XONG
