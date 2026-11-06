# FIX56 — hệ chien (nhánh FIX-chien), 2026-11-06

Theo `art/gear/BRIEF_FIX56.md`. Sửa tại chỗ các job `art/gear/P56/chien/{nam,nu}_p{5,6}/`; bản cũ (client 1x, sprites, work/rgba, godot work, spec, tone56, nguồn side cũ) ở `before/`.

**Credit (sổ, key 2, `K2:FIX-chien`): 27 / 32** — 3 lượt pro × 9.
- side nam P5 v4 (9): ĐẠT, dùng.
- side nam P6 v4 (9): giữ góc nhưng mào y như v3 (thiết kế không đổi) → làm lại.
- side nam P6 v5 (9): mào lửa đúng kiểu down nhưng vẽ CHÍNH DIỆN → **TỒN**, nam P6 giữ side v3.
- Prompt: `prompts/chien_nam_p{5,6}_side_v4.txt`, `..._p6_side_v5.txt`; ảnh: `P56/chien/source/raw/chien_nam_p{5,6}_side_v{4,5}.png`.
- Ref: 1 = rig side gốc, 2 = side v3 (khoá góc + khung), 3 = down đã chốt (thiết kế).

## A. Tông P5 đen trung tính (nam + nữ)
- `P56/chien/tools/tone56.py`:
  - Bậc thang P5 bỏ #4A5A78: đen #2B2A30 ~70% → #5E6670 → #6E6A62 → highlight #8C8579 / #9AA3AD (≈1%).
  - Bắt cả lam bão hoà cao / sáng (sat < 0,85, lum < 200); lam rất tối → #2B2A30.
- Vùng MŨ (trên đường cổ), theo yêu cầu luồng chính sau lượt đầu:
  - Xếp hạng theo độ sáng TƯƠNG ĐỐI `lum − 0,75 × TB cục bộ (σ18, chỉ trên điểm giáp mũ)`.
  - Dùng bậc thang riêng `HELM_BLACK` (đen ~80%). Mặt sáng chỉ còn gờ / ánh mảnh, vòm mũ hết mảng xám rời.
- % lam ở 1x idle#0 (hue 190–250°, sat > 0,2; tính trên mọi điểm đục giáp+mũ), đo bằng `tools/lam.py`:

| bộ | down | side | up |
|---|---|---|---|
| nam P5 trước | 5,0 | 6,6 | 11,9 |
| nam P5 sau | 0,3 | 0,6 | 0,2 |
| nữ P5 trước | 4,6 | 5,1 | 5,5 |
| nữ P5 sau | 0,1 | 0,1 | 0,3 |

- Ảnh nguồn hi-res đã chỉnh tông (cho nhánh icon):
  - `P56/chien/nam_p5/work/rgba/chien_nam_p5_{down,side,up}_full.png` (có mũ), `_face.png` (không mũ);
  - nữ: `P56/chien/nu_p5/work/rgba/chien_nu_p5_*`.
- **P5 lượt sửa mũ:** nữ P5 render bằng Python (`tools/py_render.sh`: `rig/run_py.sh` → frames_py), vì AD yêu cầu tăng tốc. Khung / đa giác y nguyên; các lượt Godot trước IoU G/P ≥ 0,998. Nam P5 lượt này vẫn Godot (đã chạy dở).
- Nữ P5 side: ghép giáp + tóc chung còn 1 điểm lẻ. `tools/bridge1.py` thêm 1 điểm viền (như đợt 2 làm tay).

## B. Side nam vẽ lại
- **P5 → v4:** nghiêng phải đúng góc / khung v3 (IoU thân 0,981 như v3). Rồng vàng nằm ở NGỰC như down; vai thành giáp trơn viền vàng (bỏ rồng vai). Đã prep / tone / split / render lại.
- **P6: TỒN.** v4 không đổi mào; v5 ra chính diện; đã hết 2 lần. Giữ side v3 (mào lửa cong ra trước, khác down).
  - Hướng xử lý nếu cấp thêm credit: thử 1 ref = rig side + ref 2 = side v3, KHÔNG đưa down, tả mào bằng chữ.

## C. Thân sau tay hướng side P6 (0 credit, nam + nữ)
- `tools/rig_build_tex.py` bọc `cut_parts` của `art/rig/rig_build.py`; không sửa file dùng chung. Gọi qua `run_py_tex.sh` / `run_job_tex.sh` / `chain_tex.sh`.
- Fill có khoá `texture` (spec job-local `gear_common.py`: `SIDE_TEX`) không còn tô phẳng #B7AFA0. Vùng tô gồm:
  - dây lưng nâu và viền vàng / gấu nối ngang từ lưng (họ màu theo hàng, lọc mốt 13 hàng);
  - nền ngà bóng;
  - vân mây vàng đóng dấu, lấy mẫu từ ngực ảnh nam P6 side (khung 505,645–562,692), chỉ đóng khi lọt trọn.
- Giống hệt ở mọi biến thể (face / full / hair / mask), nên lớp mũ / tóc hiệu ảnh không đổi.
- Ảnh: `before_after_p6_backarm.png` (nam trên, nữ dưới; side attack#2, attack#4, cast#3).

## Số đo §10 (bản giao 1x + @2x)
- Cao có mũ (down/side/up): nam P5 97/95/92, nữ P5 96/94/95, nam P6 98/95/92, nữ P6 96/96/93. IoU G/P ≥ 0,9984 (nữ P5 Python = 1,0). Lệch tâm cũ/mới TB ≤ 0,46 px, max ≤ 2,34 (die).
- 0 màu ngoài §6; không chạm mép; giáp+mũ & giáp+tóc 0 mảnh rời; đáy idle 119 mọi bộ / hướng.
- Chỉ mask side die#5 chạm mép dưới, do đao (không giao, như cũ).
- Chi tiết: `P56/chien/work/{layers,preview,rig}_<bộ>.*` và STATUS.

## Ảnh
`before_after_p5tone_chien_{nam,nu}.png`, `before_after_side_chien_nam_p5.png`, `before_after_side_chien_nam_p6.png` (TỒN, ảnh nguồn: v3 đang dùng | v4 | v5 chính diện | down chốt), `before_after_p6_backarm.png`.
