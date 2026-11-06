# Giáp P5 Long Văn + P6 Thiên Tướng — Quân Sư nam / nữ (nhánh P56-muu)

Ngày 2026-11-06. Theo `art/gear/BRIEF_DOT2.md` (+ BRIEF_DOT1, chỉ đạo luồng chính trong `STATUS.md`). Tool copy từ `P34/muu/{nam,nu}`,
cấy tóc / vụn mũ / fg gốc theo `P34/chien/tools/layers34.py` + `P34/cung/tools/{fixcut,fixremnant,post}.py`.

**Credit theo sổ (key 2, `K2:P56-muu`): 114 / 115.** Không ảnh nào phải vẽ lại.
- Phác nano-banana hướng down bản nam: P5 3 + P6 3 = 6.
- Pro bản nam P5 ×3 + P6 ×3 = 54 (ref1 = ảnh rig gốc đúng hướng, ref2 = bản phác).
- Pro bản nữ P5 ×3 + P6 ×3 = 54 (ref1 = rig gốc nữ, ref2 = pro nam down cùng phẩm).

## Giao (bản 1x đã chép vào `client/assets/sprites/`, 36 file)

| File | Nội dung |
|---|---|
| `hero_muu_{nam,nu}_p{5,6}_{down,side,up}.png` | Sheet giáp 768×1152, pivot (64,120), đáy idle y = 119. Không vũ khí. Đầu = mặt + tóc gốc cấy dưới vùng mũ (khớp tóc chung). |
| `helm_muu_p{5,6}_{dir}.png` / `helm_muu_p{5,6}_nu_{dir}.png` | Lớp mũ nam / nữ (nữ gồm búi tóc lộ). |
| `hero_muu_{nam,nu}_p{5,6}_fg_{dir}.png` | Lớp fg (bộ phận đè lên vũ khí), lấy từ sheet render Godot GỐC (trước khi cấy). |

- Không mũ: dùng tóc chung `hair_muu_nam_*` / `hair_muu_nu_*`. Không xuất tóc riêng.
- `sprites_entries.json` (36 mục) để luồng chính gộp. Không đụng `sprites.json`. @2x ở `<giới>/sprites/`.

**Ảnh duyệt:**
- `preview_muu_nam_p4p5p6.png`, `preview_muu_nu_p4p5p6.png`: P4 | P5 | P6, idle#0 + attack#4 × 3 hướng, cầm quạt cùng phẩm (quạt P5/P6 của nhánh P56-weapon), kèm hàng 1x thật.
- `<giới>/preview_p{5,6}_muu_<giới>.png` (6 tư thế × 3 hướng + hàng lớp), `<giới>/preview_overlay_p{5,6}.png`, `<giới>/preview/*.gif`.

## Thiết kế
- **P5 Long Văn:** bào giáp nhẹ sơn mài ĐEN, rồng vàng nổi ở ngực / lưng, đầu rồng vàng trên vai, khoá + đĩa NGỌC; viền lam hệ (cổ, cổ tay, gấu)
  + vạch trắng, đai lụa lam. Mũ sơn mài đen thấp, vành vàng, rồng vàng nhỏ cuộn trên chóp, hạt ngọc trước trán.
- **P6 Thiên Tướng:** giáp thần tướng trắng ngà + vàng (vàng ~½ giáp: ngực + gương tròn, váy vảy vàng), vai **đầu sư tử vàng**, tua đỏ son;
  viền lam hệ + đai lam. Mũ ngà + vàng, **cánh vàng** hai bên, mào phượng. Không áo choàng, không hào quang.
- Prompt: `source/prompts/` (`_p5_outfit.txt`, `_p6_outfit.txt`). Raw + task id: `source/raw/`.

## Cách làm (chạy từ `art/`)
1. `<g>/tools/prep.py <p> down side up` (căn khung). Nữ + nam P5 up: `<g>/tools/fixfeet.py` (ảnh pro chân dài hơn rig: nén đoạn chân 160 px cuối
   để đáy trùng gốc; nữ down P5 221→161, up 203→161; nữ P6 up 185→161; nam P5 up 169→161).
2. **Tone P5 đen tuyền** (`tone.tone_p5`, chỉ đạo AD): giáp + vải áo lam (sat < 0,45) xếp theo độ sáng → #2B2A30 / #4A5A78 / #9AA3AD;
   vải áo bị đẩy về phía tối để áo đọc đen; ngưỡng tự chọn cho ~58 % đen (nữ 66 % vì vải ảnh nữ sáng hơn), #9AA3AD ~1 %.
   Viền hệ (lam, sat ≥ 0,45) → #3A6EA5 / #1F4E5F, tách bạch khỏi giáp đen; trắng, vàng, ngọc, da giữ nguyên.
   Đo ở 1x (không tính tóc): giáp đen / (đen + lam xám) = nam 0,57 / 0,59 / 0,53, nữ ~0,52–0,59 (down/side/up).
   **P6:** không dải thép; chỉ tăng viền lam hệ.
