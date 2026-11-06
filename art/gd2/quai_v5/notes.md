# Nhánh quai_v5 — quái thường vùng 5 (Quan Độ / Hà Bắc), 2026-11-06

Làm theo `art/gd2/BRIEF_GD2A.md` và `BRIEF_GD2B.md`.
- Sheet MON 768×640: ô 128, pivot (64,120), 5 hàng (idle 4 · walk 6 · attack 6 · hurt 2 · die 6). Side quay phải.
- Bản 1x đã chép vào `client/assets/sprites/`. Tên đều mới, không đè file nào. Bản @2x để ở `sprites/`.
- Mục meta: `sprites_entries.json`, 18 mục `{"cell":[128,128],"pivot":[64,120]}`.
- Tinh anh và kỵ binh HR vùng 5 thuộc nhánh `quai_v5b`, nhánh này không làm.

## Màu quân Viên Thiệu
- Áo chính: vàng đất `#C9962A`, bóng `#A87B2E`.
- Giáp và áo ngoài: nâu da `#6B3A22`. Quần: nâu đất `#7A5230`.
- Đai: trắng ngà `#EFE8D8`. Điểm nhấn: đỏ đục `#8E3B32` (dải mũ, tua).
- Không có khăn vàng trên đầu, để khác Khăn Vàng. Cũng khác quân Viên Thuật (vùng 4, áo `#A87B2E`, tua vàng).

## Bảng giao

| Mã | Cấp | Rig / nguồn | Vũ khí | Đòn (frame 4 = trúng) | Ảnh duyệt |
|---|---|---|---|---|---|
| mon_ha_bac_kich_binh | 90 | H: nano down + pro up/side | kích 1 lưỡi ngang (nano `w_kich`, 0.72) | đâm kích (`thrust`) | preview/preview_mon_ha_bac_kich_binh.png |
| mon_tien_dang_no_thu | 93 | H: nano down + pro up/side; ống tên sau lưng | nỏ lớn `w_no` dùng lại của quai_v3 (to 0.72) | bắn nỏ (`shoot`): **frame 4 bắn**, đạn `fx_mon_no` | preview/preview_mon_tien_dang_no_thu.png |
| mon_dai_kich_si | 99 | H to con: nano down + pro up/side; H 102 (idle 102–105) | đại kích 2 lưỡi (nano `w_dai_kich`) | quét rộng (`chop` sửa = `sweep`: side kích dựng đứng ở frame 1–2, up rút ngắn khi quét xuống) | preview/preview_mon_dai_kich_si.png |
| mon_hoa_cong_o_sao | 107 | H: nano down (khăn đầu tô lại nâu) + pro up/side | bình dầu cháy (nano `w_binh_dau`) | ném qua vai (`chop` sửa = `throw`): **frame 4 thả bình**, bình trong tay ẩn ở frame 4–5; đạn `fx_mon_lua_nem` | preview/preview_mon_hoa_cong_o_sao.png |
| mon_muu_si_vien_gia | 110 | H áo văn quan: nano down + pro up/side | thẻ tre cuộn (nano `w_the_tre`) | niệm phép (`cast`, mới): 1–3 giơ dần, **frame 4 giơ cao nhất** (gọi quân / hồi máu, fx `fx_mon_hoi_mau` do nhánh icon_vfx_b vẽ) | preview/preview_mon_muu_si_vien_gia.png |
| mon_gau_tuyet | 114 | Q2: dùng nguyên rig + animation `mon_gau_nau` (quai_v1b). Ảnh gốc gấu nâu được tô lại bằng `tools/recolor_bear.py` (lông `#EFE8D8`/`#D8D2C4`, bóng `#8C8579`). H 70 (gấu nâu 66). 0 credit | — | vồ (của gấu nâu) | preview/preview_mon_gau_tuyet.png |

Ảnh duyệt tổng: `preview_quai_v5.png` (6 quái × 3 hướng × idle/walk/attack/hurt/die, đặt cạnh hero P1).

## §10 (`tools/check.py`, bản Godot)
Kết quả cho cả 6 quái × 3 hướng:
- 0 màu ngoài bảng §6 (cả 1x và @2x).
- Đáy idle ở y=119.
- 0 frame chạm mép, 0 mảnh rời.
- IoU Godot/Python ≥ 0.9997.

Chiều cao idle:

| Quái | Cao idle (px) |
|---|---|
| Kích binh | 96–99 |
| Nỏ thủ | 95–98 |
| Đại kích sĩ | 102–105 |
| Hỏa công | 94–97 |
| Mưu sĩ | 96–99 |
| Gấu tuyết | 68–70 |

Render Godot lấy được khoá ngay, không phải chờ. Bản giao không dùng render Python.

## Cách làm
- Tool và spec chép từ quai_v4 (`tools/*`, `specs/h_auto.py`, `h_common.py`), đổi đường dẫn sang quai_v5. Quy trình giống quai_v4.
- Thêm `tools/gen_w.sh` (sinh vũ khí), `tools/recolor_bear.py`, `tools/fix_headband.py`.
- `fix_headband.py`: ảnh nano down của hỏa công vẽ khăn đầu màu vàng. Tô lại thành nâu `#5A4632` cho khớp ảnh side (side vốn đã nâu). Sau đó dùng ảnh đã sửa làm ref cho pro up.
- Khi vũ khí thõng ở tay phải hướng up làm đáy chân lệch xuống 120–123: cho nắm thấp hơn (`grip_frac` 0.78–0.8, chỉ hướng up). Áp dụng cho nỏ thủ và đại kích.

## Credit (sổ `gear/credit_ledger.md`, K2:gd2-quai_v5): **117** / 200
- 9 nano = 27: 5 ảnh down + 4 vũ khí.
- 10 pro = 90: 5 ảnh up + 5 ảnh side.
- 2 lần gọi lỗi lúc đầu do zsh không tách tham số tên. Hai lần này không tốn credit.
- Không vẽ lại ảnh nào.

## FX cho nhánh icon_vfx_b
- Nỏ thủ dùng `fx_mon_no` có sẵn. Hỏa công dùng `fx_mon_lua_nem` có sẵn.
- Mưu sĩ cần `fx_mon_hoi_mau`, ra ở frame 4 đòn đánh (tay cầm thẻ tre giơ cao).
- Kích binh, đại kích sĩ, gấu tuyết đánh cận chiến, dùng fx va chạm chung.

## AD cần xem
- **Gấu tuyết** là gấu nâu tô lại màu, cùng hình và cùng animation. Lông trắng làm lộ rõ hơn vài vạch nối bộ phận vốn có từ rig gấu nâu (cổ ở frame vồ, gốc chân). Ở 1x thì nhỏ.
- **Mưu sĩ**:
  - Áo bào dài nên khi đi, vạt áo tách theo 2 chân (giống phương sĩ vùng 4).
  - Side frame 4: tay giơ thẻ tre ngang vai, phía trước.
- **Đại kích sĩ side**: vai giáp to đi theo tay khi giơ kích, nên nhìn hơi rời thân ở frame 1–2.
- **Hỏa công**:
  - Khăn đầu down là màu tô lại.
  - Up có khăn màu ô liu nâu, hơi xám hơn side.
- **Kích binh**: áo nano down nâu hơn side (side vàng đất nhiều hơn). Đều nằm trong bảng màu.
