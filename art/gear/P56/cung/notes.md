# Giáp P5 Long Văn + P6 Thiên Tướng — Cung Thủ (Thần Xạ) nam / nữ (nhánh P56-cung)

Ngày 2026-11-06. Theo `art/gear/BRIEF_DOT2.md` (+ BRIEF_DOT1), quy trình mẫu `art/gear/P34/cung/`.
**Credit theo sổ (key 2, `K2:P56-cung`): 114 / 115.** Không làm lại ảnh nào.
- Phác nano-banana down bản nam: P5 3 + P6 3 = 6.
- Pro bản nam: P5 ×3 + P6 ×3 = 54. ref1 = ảnh rig gốc đúng hướng, ref2 = bản phác.
- Pro bản nữ: P5 ×3 + P6 ×3 = 54, không phác. ref2 = ảnh pro down bản nam cùng phẩm. Riêng side có thêm ref3 = `P34/cung/source/raw/cung_nu_p4_side_v2.png` và dòng STRICT SIDE PROFILE, vì P4 side nữ từng hỏng.
- Side bản nam đã soi lại theo cảnh báo của nhánh chien. Đầu nghiêng đúng như rig. IoU thân sau prep: P5 0,969, P6 0,951. Không vẽ lại.

## Giao (bản 1x đã chép vào `client/assets/sprites/`, 36 file)

| File | Nội dung |
|---|---|
| `hero_cung_{nam,nu}_p{5,6}_{down,side,up}.png` | Sheet giáp. Lưới 768×1152, pivot (64,120), đáy idle y = 119, không vũ khí. Đầu cắt giống sheet P1 (mặt + tóc gáy / tai / mép tóc gốc, cấy bằng `fixcut`). Ống tên thuộc sheet giáp. |
| `helm_cung_p{5,6}_{dir}.png` / `helm_cung_p{5,6}_nu_{dir}.png` | Lớp mũ bản nam / bản nữ. |
| `hero_cung_{nam,nu}_p{5,6}_fg_{dir}.png` | Lớp fg: bộ phận đè lên cung. Lấy từ sheet render gốc (`work/orig_sheets`, trước khi cấy tóc). |

- **Không mũ:** dùng lớp tóc chung `hair_cung_nam_*` / `hair_cung_nu_*`. Không xuất tóc riêng theo giáp.
- **Không áo choàng, không hào quang.**
- Mục `sprites.json` (36 mục) nằm trong `sprites_entries.json`, để luồng chính gộp.

**Ảnh duyệt:**
- `preview_cung_{nam,nu}_p4p5p6.png`: idle#0 và attack#4 × 3 hướng, cột P4 | P5 | P6, cầm cung cùng phẩm, nền cỏ. Mỗi ô có bản 1x thật và bản phóng 3x.
- `preview_cung_{nam,nu}_p{5,6}.png`: 6 tư thế × 3 hướng, kèm hàng các lớp.
- `preview_overlay_*.png`.
- `preview/*.gif`.

## Thiết kế
- **P5 Long Văn:**
  - Giáp lá sơn mài đen tuyền. Rồng vàng nổi ở ngực, đầu rồng vàng trên vai.
  - Viền vàng kim. Khoá ngọc bích ở cổ, dây vai và đai.
  - Áo trong xanh lá và dây buộc xanh lá (màu hệ).
  - Mũ đen viền vàng, 2 sừng vàng, tua xanh lá.
- **P6 Thiên Tướng:**
  - Giáp ngà #EFE8D8 + vàng. Gương mặt trời vàng ở ngực.
  - Vai là 2 đầu sư tử vàng. Đai và tua đỏ son.
  - Áo trong xanh lá, mép xanh lá (màu hệ).
  - Mũ thần tướng ngà-vàng, đá đỏ, đôi cánh lông trắng-vàng.
- Prompt: `source/prompts/` (sinh bằng `tools/make_prompts.py`). Raw + task id: `source/raw/`.

