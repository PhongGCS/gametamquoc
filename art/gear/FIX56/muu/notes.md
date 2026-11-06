# FIX56 muu — tông P5 Long Văn đen trung tính (nam + nữ), 2026-11-06

0 credit (không gọi Meshy). Theo `art/gear/BRIEF_FIX56.md` mục 1. Sửa tại chỗ job `art/gear/P56/muu/{nam,nu}`; bản cũ ở `before/`
(client 18 file 1x, `<g>/sprites` @1x+@2x, `<g>/rgba` full/face/hair/helmonly, `<g>/orig_sheets`, tone.py + split.py cũ).

## Đã làm
1. `P56/muu/{nam,nu}/tools/tone.py` — `tone_p5` viết lại (P6 không đổi):
   - giáp sơn mài (sat < 0,25) → #2B2A30 / #5E6670 / #9AA3AD; vải áo (sat 0,25–0,45) → #2B2A30 / #6E6A62 / #8C8579;
     cắt 68 % đen / 29 % mặt sáng / 3 % highlight (`cuts=(0.68, 0.97)`, cả nam + nữ — bỏ cuts riêng 0,66 của nữ trong `nu/tools/split.py`).
   - xếp theo độ sáng TƯƠNG ĐỐI: `lum − 0,75 × trung bình cục bộ (Gauss σ 18 px trên vùng giáp)` → mặt sáng là gờ / ánh trong từng mảng.
     (Lượt 1 dùng lum tuyệt đối: cả mảng sáng — vòm mũ nữ, tay áo nam side, vạt sau up — thành xám phẳng, đọc XÁM → bỏ.)
   - viền hệ (lam sat ≥ 0,45: cổ, cổ tay, gấu / viền vạt, đai) → CHỈ #3A6EA5 (bỏ #1F4E5F); lam rất tối (lum ≤ 60) → #2B2A30.
   - không còn #4A5A78 / #374C5A / #1F4E5F trong ảnh nguồn; vàng, ngọc, da, trắng, tóc giữ nguyên.
2. `split.py p5 down side up` lại (cùng thu mũ, mặt nữ side từ rig gốc như đợt 2) → render Godot tuần tự nam → nu, 7/7 biến thể mỗi giới,
   không treo (2 lượt; lượt 2 là bản giao) → `tools/layers56.py` (lưu sheet gốc trước cấy) → `fg.py` (fg từ sheet GỐC) → `preview.py`.
3. Chép 18 file 1x vào `client/assets/sprites/` (tên giữ nguyên): `hero_muu_{nam,nu}_p5_{down,side,up}`, `..._fg_*`, `helm_muu_p5_*`, `helm_muu_p5_nu_*`.

## Kiểm §10 (layers_{nam,nu}_p5.txt)
- 0 màu ngoài §6 (sheet, mũ, fg; 1x + @2x); không chạm mép ô; 0 mảnh rời giáp+mũ và giáp+tóc chung (1x + @2x).
- Đáy idle y = 119 cả 3 hướng × 2 giới; cao có mũ nam 97/94/90, nữ 96/91/92 (như đợt 2); IoU Godot/Python ≥ 0,9984.
- Lỗ ghép tóc chung 1x như đợt 2: nam 4/12/3, nữ 0/68/13.

## % lam ở 1x idle#0 (vùng giáp + mũ, trừ viền ngoài #2A1A12) — `tools/bluepct.py`
"lam" = hue 190–250°, sat > 0,2. Viền hệ: (a) nghiêm = chỉ trừ điểm họ #3A6EA5; (b) ngoài viền = trừ thêm vùng viền lấy từ frame Godot 4x
(điểm #3A6EA5 gộp 4×4 + nới 1 px) — viền lam ở 4x chỉ ~2–4 px nên thu về 1x phần lớn hoà với đen thành #4A5A78 / #374C5A ngay trên viền.

| | down | side | up |
|---|---|---|---|
| nam TRƯỚC (nghiêm) | 11,7 % | 12,7 % | 20,8 % |
| nam SAU nghiêm / ngoài viền | 3,5 / **0,6** % | 4,6 / **0,4** % | 5,4 / **0,4** % |
| nữ TRƯỚC (nghiêm) | 13,1 % | 11,0 % | 16,0 % |
| nữ SAU nghiêm / ngoài viền | 4,2 / **0,5** % | 3,0 / **0,2** % | 4,2 / **0,2** % |

#4A5A78 trên giáp+mũ 1x: nam 11,5/11,8/20,1 → 3,5/4,2/5,3 %; nữ 12,4/10,5/15,4 → 4,1/3,0/4,0 % — toàn bộ phần còn lại nằm trên dải viền hệ
(ảnh soi: chỉ cổ tay, gấu, cổ áo, đai). Mục tiêu ≤ 3 % (không tính viền hệ) ĐẠT; tính nghiêm (cả mép viền) còn 3–5,4 %.

## Ảnh
- `before_after_p5tone_muu_{nam,nu}.png`: TRƯỚC | SAU, mỗi hướng 1x thật (idle#0 + walk#2) + phóng 3x, nền cỏ, kèm số đo.
- Nguồn hi-res đã chỉnh tông (896×1200, giáp + mũ + mặt, cho nhánh icon): `/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gear/P56/muu/nam/work/rgba/muu_nam_p5_down_full.png`,
  `/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gear/P56/muu/nu/work/rgba/muu_nu_p5_down_full.png` (mũ riêng: `..._down_helmonly.png`; side/up cùng chỗ).

## Tồn / AD xem
- Viền lam hệ mảnh nên ở 1x phần lớn đọc là #4A5A78 (không phải #3A6EA5) — là mép khử răng cưa của viền, không phải mảng giáp.
- Mặt sáng #6E6A62 ở vạt áo sau (up) và tay áo side vẫn thành mảng xám nhỏ ở 1x; nếu muốn đen hơn nữa: tăng `cuts[0]` (0,68 → 0,75) — cần render lại.
- P6 không đụng. Sheet / sprites_entries.json không đổi tên → không cần gộp lại sprites.json.
