# STATUS — nhánh muu (Băng Long)

Credit Meshy: **36 / 50**. 4 ảnh nano-banana-pro, mỗi ảnh 9 credit:
- `dragon`;
- `crystals`: bỏ, hình chữ X;
- `crystals2`: vẽ lại `crystals`;
- `spikes`.

| File | Ô | Frame | fps | Blend | Đã chép vào client |
|---|---|---|---|---|---|
| fx_hoa_ke | 448×448 | 14 | 16 | thường | ✔ (cũ ở old/) |
| fx_loi_kich | 384×512 | 12 | 16 | ADD | ✔ |
| fx_hoi_xuan | 256×256 | 12 | 14 | ADD | ✔ |
| fx_bat_tran | 560×560 | 14 | 14 | thường | ✔ |
| fx_phu_chu | 96×48 | 4 | 12 | ADD, lặp | ✔ |

Meta: `sprites_entries.json`.

## Cần lập trình / luồng chính
- **Gộp `sprites_entries.json` vào `sprites.json` trước khi phát hành.**
  - `sprites.json` hiện chưa có mục nào cho 5 file này.
  - Thiếu meta thì `fx_loi_kich` bị cắt theo `FX_CELL_W` = 128, sai; `fx_phu_chu` thành ô 48×48, sai.
  - 3 file ô vuông vẫn chạy đúng nhưng với fps mặc định 12, chậm hơn một chút.
  - Sau khi gộp nên xoá `fx_loi_kich` khỏi `FX_CELL_W`, hoặc để nguyên (meta được ưu tiên).
- Đổi tên chiêu theo BRIEF: m_1 Tam Long Băng Phá, m_2 Băng Long Xuất Hải, m_3 Băng Long Hộ Thể, m_4 Băng Tinh Vẫn Lạc, m_basic Băng Châm.
  - Màu procedural còn dùng `FX_LIGHTNING` / `FX_BUFF` (vd. bolt, talisman khi không có ảnh). Nên đổi sang băng.
- `fx_loi_kich`: rồng chạm mục tiêu ở frame 5/12 (≈0,31 s). Nếu sát thương hiện ngay lúc bấm thì hơi lệch. Có thể trễ số sát thương ~0,3 s.
- `fx_hoa_ke` blend thường nằm ở lớp ground, nên rồng bị vẽ DƯỚI nhân vật. Muốn rồng đè lên người thì phải tách lớp, cần code.

## Chưa ưng
- Blend ADD trên cỏ sáng làm băng ngả trắng-xanh bạc hà (`loi_kich`, `hoi_xuan`). Đây là tính chất của ADD, giống ghi chú GĐ1.
- Ở khúc rồng ngoặt gấp (`loi_kich` f4, `hoa_ke` lúc bổ xuống), bờm đầu bị nén/nhoè.
- `bat_tran`: tinh thể đang rơi chỉ thấy rõ ở nửa trên-trái (rơi chéo 2 frame); tinh thể cắm đất hơi nhoè sáng.
- Rồng blend thường (`hoa_ke`) hơi nhạt so với ảnh tham khảo, vì alpha tách theo độ sáng.

XONG
