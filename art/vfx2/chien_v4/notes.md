# VFX v4 chien: chém lửa (bỏ rồng)

Mọi fx dựng bằng script (`tools/effects.py`, 0 credit). Blend thường, alpha thật, 16 fps.
- Khối chính `crescent()`: vệt lưỡi liềm trong toạ độ cực. Mép ngoài lõi `#FFF1B0`, thân cam `#FF7A2A`, mép trong và viền mảnh màu đỏ `#B8321A`.
- Vân lửa là nhiễu kéo dọc theo cung, gắn vào vệt nên chạy theo vệt. Đuôi vệt tan thành sợi theo ngưỡng nhiễu.
- Tia lửa (`Sparks`) tính theo thời gian liên tục, có cản và trọng lực, vẽ thành vệt ngắn. Không random theo frame, nên chuyển động không giật.
- Đạn (`bay`) và hào quang (`thiet_bich`): mọi chuyển động tuần hoàn theo pha i/n, nên lặp liền.

## File
| file | ô | frame | fps | ghi chú |
|---|---|---|---|---|
| fx_hoanh_tao | 384×384 | 16 | 16 | 2 vệt chém trên 2 vòng nghiêng khác nhau (mép R 122 / 110), quay nhanh dần khoảng 2,4 vòng. Nửa cung phía sau mờ 60% ở vùng người. Có vòng lửa mảnh dưới chân lan tới r≈114 và tia lửa văng tiếp tuyến. |
| fx_tram_kich_bay | 256×192 | 6 (lặp) | 16 | Lưỡi liềm dựng đứng cao 148, đỉnh (mép trước) ở **x=170**. Lưỡi lửa chảy về trái, tia lửa rơi. |
| fx_tram_kich_no | 256×256 | 10 | 16 | 2 vệt chém chéo thành chữ X tại chân+(0,−48): vệt thứ hai trễ 0,05 s, chớp ở f1–2, tan từ f4. Có tia lửa nổ tung và sóng elip dưới chân (r 16→62). |
| fx_tram_kich_tu | 192×192 | 4 | 16 | Vệt vung đao quét khoảng 330° quanh ngực (0,25 s). |
| fx_thiet_bich | 256×256 | 12 (lặp) | 16 | Lưỡi lửa vàng hai bên người, 22 tia sáng phóng lên, vòng sáng dưới chân xoay, mảnh sáng bay lên. Dùng dải vàng `GOLD`, vùng mặt và thân giảm che 70%. |

## lead cho đạn
Mép trước lưỡi liềm ở x=170, tâm ô 128, nên **lead = 42** (`effects.LEAD`). Số này đúng với `FX_CHAIN["c_2"]` đang có trong fx.gd.

## Icon
- Lấy từ `icon/raw_v1.png` (Meshy pro, 9 credit, lưới 3×2), dựng bằng `tools/icons.py` (dùng lại `icon/make_v2.py`).
- c_1 = ô (0,0): đao + 2 vệt lửa xoáy.
- c_2 = ô (1,0), lật ngang: lưỡi liềm lửa lồi sang phải.
- c_3 = ô (2,0): chiến tướng trong hào quang vàng.
- Các ô dự phòng: (0,1) đao + vòng lửa, (1,1) 2 vệt chéo chữ X, (2,1) đao cắm đất + hào quang. Đổi bằng `python tools/icons.py c_3=2,1`.

## Dựng lại
```
cd art/vfx2/chien_v4
uv run -q --python 3.12 --with pillow --with numpy --with scipy python tools/build.py   # 5 fx + preview/chain_c2.gif + contact.png
uv run -q --python 3.12 --with pillow --with numpy --with scipy python tools/icons.py
```
`preview/chain_c2.gif` mô phỏng đúng `FX_CHAIN["c_2"]`: tụ lực, chờ 0,12 s, bay thẳng 260 px (life 0,29 s), phóng 0,6→1, 2 bóng mờ, lùi lead 42, rồi nổ tại chân quái.
