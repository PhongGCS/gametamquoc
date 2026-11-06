# STATUS: nhánh cung_v3 (k_4 Thiên Tiễn Giáng Thế)

| File | Ô | Frame | fps | Ghi chú |
|---|---|---|---|---|
| fx_thien_tien_tu | 256×256 | 8 | 16 | tụ lực, neo thân, 0,5 s, đỉnh ở f5 |
| fx_xuyen_van | 384×176 | 8 (lặp) | 16 | đạn, làm lại, mũi ở x≈286 |
| fx_thien_tien_no | 448×640 | 16 | 16 | nổ, tâm = chân mục tiêu, 1,0 s |

- Bản 1x đã chép vào `client/assets/sprites/`. Bản `fx_xuyen_van` cũ (v2) sao lưu ở `old/`.
- Meta ở `sprites_entries.json`, chưa gộp vào sprites.json.
- `fx_xuyen_van` đổi meta: 6 frame/12 fps → 8 frame/16 fps, ô giữ nguyên.

Credit Meshy (K2:skill_v3-cung): **18/30**, gồm 2× nano-banana-pro: `arrow_solid`, `rune_circle`. Không vẽ lại lần nào.

## Cần lập trình (luồng chính)
- Gộp `sprites_entries.json` vào sprites.json. Nếu chưa gộp, `fx_xuyen_van` sẽ cắt sai số frame.
- Nối `FX_CHAIN` cho k_4: `tu` → `fx_xuyen_van` (arc 0) → `fx_thien_tien_no`. Lúc giao, fx.gd trong repo chưa có `FX_CHAIN`/`arcproj`, nên preview làm theo BRIEF_V3.
- Mưa tên chạm đất ở f3–11 (0,2–0,7 s sau khi trúng). Nếu muốn số sát thương nhảy theo nhịp mưa, có thể trễ hoặc chia nhiều nhịp.

## Chưa ưng
- Lục trên nền cỏ lục kém tương phản: vòng phù văn và lá ở tụ lực khá chìm, phần vàng nổi hơn.
- Tên lớn và cột sáng che gần hết quái trong ~0,6 s đầu của nổ (cố ý cho uy lực, nhưng che thân quái).
- Đạn: mũi tên tự nó không chuyển động, chỉ năng lượng quanh nó chuyển động. Vệt sao chổi ngắn, khoảng 115 px sau đuôi.

XONG
