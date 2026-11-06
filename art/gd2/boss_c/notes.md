# GĐ2 đợt C: nhánh boss_c (2026-11-06)

## Vùng 6: `boss_tao_thao` (Tào Tháo ở Xích Bích, cấp 150)
Quy ước giống `boss_vien_thieu` (`art/gd2/boss_b/notes.md`): ô 256, sheet 2048×1536 (8×6), BOSS_ROWS
(idle 4 · walk 6 · attack 6 · hurt 2 · die 6 · skill 8), pivot (128, 248), đáy chân y = 247.

### File giao
- Client 1x: `client/assets/sprites/boss_tao_thao_{down,up,side}.png` (tên mới, không đè file nào).
- Trong nhánh: `sprites/` (+ `@2x`, 18 GIF trong `sprites/preview/`), `preview_boss_tao_thao.png` (+ `_50pct`; hàng down có hero P1 và `npc_tao_thao`),
  `sprites_entries.json` (3 mục, `cell` [256,256], `pivot` [128,248], `rows` BOSS_ROWS).

### Thiết kế: khớp `npc_tao_thao_down`
Ảnh NPC (`art/gd2/npc/source/raw/npc_tao_thao_v1.png`, chép vào `source/ref/`) dùng làm ref thiết kế cho down pro:
- Giữ từ NPC: mặt mắt hẹp cười nhếch, ria mảnh, chòm râu nhọn đen, mũ quan đen nhỏ có trâm, áo đỏ son #B8322A viền đen, ủng đen.
- Thêm cho bản boss: giáp tướng đen sơn mài #2B2A30 viền vàng #D4A537 (giáp vai to, giáp ngực lá, bao tay, giáp đùi),
  đai nâu khoá vàng, và **áo choàng ĐEN #2B2A30 viền vàng**.
- Chọn đen thay vì đỏ để tránh bị ép sang tím, và để vùng 7 tô tím Ngụy dễ hơn.
- Bỏ chén rượu và kiếm đeo hông.
- Kiếm Ỷ Thiên: dùng lại kiếm báu `vt_sword_v1` (boss_b), chuôi quấn đỏ tô sang đen bằng `tools/recolor_sword.py`
  (0 credit, 5332 px). Giữ chắn vàng, ngọc đỏ và tua đỏ.

### Hàng animation (giống Viên Thiệu)
- **attack**: 1–2 vung kiếm lên, 3 chém, **4 trúng**, 5 thu về.
- **skill = PHÁT LỆNH**:
  - 0 thủ thế
  - 1–2 giơ kiếm hiệu lệnh
  - 3–4 kiếm chỉ trời
  - **5 phát lệnh / tên bắn**: down/up chĩa kiếm ra trước, chéo xuống, rút ngắn phối cảnh (sy 0.7). Tào Tháo dang tay rộng, nếu chĩa ngang thì chạm mép ô. Side thì đâm sang phải.
  - 6 giữ
  - 7 thu về
- **die**: ngã nghiêng, kiếm rơi.

### Cách làm
1. Meshy (`gen.py gd2-boss_c --key 2`), prompt nằm trong `source/prompts/tt_*`:
   - down pro: ref NPC + tvc_down_v2
   - up pro: ref down + tvc_up_v1
   - side pro: CHỈ ref tvc_side_v3
   - Không có phác nano, không ảnh nào vẽ lại.
2. `tools/cutout_src.py` tách nền, rồi `tools/clean_magenta.py` (down sửa 67 điểm, side 1 điểm).
3. Spec `specs/boss_tao_thao.py`: lấy từ spec Viên Thiệu, giữ hoạt ảnh, sửa skill f5–6 cho down/up.
   - Vùng tô bù sau tay **tô phẳng** màu áo choàng/giáp đen (`sample`), không dùng inpaint. Inpaint lấy màu sáng nên loang nâu.
4. Lệnh render:
   - `sh art/gd2/boss_c/run.sh boss_tao_thao`: render Python, để xem nhanh.
   - `... boss_tao_thao godot`: render Godot qua render_locked.sh, đây là bản giao.

### §10 (`tools/check.py boss_tao_thao`) + kiểm tím (`tools/count_purple.py`)
| | Màu ngoài §6 | Cao idle | Rộng idle | Đáy idle | Chạm mép | Mảnh rời | IoU Godot/Python min | Tím #5A2E8F |
|---|---|---|---|---|---|---|---|---|
| down | 0 | 200–203 | 180 | 247 | 0 | 0 | 0.9998 | 0 |
| up | 0 | 200–204 | 178 | 247 | 0 | 0 | 0.9998 | 0 |
| side | 0 | 200–203 | 111 | 247 | 0 | 0 | 0.9997 | 0 |
Tím: trước 0, sau 0 (1x và @2x). Không cần chạy fix_purple.