3. `nu/tools/recolor_robe.py p5 side` (0 credit, luồng chính duyệt): ảnh pro nữ P5 side vẽ áo dài + tay áo ngà (down/up áo đen) → 31,3 k px
   vải ngà lớn đổi sang vải lam-xám nguồn trước khi tone (giữ nét trắng mảnh, viền lam). Bản gốc: `nu/work/rgba/muu_nu_p5_side_v1_orig.png`.
4. `<g>/tools/split.py <p> down side up`: tách mũ (thu side 92 %, up 85 %). **Nữ side** (pro vẽ đầu lệch tỉ lệ, prep 0,94): mặt lấy từ ảnh rig gốc
   + lấp lỗ kín trong đầu bằng tóc rig gốc — để tóc chung khớp (lỗ ghép tóc chung side P5 2 084 → 68 px).
5. Spec `<g>/specs/gear_muu.py` + 7 biến thể / phẩm. Nữ side: vùng thân sau tay tô phẳng (P5 đen, P6 ngà) thay inpaint (inpaint loang nâu); khi vung tay (attack/cast/die) thân sau tay là mảng phẳng.
6. `sh gear/P56/muu/build.sh <g> <p>` — Godot có giám sát 300 s; **28/28 + các lượt dựng lại đều Godot, không lượt nào treo**. Chạy tuần tự (`queue.sh`).
7. `gear/P56/muu/tools/layers56.py <g> <p>`: lưu sheet render gốc (`work/orig_sheets`), cấy tóc gốc dưới vùng mũ phủ, nối điểm lẻ, chuyển vụn mũ
   ngoài bóng đầu gốc sang lớp mũ, mũ = hiệu ảnh; in số kiểm. `TIER=<p> <g>/tools/fg.py` (fg từ sheet gốc), `TIER=<p> <g>/tools/preview.py`,
   `tools/compare456.py <g>`, `tools/oldnew.py <g> <p>`.

## Kiểm tra (đo bằng máy; chi tiết `nu/work/layers_*.txt`, STATUS.md)
- 0 màu ngoài §6 ở mọi file giao (1x + @2x); không chạm mép ô (kể cả cánh mũ P6 / rồng chóp P5).
- 0 mảnh rời (alpha > 40) ở giáp+mũ và giáp+tóc chung, mọi bộ / hướng, 1x và @2x.
- Đáy idle y = 119 mọi bộ, mọi hướng. Cao có mũ (down/side/up): nam P5 97/94/90, nam P6 97/92/90, nữ P5 96/91/92, nữ P6 97/92/92; để tóc 96–97.
- IoU Godot/Python thấp nhất 0,9984 (nữ P5 up face) – 0,9997.
- Ghép giáp + tóc chung: lỗ còn (1x, cả sheet) nam P5 4/12/3, nam P6 10/99/7, nữ P5 0/68/13, nữ P6 24/197/0 — ở mép mặt / mép khử răng cưa.
- Ghép giáp + mũ so với bản full: 96–381 px / sheet 1x, ở mép khử răng cưa.
- Cũ/mới (thân y ≥ 70 so sheet P1): nam P5 lệch tâm TB 0,17–0,48, max 0,65 px; nam P6 TB 0,85–1,08, max 2,34 px (vai sư tử rộng hơn).

## Cần AD xem
- **P5 ở 1x đọc đen + vàng nhưng còn ánh lam xám** (#4A5A78 mặt sáng ~40 %, cộng viền lam hệ) — nhất là bản nữ; nếu muốn đen hơn nữa nâng `cuts` trong split.
- **Nữ P5 side** đã đổi màu áo bằng tool (không vẽ lại); mặt nữ side lấy từ rig gốc.
- **Up nữ P6 / up P5:** sau mũ lộ mảng tóc đen (+ tua đỏ P6) đúng ảnh pro; mũ P6 có cánh, hướng up thu 85 % vẫn rộng ~ vai.
- **Side P6 nam:** búi tóc đen của rig nhô trên đỉnh mũ (đúng ảnh pro).
- Sheet giáp không dùng một mình (có điểm tóc cấy lẻ quanh đầu, nằm dưới mũ / tóc).
