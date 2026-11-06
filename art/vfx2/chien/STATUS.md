# STATUS: chien (Hỏa Long)

## Việc cần lập trình / luồng chính
1. **Gộp `sprites_entries.json` vào `sprites.json` NGAY** khi chép ảnh.
   - Ô đã đổi: dot_kich 640×256, hoanh_tao 384, ba_vuong 576.
   - Nếu chưa có `cell`, client lấy ô vuông = chiều cao ảnh, nên `fx_dot_kich` bị cắt sai (256×256).
   - Các file 1x đã chép đè vào `client/assets/sprites/`. Bản cũ ở `old/`.
2. Đổi tên chiêu:
   - c_1 Tam Long Phá Thiên
   - c_2 Hỏa Long Xuất Hải
   - c_3 Long Viêm Hộ Thể
   - c_4 Vẫn Thạch Hỏa Vũ
3. Procedural còn lại có thể đổi sang màu lửa:
   - `_ring(..., Pal.FX_PHYS)` + `whirl` của c_1 trong `fx.gd`, nếu vẫn vẽ chồng lên ảnh;
   - vòng `FX_BUFF` của c_3.
4. Tuỳ chọn:
   - `fx_ba_vuong` thuộc FX_NORMAL, nên vẽ ở lớp mặt đất, DƯỚI nhân vật. Thiên thạch rơi sẽ bị người che. Muốn đẹp hơn thì tách lớp, hoặc cho vào FX_MIX (lớp `texts`, trên nhân vật).
   - `fx_slash` không làm vì dùng chung với `mon_atk`. Muốn chém lửa riêng cho chien thì thêm file mới, vd `fx_slash_chien`, rồi map `c_basic` sang file đó.

## Chưa ưng
- Blend ADD trên cỏ sáng làm rồng/lửa ngả vàng-trắng (dot_kich, thiet_bich), như ghi chú cũ. Trên nền tối thì đúng dải cam-đỏ.
- Rồng ở thiet_bich nhỏ (dài 150 px). Ở hai mép elip, thân bị nén nhẹ do cong gắt.
- Vòng lửa hoanh_tao là tròn thật (khớp bán kính trúng), không dẹt phối cảnh.

| file | ô | frame | fps | credit |
|---|---|---|---|---|
| fx_hoanh_tao | 384×384 | 12 | 16 | (chung) |
| fx_dot_kich | 640×256 | 10 | 16 | (chung) |
| fx_thiet_bich | 256×256 | 12 | 12 | (chung) |
| fx_ba_vuong | 576×576 | 14 | 14 | (chung) |
| tổng Meshy | | | | 30 / 50 (3 pro + 1 nano) |

XONG
