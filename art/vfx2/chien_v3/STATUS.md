# STATUS: chien_v3 (Hỏa Long Xuất Hải, đánh xa)

## Sửa v3b: người dùng chê "rồng mập quá"
- Đổi sang ảnh gốc mới `dragon_long.png` (nano-banana, 3 credit): rồng Trung Hoa thân dài uốn chữ S, thân thuôn dần về đuôi, chân nhỏ sát thân, đầu to há miệng, đuôi lửa.
- Tỉ lệ dài : dày khoảng 9 : 1.
- Đạn: k = 0,28; mõm ở x≈348; đuôi kéo về sát mép trái ô; sóng chạy dọc thân (biên độ 10 px, λ 200).
- Ảnh nổ (rồng bổ xuống ở f0–2) cũng dùng rồng mới. Ảnh tụ lực giữ nguyên.
- Không dùng 1 ảnh pro như gợi ý vì 36 + 9 = 45 sẽ vượt ngân sách 40; dùng nano thay.

Đã chép 1x vào `client/assets/sprites/`. Đây là 3 file mới, không ghi đè file nào nên không cần `old/`. `fx_dot_kich` giữ nguyên.

## Việc cần lập trình / luồng chính
1. Gộp `sprites_entries.json` vào `sprites.json`: bay 512×224 ×8 @16 · no 448×448 ×12 @16 · tu 192×192 ×6 @16.
2. `fx.gd` hiện tại (HEAD) chưa có `FX_CHAIN` / `arcproj`. Cần nối chuỗi c_2 theo đúng BRIEF_V3:
   - tụ lực `fx_hoa_long_tu` ở thân;
   - `charge_t` 0,2 s;
   - rồi đạn `fx_hoa_long_bay`, vẽ hướng +x, tâm ô = cổ rồng;
   - rồi nổ `fx_hoa_long_no` ở chân.
3. Đạn: tâm ô là cổ, mõm ở x+92 so với tâm. Lúc tâm tới ngực quái thì mõm đã vượt quái khoảng 90 px. Nên cho nổ sớm hơn một chút, hoặc lấy đích bay = mục tiêu − 90 px theo hướng bay.
4. Khoảng 0,2 s đầu đạn chồng lên hero (rồng dài 340 px, đuôi nằm sau tâm). Nếu muốn rồng "phóng ra" gọn hơn, có thể cho alpha đạn tăng từ 0 trong 10% đầu.

## Chưa ưng
- Chân rồng không cử động. Chỉ thân uốn sóng, lửa lay động và đầu nhấp nhô nhẹ.
- Lúc nổ f0, rồng hiện lại phía trên-trái điểm đích (bổ xuống), nên hơi "nhảy" so với vị trí đạn ở frame cuối.
- Quả cầu chớp f1–f3 sáng trắng khá đặc, che kín quái khoảng 0,2 s (cố ý cho cú đánh nặng). Muốn nhẹ hơn thì giảm `splat ... 2.4` ở `i == 1`.

| file | ô | frame | fps | credit |
|---|---|---|---|---|
| fx_hoa_long_bay | 512×224 | 8 (lặp) | 16 | (chung) |
| fx_hoa_long_no | 448×448 | 12 | 16 | (chung) |
| fx_hoa_long_tu | 192×192 | 6 | 16 | (chung) |
| tổng Meshy (K2:skill_v3-chien) | | | | 39 / 40 (4 pro + 1 nano) |

Kiểm tra (`preview/checks.json`):
- mép ô alpha = 0;
- không có màu ngả tím;
- alpha trung bình lớn nhất: bay 0,15 · no 0,15 · tu 0,08;
- bay lặp liền (chênh frame cuối→đầu 0,027, bằng chênh giữa 2 frame liền nhau).

XONG
