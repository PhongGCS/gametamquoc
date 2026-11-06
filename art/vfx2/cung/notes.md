# VFX Cung Thủ v2 (nhánh `cung`, 2026-11-06)

Ảnh gốc Meshy (nền đen) ở `source/` (prompt ở `source/prompts/`), hoạt hình dựng bằng `tools/build.py` (numpy, làm ở 2x rồi thu 1x).

Dựng lại: `cd art/vfx2/cung && uv run -q --python 3.12 --with pillow --with numpy --with scipy python tools/build.py [tên...]`
→ `sprites/` (1x + @2x), `preview/` (gif đúng blend trên terrain_grass + hero_cung_nam_p1_down, `*_strip.png`, `contact.png`, `checks.json`), `sprites_entries.json`.

| File | Ô | Frame | fps | Blend | Nguồn | Cách dựng |
|---|---|---|---|---|---|---|
| fx_lien_tien | 256×96 | 4 lặp | 12 | ADD | arrow_h | 3 mũi tên lục ánh vàng (giữa vượt lên trước), vệt ruy băng cuộn sang trái liền mạch, đầu mũi lóe vàng, hạt trôi. Mũi giữa ở tâm+63 px |
| fx_tien_vu | 320×480 | 10 | 12 | thường | arrow_down | tâm ô = chân điểm đích; vòng vàng R=125 (tròn thật) báo trước → 28 mũi tên rơi chéo 12° (vệt vàng), chạm đất frame 2–6: chớp vàng + cột sáng + vòng sóng; tên cắm lại rồi mờ dần frame 7–9. Mũi tên có viền lục sẫm mờ để nổi trên cỏ |
| fx_ung_nhan | 192×192 | 8 lặp | 12 | ADD | wind, leaves | 2 vòng gió xoáy dẹt (chân + hông, ngược chiều, 45°/frame), 2 bóng tàn ảnh lục (viền sáng từ dáng hero_cung p1) lệch trái/phải xen kẽ, 6 lá bay vòng, vệt gió ngang |
| fx_xuyen_van | 384×176 | 6 lặp | 12 | ADD | arrow_big | mũi tên lớn vàng-lục quấn xoắn năng lượng, vệt sao chổi cuộn, 12 tia sáng xoay quanh mũi (lặp liền), sao lấp lánh. Mũi ở tâm+150 px |
| fx_arrow | 64×16 | 1 | – | ADD | arrow_h | mũi tên lục thu nhỏ |

Màu: ép về 13 bậc (lục `1F5A32 2E7D45 3E8E4E 52B060 7EE07E A8F0A0 D2FAC8 F0FFE0` + vàng `9C7A22 C9A035 E8C547 F5DC7A FFF2B8`), độ mềm nằm ở alpha. 0 px gần tím `#5A2E8F`.
Kiểm tra (preview/checks.json): mép ô alpha ≤ 13/255 (tien_vu: tên rơi vào từ mép trên, có chủ ý); alpha TB frame ≤ 0,235; ung_nhan 0,10.
Bản cũ (GĐ1) sao lưu ở `old/`.