### Credit (`K2:gd2-boss_c`, sổ `gear/credit_ledger.md`)
3 pro (down, up, side) = **27/50** cho cả đợt C. Vùng 7 dự kiến 0.

### AD cần xem
1. Side đã thay bằng v3 khi giao vùng 7 (xem bên dưới); bản v1 có búi tóc trang sức và đầu nhỏ, nay bỏ.
2. Skill f5 down/up: kiếm chĩa chéo xuống ra trước, không chĩa ngang, để khỏi chạm mép.
3. Kiếm dùng chung hình với Viên Thuật/Viên Thiệu, chỉ đổi chuôi sang đen.

## Vùng 7

### 1. Sửa side `boss_tao_thao`
Side v1 bị lệch: Meshy vẽ búi tóc có trang sức thay cho mũ quan, đầu nhỏ ít chibi. Vẽ lại bằng pro, CHỈ dùng ref ảnh side.
- **v2** (ref tt_side_v1 + tvc_side_v3; prompt `tt_side_pro_v2.txt`): mũ và đầu đã đúng, nhưng mặt và thân xoay 3/4, thấy 2 mắt. Không dùng.
- **v3** (ref tt_side_v1 lấy tư thế profile + tt_side_v2 lấy đầu/mũ; prompt `tt_side_pro_v3.txt`): CHỌN.
  Profile quay phải, 1 mắt, mũ quan đen nhỏ có trâm ngang, đầu cỡ chibi như down/up.
- Spec: `SRCV` chọn ảnh gốc (down/up v1, side v3); SIDE có toạ độ mới; vùng tô bù sau tay tô phẳng màu giáp đen.
- Render Godot xong, chép đè `client/.../boss_tao_thao_side.png`; down/up không đổi.
- §10 side: 0 màu lạ, cao idle 200–204, rộng 97, đáy 247, 0 chạm mép, 0 mảnh rời, IoU min 0.9997.
- Tím: 1x 0 → 0; @2x 2 → 0 (sửa bằng `fix_purple.py`).

### 2. `boss_tao_thao_han_trung` (Tào Tháo ở Hán Trung, đổi màu, 0 credit)
- Lệnh: `tools/recolor_variant.py [--cape 5A2E8F --gold 0.7]` → `work/rgba/tt_<dir>_han_trung.png` → `sh run.sh boss_tao_thao_han_trung [godot]`.
  Spec bọc `specs/boss_tao_thao_han_trung.py` đặt `TT_VARIANT`.
- **Lớp áo choàng**:
  - Lấy điểm đen #2B2A30 (lum < 75, độ bão hoà < 25) trong đa giác `CAPE[dir]`.
  - Trừ đa giác tay/chân của spec, và mép trên ủng ở hướng up.
  - Tô sang tím Ngụy #5A2E8F (tím có chủ đích), giữ sáng tối theo ảnh gốc. Viền vàng áo choàng giữ nguyên.
- **Lớp giáp**: thân giáp vẫn đen; viền vàng (ngoài đầu) ×0.7 cho tối hơn.
- Áo đỏ son, da, tóc, mũ không đổi.
- Điểm tô bù sau tay ở down/up lấy mẫu màu nằm trong áo choàng, nên cũng thành tím.
- File:
  - Client 1x: `boss_tao_thao_han_trung_{down,up,side}.png`.
  - Nhánh: `sprites/` (+ @2x, 18 GIF), 3 mục thêm vào `sprites_entries.json`.
  - Ảnh duyệt `preview_boss_tao_thao_han_trung.png` (+ `_50pct`): cạnh hero P1, `npc_tao_thao` và idle của boss_tao_thao gốc.

| | Màu ngoài §6 | Cao idle | Rộng | Đáy idle | Chạm mép | Mảnh rời | IoU min | Tím #5A2E8F (1x, cả sheet) |
|---|---|---|---|---|---|---|---|---|
| down | 0 | 200–203 | 180 | 247 | 0 | 0 | 0.9998 | 4659 (chỉ ở áo choàng) |
| up | 0 | 200–204 | 178 | 247 | 0 | 0 | 0.9998 | 119122 (áo choàng phủ lưng) |
| side | 0 | 200–204 | 97 | 247 | 0 | 0 | 0.9997 | 9023 (chỉ ở áo choàng) |

### Credit vùng 7
2 pro (side v2 không dùng, side v3 dùng) = 18. Tổng nhánh boss_c: 27 + 18 = **45/50**.

### AD cần xem (vùng 7)
1. Side v3: thân hơi xoay 3/4 nhẹ, nhưng mặt là profile 1 mắt.
2. Han_trung: áo choàng tím phẳng 2 tông; viền vàng giáp tối hơn bản gốc. Ở hướng down, áo choàng chỉ lộ 2 mép nên tím ít.
