# Nhánh FIX-icon — sửa icon sau đợt 2 (2026-11-06)

Bản cũ của mọi icon bị thay: `before/` (chép từ client trước khi sửa). Ra: `out/` (1x, kèm @2x với găng/giáp/mũ). Đã chép 1x vào `client/assets/sprites/`, tên giữ nguyên nên `sprites.json` không đổi.
Kiểm §10 (`tools/ba.py`): 0 màu ngoài §6, không chạm mép, không đốm rời < 12 px, cỡ 64×64.
**Credit (key 2, `K2:FIX-icon`): 9/18**, 1 tờ nano-banana-pro, đạt ngay lần 1.

## 1. Đai lưng P1–P6, 18 icon (`tools/belt_bold.py`, 0 credit)
Làm trên bản 1x đã ép §6, nên không sinh màu mới.
- **Thân dày thêm 1 px:** mỗi cột chèn 1 px, bằng cách nhân đôi px ở giữa đoạn đục dưới cùng của cột.
  - Với đai vòng P1, đoạn đó là thân trước của vòng đai.
  - Điểm chèn được làm mượt (trung vị 9 cột), để chạy theo cung đai P5/P6.
  - Khoá và dải màu hệ chỉ giãn dọc, không đổi.
- **Viền ngoài:** vòng px biên (8 lân cận) đổi thành #2A1A12 liền. Thêm 1 px viền ra ngoài theo chiều dọc, nên mép trên/dưới dày 2 px.
- **Cỡ:** cao +3 px (P2–P6 22–25 → 25–28 px), cạnh dài vẫn 58 px.
- **Ảnh duyệt:** `before_after_belt.png`.
- Chưa đổi: đai P5 vẫn ánh lam #4A5A78/#374C5A như lúc giao đợt 2 (giày P5 cũng vậy). Nếu muốn theo tông "đen trung tính" mới thì cần thêm 1 bước đổi màu (0 credit).

## 2. Bao tay P5/P6 thành ĐÔI, 6 icon (`tools/make_glove.py`)
- **Tờ:** `raw/glove_pair_v1.png`, nano-banana-pro 4:3, lưới 3×2. Hàng 0 là P5, hàng 1 là P6; cột theo thứ tự chien, muu, cung.
  - Prompt: `prompts/glove_pair.txt`.
  - Ref 1 `ref/glove_layout.png`: găng đôi P4 3×2, chỉ để lấy bố cục đôi.
  - Ref 2 `ref/glove_design.png`: găng P5 cũ (đã đưa ánh lam về xám trung tính) và găng P6 cũ, để lấy thiết kế. Ref do `tools/mkref_glove.py` dựng.
- **AI vẽ đúng:**
  - P5: đen trung tính, viền vàng, rồng vàng nổi trên mu bàn tay, hàng ngọc ở khớp ngón.
  - P6: ngà, chỉ vàng, đầu hổ, nút son.
  - Cổ găng đã có màu hệ đỏ / lam / lục, nên không phải tô hậu kỳ.
- **Hậu kỳ** (dùng lại hàm của make_p56):
  - P5 dùng `neutral`: mặt đen/xám ít bão hoà về trung tính, giữ vàng, ngọc và dải lam cổ găng muu.
  - P6 dùng `ivory`.
- **Lam trên găng P5** (tỉ lệ px hue 190–250°, sat > 0,2):
  - chien: 17,3 % → 0,1 %
  - cung: 18,8 % → 0,3 %
  - muu: 27,2 % → 7,2 % (phần còn lại là cổ găng màu hệ lam)
- **Ảnh duyệt:** `before_after_glove_p56.png`.

## 3. Giáp / mũ P5–P6, 12 icon (`tools/cut_toned.py <phẩm>`, 0 credit)
- **Cách cắt:** dùng nguyên hàm và toạ độ của `P56/icon/tools/cut_armor.py`. Mặt nạ vật thể và da lấy từ ảnh pro gốc, nên dáng cắt không đổi. Riêng MÀU lấy từ ảnh nguồn đã chỉnh tông: `<job>/work/rgba/<hệ>_nam_p<n>_down_full.png` (giáp + mũ, sau tone, khung rig).
  - Nếu khung lệch ảnh pro, tool tự tìm phép co + dời (khớp IoU mặt nạ):
    - chien P6: co 0,971, IoU 0,945
    - cung P6: co 0,997, IoU 0,986
    - muu: trùng khung
  - P5 bỏ bước `darken` cũ vì tone đã đúng.
- **Kiểm màu** (`tools/histcmp.py <phẩm>`): so icon với sprite 1x cùng bộ (`hero_<hệ>_nam_p<n>_down`, `helm_<hệ>_p<n>_down`). Khớp% là phần px icon có màu chiếm ≥ 0,3 % sprite; L1 là khoảng cách giữa 2 histogram màu.
  - P6, trước → sau:

    | bộ | giáp: khớp % | giáp: L1 | mũ: khớp % | mũ: L1 |
    |---|---|---|---|---|
    | chien | 90 → 92 | 0,65 → 0,46 | 83 → 94 | 0,56 → 0,39 |
    | cung | 87 → 90 | 0,53 → 0,43 | 82 → 93 | 0,70 → 0,40 |
    | muu | 94 = 94 | — | 94 = 94 | — |

    muu không đổi vì tone P6 của muu chỉ tăng nhẹ viền lam.
  - P5: xem STATUS (cắt sau khi nhánh giáp ghi `TONE P5 XONG <hệ>`).
- **Ảnh duyệt:** `before_after_armor_helmet_p56.png`.

## Chạy lại (từ `art/`)
```
uv run --python 3.12 --with pillow --with numpy --with scipy python gear/FIX56/icon/tools/belt_bold.py
uv run --python 3.12 --with pillow --with numpy --with scipy python gear/FIX56/icon/tools/make_glove.py
uv run --python 3.12 --with pillow --with numpy --with scipy python gear/FIX56/icon/tools/cut_toned.py 6   # rồi 5
uv run --python 3.12 --with pillow --with numpy --with scipy python gear/FIX56/icon/tools/ba.py belt|glove|armor
uv run --python 3.12 --with pillow --with numpy python gear/FIX56/icon/tools/histcmp.py 5|6
```
Chép vào client: `cp gear/FIX56/icon/out/<tên>.png ../client/assets/sprites/` (chỉ bản 1x).