## Cách làm (khác P34)
1. **`tools/tone.py` → `tone_tier`:**
   - **P5 (AD: ĐEN TUYỀN):**
     - Điểm giáp (lam-xám / xám trung tính; không phải da, vàng hay xanh lá) được xếp hạng theo độ sáng đã làm mượt (lọc 11 px), rồi gán theo bậc:
       - 58 % tối nhất → #2B2A30;
       - tới 97 % → #4A5A78 (mặt sáng bản giáp);
       - 3 % sáng nhất → #9AA3AD.
     - Xếp hạng **riêng** vùng mũ (y < 560) và vùng thân, để mũ cũng ~58 % đen.
     - Bản đầu chỉ xếp hạng chung: mũ ở 1x đen ~35 %, đọc thành lam. Đã sửa và render lại.
     - **QUYẾT AD-1 (lượt 3):** bậc đen 0,58 → **0,66** cho vùng MŨ (cả 3 hướng) và thân hướng UP; thân down/side giữ 0,58.
       Đã tách lại + render lại 14 biến thể P5, kiểm lại, chép lại 1x.
   - **P6:** điểm ít bão hoà, sáng → dải ngà (#8C8579 → #F5F0E6).
2. **`tools/split.py`:**
   - Tách mũ trên ảnh **trước khi** chỉnh tông. Lý do: mũ P5 ép đen sẽ lẫn với tóc và nét viền.
   - Loại vàng kim khỏi dải màu da (g − b < 65; vành vàng dính mép mặt thì trả về mũ).
   - Bỏ mảnh mũ sót trong bao mũ, mảnh trôi trên đường cắt và nét vàng / xanh / lam còn trong vùng đầu.
   - Bản nữ: bím buộc cao mọc từ đỉnh mũ, nằm ngoài bóng đầu gốc trên đường cắt → chuyển sang lớp mũ (nữ P6 down / side).
     - Nếu để lại ở sheet giáp, khi để tóc sẽ thành bím thứ hai lơ lửng.
3. **Spec:** `specs/p56_common.py`. Bản `bow` cầm `gear/P56/weapon/work/rgba/weapon_cung_p{5,6}.png`.
4. **`tools/build_all.sh`:** render TUẦN TỰ 28 biến thể bằng Godot (riêng `godot/`). Mỗi lượt 10–20 s, không lượt nào treo. P5 render 3 lần (lần 2 sửa tone mũ, lần 3 theo QUYẾT AD-1).
5. `post.py` → `fixcut.py` → `fixremnant.py` → **`fixspeck.py` (mới)** → `post.py --nolayers`.
   - `fixspeck` chuyển vụn ≤ 40 px (1x) của tổ hợp giáp + tóc chung sang lớp mũ: nữ P6 side 18 px.
   - Nam P6 down: nối tay 2 px ở hàng ride (dưới mũ). Giáp + mũ không đổi.
6. `check.py`, `fgcheck.py`. Thêm `p456.py`: ảnh duyệt P4 | P5 | P6.

## Kiểm tra (đo bằng máy)
- **Màu:** 0 màu ngoài §6 ở 72 file (36 file 1x + 36 file @2x).
- **Mép ô:** không file giao nào chạm mép.
- **Mảnh rời:** 0 frame có mảnh rời khi ghép giáp + mũ và khi ghép giáp + tóc chung, ở mọi bộ / hướng, cả 1x và @2x (`check.py`: LỖI 0).
- **Đáy và chiều cao:**
  - Đáy idle y = 119 ở mọi bộ.
  - Cao idle#0 có mũ: nam 91–98 px; nữ 96–104 px (P5 down và P6 down đều 104).
  - Cao khi để tóc: 96 px.
- **IoU Godot / Python:** min 0,9987 (nữ P5 down), các bộ khác ≥ 0,9988.
- **fg:** 0 px mang điểm cấy, ở mọi bộ (`fgcheck.py`).
- **Cũ / mới:** bản cầm cung so với sheet cũ, phần thân. Lệch tâm TB 1,2–1,9 px, max 1,8–3,6 px. Phần max cao do cung P5/P6 khác hình cung cũ, giống P34.
- **Màu P5 ở 1x (sau QUYẾT AD-1, số điểm #2B2A30 / #4A5A78 ở idle#0):** mũ nam down 166/76, side 86/34, up 185/105;
  mũ nữ down 178/71, side 71/46, up 290/133; thân up nam 192/46, nữ 167/32 (trước: mũ nam down 140/97).

## Cần AD để ý
- **P5 ở 1x:** đã áp QUYẾT AD-1 (mũ + thân up bậc đen 0,66). Vòm mũ vẫn giữ 1 dải #4A5A78 làm mặt sáng, đúng §P5 (lam chỉ ở mặt sáng).
- **Tóc gốc lộ dưới mũ** như P34 (PA-A): up lộ tai / gáy. Side nữ lộ tóc gáy, giáp + mũ lệch bản full ~4 200 px.
- **Nữ P6:** bím buộc cao (mọc từ mũ) là một phần của lớp mũ. Khi để tóc thì dùng bím gốc của tóc chung.
- **Nữ:** mũ down cao 104 px (sừng P5 / cánh P6). Không chạm mép.

## FIX56 (2026-11-06): tông P5 mới
Tông P5 đã đổi sang đen trung tính: bỏ #4A5A78, mặt sáng #5E6670, xếp tông theo độ sáng tương đối. Chi tiết và số đo ở `art/gear/FIX56/cung/notes.md`. Số đo màu P5 ở mục Kiểm tra phía trên là của bản cũ.
