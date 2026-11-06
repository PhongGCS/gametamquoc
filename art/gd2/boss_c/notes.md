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

### Vùng 7 (CHƯA làm): `boss_tao_thao_han_trung` = đổi màu, 0 credit
- Màu là tham số trong `tools/recolor_variant.py`; tool tô lại ẢNH NGUỒN rgba rồi render lại:
  - **Lớp áo choàng**: điểm đen #2B2A30 (lum < 75, độ bão hoà < 25) nằm trong đa giác `CAPE[dir]`, trừ đa giác tay/chân của spec.
    Tô sang `--cape` (mặc định tím Ngụy `5A2E8F`, tím có chủ đích), giữ độ sáng tối theo ảnh gốc. Viền vàng áo choàng giữ nguyên.
  - **Lớp giáp**: thân giáp vẫn đen. Viền vàng (ngoài đầu) nhân với `--gold` (mặc định 0.7) cho tối hơn.
  - Áo đỏ son, da, tóc, mũ giữ nguyên.
- Các bước:
  1. `uv run ... python art/gd2/boss_c/tools/recolor_variant.py [--cape 5A2E8F --gold 0.7]`, ra `work/rgba/tt_<dir>_han_trung.png`.
     Đã chạy thử và soi ảnh nguồn: không lem sang bao tay hay ủng.
  2. `sh art/gd2/boss_c/run.sh boss_tao_thao_han_trung godot`. Spec bọc `specs/boss_tao_thao_han_trung.py` đặt `TT_VARIANT`.
  3. `tools/check.py boss_tao_thao_han_trung`, rồi `count_purple.py`. Ở bản này tím là có chủ đích, ghi số px.

### AD cần xem
1. Side: Meshy vẽ búi tóc có trang sức đen thay cho mũ quan nhỏ (down/up đều có mũ). Đầu side cũng nhỏ hơn, ít chibi hơn (giống các boss side trước).
   Nếu cần sửa thì vẽ lại 1 pro (9).
2. Skill f5 down/up: kiếm chĩa chéo xuống ra trước, không chĩa ngang, để khỏi chạm mép.
3. Kiếm dùng chung hình với Viên Thuật/Viên Thiệu, chỉ đổi chuôi sang đen.
