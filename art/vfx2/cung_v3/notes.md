# VFX Cung Thủ v3: k_4 Thiên Tiễn Giáng Thế (nhánh `cung_v3`, 2026-11-06)

Blend THƯỜNG, vẽ trên nhân vật. Ảnh gốc Meshy ở `source/`, prompt ở `source/prompts/`:
- `arrow_solid`: mũi tên đặc vàng-ngọc, nền trắng, tách alpha bằng loang từ mép; viền đen đổi thành lục sẫm.
- `rune_circle`: vòng phù văn, nền đen.
- `leaves`: lá, dùng lại của nhánh cung v2.

Hoạt hình dựng bằng `tools/build.py`: làm ở 2x rồi thu về 1x, ép 13 màu lục + vàng như v2.

Dựng lại: `cd art/vfx2/cung_v3 && uv run -q --python 3.12 --with pillow --with numpy --with scipy python tools/build.py [tên...]`

| File | Ô | Frame/fps | Các pha |
|---|---|---|---|
| fx_thien_tien_tu | 256×256 | 8/16 | f0–2: vòng phù văn nở dưới chân và xoay 11°/frame (1x), 34 hạt vàng xoáy hút vào cầu ở ngực, 6 lá xoáy co vào. f3–5: cột sáng mảnh bốc từ vòng, cầu lớn dần, tia xoay. f5: vòng bừng + sao 8 cánh (client phóng tên ở 0,35 s). f6–7: vòng lóe loang ra, lá bị thổi bật, vòng phù văn tắt. |
| fx_xuyen_van | 384×176 | 8/16, lặp | Mũi tên đặc dài 180 px, mũi ở x≈286. 2 sợi xoắn lục/vàng quấn thân, sóng chạy từ mũi về đuôi, có trước/sau. Đốm vàng chạy dọc thân. Vệt sao chổi 5 dải uốn sóng cuộn trái. Mũi lóe: sao xoay, 2 bộ tia nhấp nháy ngược pha, 2 vòng xung kích hình nón sinh ở mũi rồi trôi về sau. Tia lửa và sao lấp lánh. |
| fx_thien_tien_no | 448×640 | 16/16 | f0: tên lớn (200 px) lao xuống. f1–3: cắm, chớp 8 cánh, mảnh sáng bắn ra, 3 sóng xung kích elip, 9 vết nứt vàng lan ra. f2–10: cột sáng trời (rộng tối đa ~95 px), vòng phù văn nở 0,3→1 (R≈118, xoay) và bừng f4–6. f3–11: 24 tên ánh sáng (80–100 px) rơi trong bán kính 100, mỗi mũi có vệt vàng; chạm đất thì lóe vàng và gợn vòng; tên cắm lại. f10–15: tên tan từ đuôi xuống, mép tan lóe vàng, 90 hạt sáng bay lên, mờ hết ở f15. |

Kiểm tra (`preview/checks.json`):
- mép ô alpha = 0;
- alpha trung bình mỗi frame ≤ 0,16;
- 0 px tím;
- 13 màu.

Preview:
- `preview/chain.gif`: tụ lực → đạn bay 260 px (0,6→1, 2 bóng mờ) → nổ ở chân quái. Thời gian bay giả định 0,4 s.
- Mỗi file có `.gif` và `_strip.png` riêng; `contact.png` là frame đỉnh.
