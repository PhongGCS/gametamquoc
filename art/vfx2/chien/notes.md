# VFX v2: chien (Hỏa Long)

Có 4 ảnh gốc Meshy (`source/`), tốn 30 credit. Toàn bộ chuyển động dựng bằng script Python (`tools/`).

## Ảnh gốc
| file | model | dùng cho |
|---|---|---|
| `dragon_h.png` | pro | rồng lửa nằm ngang. `prep.py` duỗi thẳng sống lưng thành `cut_dragon.png`, `lib.Dragon` uốn lại theo đường cong bất kỳ (KD-tree chiếu điểm lên đường) |
| `meteor.png` | pro | thiên thạch (Meshy trả nền trắng; đã tách nền bằng flood-fill), ra `cut_meteor.png` |
| `impact.png` | nano | chớp nổ hình sao (lấy nửa trên rồi lật đối xứng để bỏ đĩa đất), ra `cut_burst.png` |
| `dragon_coil.png` | pro | không dùng (rồng uốn từ `dragon_h` đẹp và linh hoạt hơn) |

## Chiêu
| file | ô | frame | fps | thời lượng | neo / blend | nội dung |
|---|---|---|---|---|---|---|
| `fx_hoanh_tao` | 384×384 | 12 | 16 | 0,75 s | chân / thường | 3 rồng lửa xoắn ốc từ chân bung ra, vòng lửa r=120 (tròn thật), tàn lửa; rồng tan thành tàn lửa |
| `fx_dot_kich` | 640×256 | 10 | 16 | 0,625 s | thân mục tiêu, hướng +x / ADD | rồng lao từ trái, miệng ngoạm đúng tâm ô ở f3, chớp và nổ sao + tia lửa phía trước, thân tan từ đuôi |
| `fx_thiet_bich` | 256×256 | 12 | 12 | lặp 1 s | thân, bám người / ADD | vòng lửa elip dưới chân (chân ở y=176), lưỡi lửa, tàn lửa bốc; 2 rồng nhỏ quay nửa vòng mỗi chu kỳ nên lặp liền; nửa sau mờ hơn |
| `fx_ba_vuong` | 576×576 | 14 | 14 | 1,0 s | chân / thường | vòng r=180, 7 thiên thạch rơi chéo trên-trái xuống, chạm đất lệch nhau f3–f7, mỗi cú có nổ sao, cột lửa, đá vụn, vết cháy + khe nứt nguội dần |

`fx_slash`: KHÔNG làm. `fx_slash` dùng chung với `mon_atk` (đòn đánh của quái); đổi sang lửa thì mọi quái đều chém ra lửa.

## Màu
- Dải lửa 12 bậc: `5E1A0C 8A2412 B8321A D84A1E F0621F FF7A2A FF9838 FFB547 FFD066 FFE38F FFF1B0 FFFBE8`.
- Hiệu ứng blend thường được thêm 5 bậc nâu đá/đất cháy: `24150E 3F2618 5E3B26 7E5435 9C6E48`.
- Không có điểm ảnh ngả tím (B > G+20): 0/4 file.

## Kiểm tra
Xem `preview/checks.json`.
- Mép ô alpha = 0.
- Alpha trung bình lớn nhất: dot_kich 0,12 · hoanh_tao 0,19 · thiet_bich 0,10 · ba_vuong 0,12.
- thiet_bich lặp liền: chênh frame cuối→đầu 0,047, bằng chênh giữa 2 frame liền nhau.

## Dựng lại
```
cd art/vfx2/chien
uv run -q --python 3.12 --with pillow --with numpy --with scipy python tools/prep.py
uv run -q --python 3.12 --with pillow --with numpy --with scipy python tools/build.py [fx_tên ...]
cp sprites/fx_{hoanh_tao,dot_kich,thiet_bich,ba_vuong}.png ../../../client/assets/sprites/
```
