# FIX56-cung — tông P5 mới cho Cung Thủ nam / nữ (2026-11-06)

Theo `art/gear/BRIEF_FIX56.md` mục 1. **0 credit**, không gọi Meshy. P6 không đụng.

## Đã làm
1. `P56/cung/tools/tone.py` (`tone_tier` nhánh p5), bản cũ ở `before/tools/tone.py`:
   - Bỏ lam. Bậc tông mới `P5_STEPS`:
     - bóng #2B2A30;
     - mặt sáng #5E6670 (thay #4A5A78);
     - highlight #9AA3AD, 2 %.
   - Khi ép §6, #5E6670 pha với #2B2A30 ra #465054 (sat 0,17), không ra #374C5A như trước.
   - Bậc đen: mũ 0,72, thân 0,68, đủ mọi hướng. Trước đó mũ 0,66, thân up 0,66, thân down/side 0,58.
   - **Lượt 2** (theo lưu ý của luồng chính về mảng xám phẳng): xếp tông theo độ sáng **tương đối**
     (lum − 0,75 × trung bình cục bộ Gauss σ = 18 trong vùng giáp). Mặt sáng chỉ còn là gờ / ánh mảnh trong mảng đen.
   - Điểm lam sót ngoài mặt nạ giáp (hue 185–255°, sat > 0,15, không phải da) → đổi sang xám trung tính cùng độ sáng.
   - Giữ nguyên: vàng, ngọc, viền xanh lá / nâu, da, tóc.
2. Tách lại bằng `split.py`. Mặt nạ mũ / nền trùng 100 % bản cũ.
3. Render tuần tự 14 biến thể P5, 2 lượt, 10–25 s mỗi lượt, không lượt nào treo.
   - Trước `fixcut` phải xoá `work/orig_sheets/*p5*`, vì fixcut giữ sheet gốc cũ nếu file đã có. Bản cũ ở `before/orig_sheets`.
4. `post` → `fixcut` → `fixremnant` → `fixspeck` → `post --nolayers` (`tools/chain.sh`).
5. Chạy `check.py` (LỖI 0) và `fgcheck.py` (TỔNG 1x 0).
6. Chép lại vào `client/assets/sprites/` 18 file 1x P5, giữ nguyên tên:
   - `hero_cung_{nam,nu}_p5_{dir}`;
   - `hero_cung_{nam,nu}_p5_fg_{dir}`;
   - `helm_cung_p5[_nu]_{dir}`.
7. Cập nhật lại ảnh duyệt `P56/cung/preview_*p5*` và `preview_cung_{nam,nu}_p4p5p6.png`.

## Số đo (1x idle#0, vùng giáp + mũ; lam = hue 190–250°, sat > 0,2) — `tools/lam.py`
| | down | side | up |
|---|---|---|---|
| nam TRƯỚC | 6,1 % | 5,0 % | 6,9 % |
| nam SAU | **0,3 %** | **1,0 %** | **0,5 %** |
| nữ TRƯỚC | 5,7 % | 4,6 % | 6,5 % |
| nữ SAU | **0,5 %** | **0,7 %** | **0,7 %** |

- Lam còn lại chủ yếu là #374C5A ở mép pha (đen pha xanh lá / vàng khi thu 1x). Cả 6 bộ đều ≤ 3 %.
- Mảng xám liền lớn nhất trên mũ (`tools/greypatch.py`), số đo TRƯỚC → SAU:
  - nam: down 72 → 28 px, up 127 → 42 px;
  - nữ: down 74 → 31 px.
  - Lõi phẳng (điểm có đủ 4 lân cận cùng xám): nam up 61 → 13; nữ up 80 → 20.
- Nữ up: mảng liền vẫn 92 px nhưng là mạng gờ mảnh, không phải mảng phẳng.
- Tỉ lệ đen / xám ở 1x: đen ≈ 64–73 %, xám (gồm #465054 pha) ≈ 27–37 %.

## Ảnh
- `before_after_p5tone_cung_{nam,nu}.png`: cột TRƯỚC | SAU; idle#0 + attack#4 × 3 hướng; 1x thật + phóng 3x; nền cỏ.
- Nguồn hi-res đã chỉnh tông, cho nhánh icon:
  - giáp + mũ: `/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gear/P56/cung/work/rgba/cung_nam_p5_down_full.png`, `/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gear/P56/cung/work/rgba/cung_nu_p5_down_full.png`;
  - chỉ mũ: `..._down_helmonly.png`.

## Tồn
- Hướng side: viền mũ vẫn lộ tóc gốc như trước (PA-A), không đổi.
- Nữ up: có vụn lông tên xanh cạnh đầu, có từ đợt 2, không thuộc phạm vi việc tông.
- Lượt đầu, chuỗi post nữ bị chạy trùng 2 lần, do vòng chờ của tôi tự khớp `pgrep`. Đã chạy lại 1 lần sạch sau render lượt 2. Kết quả cuối đã kiểm.
