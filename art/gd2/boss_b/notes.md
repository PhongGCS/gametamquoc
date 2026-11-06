# GĐ2 đợt B — nhánh boss_b (2026-11-06)

## Vùng 4: `boss_vien_thuat` (Viên Thuật ngụy đế, Thọ Xuân, cấp 90)
Quy ước giống `boss_truong_giac` (`art/gd2/boss/notes.md`): ô 256, sheet 2048×1536 (8×6), BOSS_ROWS
(idle 4 · walk 6 · attack 6 · hurt 2 · die 6 · skill 8), pivot (128, 248), tức đáy chân y = 247.

### File giao
- Client 1x: `client/assets/sprites/boss_vien_thuat_{down,up,side}.png` (tên mới, không đè).
- Nhánh: `sprites/` (+ `@2x`, 18 GIF trong `sprites/preview/`), `preview_boss_vien_thuat.png` (+ `_50pct`),
  `sprites_entries.json` (3 mục, `cell` [256,256], `pivot` [128,248], `rows` BOSS_ROWS ghi rõ).

### Thiết kế
Béo, mặt kiêu, ria + chòm râu đen; mũ miện (tấm đen viền vàng, rèm hạt vàng 2 bên); long bào vàng kim
(#E8C547/#D4A537) viền đỏ son, đai đỏ khoá vàng, vạt đỏ trước; giày đen. Kiếm báu: lưỡi thép, chắn vàng
ngọc đỏ, chuôi quấn đỏ, tua đỏ. Không hào quang, không rồng, không âm dương, không chữ.

### Hàng animation
- attack (như Trương Giác): 1–2 vung kiếm lên → 3 chém → **4 trúng** → 5 thu về.
- skill = GỌI CẤM VỆ: 0 thủ thế · 1–2 giơ kiếm báu · 3–4 ưỡn ngực, tay kia dang ra (lấy hơi)
  · **5 HÔ: hai tay giơ cao, kiếm chỉ trời, ngửa đầu, thân rung** (client gọi lính cấm vệ ở frame này) · 6 giữ · 7 thu về.
- die: ngã nghiêng, kiếm rơi nằm ngang. Không cần VFX riêng (tuỳ chọn: hiệu ứng tiếng hô / cờ lệnh ở skill f5).

### Cách làm
1. Meshy (`gen.py gd2-boss_b --key 2`), prompt `source/prompts/`, ảnh `source/raw/` (+ .json):
   phác down nano (ref tvc_down_v2) → down pro (ref phác + tvc_down_v2) → up pro (ref down + tvc_up_v1)
   → side pro (CHỈ ref tvc_side_v3); kiếm báu nano (ref tvc_mace_v1). Không ảnh nào vẽ lại.
2. Sửa 0 credit: side pro vẽ hạt rèm màu ngọc xanh → `tools/recolor_beads.py` tô sang vàng (`vt_side_v1h.png`, 4191 px).
3. Rig: bản sao tool `art/gd2/boss/tools` + godot project riêng `godot/`; spec `specs/boss_vien_thuat.py`
   (từ spec Trương Giác, bỏ xương đuôi khăn, viết lại hàng skill). Kiếm 0.42 chiều cao, cầm ở 0.755.
4. `sh art/gd2/boss_b/run.sh boss_vien_thuat` (Python xem nhanh) / `... godot` (bản giao, qua render_locked.sh).

### §10 (`tools/check.py boss_vien_thuat`)
| | Màu ngoài §6 | Cao idle | Rộng idle | Đáy idle | Chạm mép | Mảnh rời | IoU Godot/Python min |
|---|---|---|---|---|---|---|---|
| down | 0 | 200–203 | 202 | 247 | 0 | 0 | 0.9999 |
| up | 0 | 200–204 | 202 | 247 | 0 | 0 | 0.9998 |
| side | 0 | 199–203 | 100 | 247 | 0 | 0 | 0.9998 (@2x 0.9997) |

### Credit (`K2:gd2-boss_b`, sổ `gear/credit_ledger.md`)
2 nano (phác, kiếm) + 3 pro (down, up, side) = **33** (trần vùng 4: 45; còn 57/90 cho vùng 5).

### AD cần xem
1. Side: mũ bên trong là kim quan nhỏ trên búi tóc (down/up là mũ đen viền vàng); đầu side hơi nhỏ, ít chibi hơn down/up.
2. Side: hạt rèm tô vàng bằng script (xem `source/raw/vt_side_v1h.png`).
3. Side skill/attack: vùng tô bù sau tay áo khi giơ tay hơi loang (giống Trương Giác), khó thấy ở 1x.
4. Down/up: rèm hạt mũ ở hai bên (không che mặt) — chủ ý để mặt rõ.

## Vùng 5: `boss_vien_thieu` (Viên Thiệu, chủ Hà Bắc, Thành Nghiệp, cấp 120)
Cùng quy ước Viên Thuật (ô 256, 2048×1536, BOSS_ROWS, pivot 128,248).

### File giao
- Client 1x: `client/assets/sprites/boss_vien_thieu_{down,up,side}.png` (tên mới).
- Nhánh: `sprites/` (+ `@2x`, 18 GIF), `preview_boss_vien_thieu.png` (+ `_50pct`; hàng down có hero P1 + `npc_vien_thieu`),
  `sprites_entries.json` (thêm 3 mục `boss_vien_thieu_*`, cùng mẫu).

### Thiết kế — khớp `npc_vien_thieu_down`
Ảnh NPC (`art/gd2/npc/source/raw/npc_vien_thieu_v1.png`, chép vào `source/ref/`) làm ref thiết kế cho down pro:
cùng mặt, ria và râu nhọn đen, mũ quan vàng cao có trâm, giáp vàng trên áo trắng ngà, đai nâu khoá ngọc,
ngọc bội tua đỏ, áo choàng đỏ, giày đen. Bản boss: giáp vai to hơn, bỏ gậy như ý, cầm kiếm báu
(dùng lại `vt_sword_v1` của Viên Thuật, 0 credit; chắn vàng hợp giáp).

### Hàng animation
- attack như Viên Thuật / Trương Giác (**frame 4 trúng**).
- skill = PHÁT LỆNH: 0 thủ thế · 1–2 giơ kiếm hiệu lệnh lên cao · 3–4 giữ kiếm chỉ trời, lấy thế
  · **5 phát lệnh: chém kiếm chỉ thẳng ra trước** (down: sang ngang ra ngoài; side: đâm sang phải) · 6 giữ · 7 thu về.

### Cách làm
Down pro (ref NPC + tvc_down_v2) → up pro (ref down + tvc_up_v1) → side pro (CHỈ ref tvc_side_v3). Không phác nano
(ảnh NPC đã là thiết kế duyệt). Spec `specs/boss_vien_thieu.py` (từ spec Viên Thuật, skill viết lại).
Sửa 0 credit: `tools/clean_magenta.py` (45 điểm magenta sót ở rgba down/up); `tools/fix_purple.py` chạy SAU assemble
trên sheet up (cả Godot lẫn Python, nên IoU không đổi): mép tối áo choàng pha tím bị lượng tử về tím Độc §6 →
đổi sang nâu đỏ sẫm §6 (68,33,25), 894 điểm ở 1x; GIF up tạo lại từ sheet đã sửa.
Nếu render lại: `sh run.sh boss_vien_thieu godot` rồi `tools/fix_purple.py sprites/boss_vien_thieu_*.png`.

### §10
| | Màu ngoài §6 | Cao idle | Rộng idle | Đáy idle | Chạm mép | Mảnh rời | IoU min |
|---|---|---|---|---|---|---|---|
| down | 0 | 200–203 | 162 | 247 | 0 | 0 | 0.9997 |
| up | 0 | 200–203 | 144 | 247 | 0 | 0 | 0.9997 |
| side | 0 | 200–203 | 98 | 247 | 0 | 0 | 0.9998 |

### Credit
3 pro (down, up, side) = **27**. Tổng nhánh boss_b: 33 + 27 = **60/90**. Không vẽ lại.

### AD cần xem
1. Side: mặt hơi xoay 3/4 (vẫn quay phải); vùng tô bù sau tay khi giơ kiếm hơi loang trên áo trắng.
2. Up: áo choàng phủ kín lưng (đúng NPC), hai tay áo trắng hơi lộ mép cắt khi vung tay.
3. Kiếm dùng chung với Viên Thuật.
