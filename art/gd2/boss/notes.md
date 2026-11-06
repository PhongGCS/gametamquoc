# GĐ2 đợt A — nhánh boss (2026-11-06)

Hai boss: `boss_truong_giac` (vùng 2, Thành Quảng Tông) và `boss_lu_bo` (vùng 3, Hổ Lao Quan).
Quy ước giống `boss_trinh_vien_chi` (`art/boss/notes.md`):
- ô 256, sheet 2048×1536 (8 cột × 6 hàng), khớp `BOSS_ROWS`;
- hàng: idle 4 · walk 6 · attack 6 (12 fps) · hurt 2 · die 6 · skill 8;
- pivot (128, 248), tức đáy chân ở y = 247.

## File giao

| Boss | Client 1x (`client/assets/sprites/`) | Ở nhánh (`art/gd2/boss/`) |
|---|---|---|
| Trương Giác | `boss_truong_giac_{down,up,side}.png` | `sprites/` (+ `@2x`, 18 GIF trong `sprites/preview/`), `preview_boss_truong_giac.png` (+ `_50pct`) |
| Lữ Bố cưỡi Xích Thố | `boss_lu_bo_{down,up,side}.png` | như trên, `preview_boss_lu_bo.png` |

- `sprites_entries.json` có 6 mục `boss_<mã>_<dir>`, mỗi mục gồm:
  - `cell` [256, 256];
  - `pivot` [128, 248];
  - `rows` = BOSS_ROWS, ghi rõ.

  Với Lữ Bố, pivot là **đáy chân ngựa**: người và ngựa liền trong 1 sheet, KHÔNG dùng `saddle` / ghép mount.
- Ảnh duyệt: frame chính của từng hàng × 3 hướng, đặt trên cỏ, cạnh hero P1 Mãnh Tướng (thân P1 + tóc, ô 128). Đáy chân của hero và boss nằm trên cùng một đường đất.

## VFX cần (nhánh icon_vfx)

| Tên | Boss / hàng | Phát lúc | Mô tả |
|---|---|---|---|
| `fx_boss_loi_kich` | Trương Giác, skill (gọi sét) | frame 5 (chĩa kiếm xuống) | Tia sét đánh từ trên trời xuống mục tiêu. Màu Sét §6: #FFFFFF / #8FD3FF / #3A6EA5 |
| `fx_boss_loi_tu` (tuỳ chọn) | Trương Giác, skill | frame 2–4 (kiếm chỉ trời, niệm chú) | Tia điện nhỏ tụ quanh mũi kiếm |
| `fx_boss_quet_kich` | Lữ Bố, skill (quét kích xung phong) + attack | skill frame 5, attack frame 4 | Vệt chém hình cung. Màu Chém §6: #FFFFFF / #FFE2B0 / #C9873A |
| `fx_boss_bui_vo` (tuỳ chọn) | Lữ Bố, skill | frame 3 (ngựa đáp xuống lao tới) | Bụi vó ngựa. Màu Đất §6 |

Tia sét và vệt chém **không** vẽ trong sheet.

## Hàng animation

**Trương Giác**
- attack: 1–2 vung kiếm gỗ đào lên cao → 3 chém → **4 trúng** → 5 thu về.
- skill (gọi sét):
  - 0 thủ thế;
  - 1 giơ kiếm;
  - 2 kiếm chỉ thẳng trời;
  - 3–4 niệm chú: tay kia bắt quyết trước ngực, thân rung ±1.5 px;
  - **5 chĩa kiếm xuống**: sét đánh;
  - 6 giữ;
  - 7 thu về.
- die: ngã nghiêng, kiếm rơi nằm ngang.
- Đuôi khăn vàng có xương riêng (`tails`) ở down/side, lắc theo đà.

**Lữ Bố**
- idle: ngựa thở (co giãn quanh yên), người nhún nhẹ, lông trĩ lắc.
- walk: nước kiệu chéo cặp như `mount_common.py`, móng được bù để giữ trên mặt đất; người nhún 2 px.
- attack:
  - side: quét ngang;
  - down/up: bổ kích về phía camera;
  - **frame 4 trúng**.
- skill (quét kích xung phong):
  - 0 thủ thế;
  - 1–2 ngựa chồm lên (side: 2 chân trước co lại, thân xoay −10°; down/up: chân nhấc, thân nhô lên), kích giơ / vung ra sau;
  - 3–6 lao tới, quét ngang, **frame 5 trúng**;
  - 7 thu về.
- die: ngựa khuỵu chân rồi nằm phục (cả khối hạ thấp theo độ gập chân), người gục về trước, kích rơi.

## Cách làm

1. **Ảnh gốc (Meshy, `gear/tools/gen.py gd2-boss --key 2`)**
   - Prompt nằm trong `source/prompts/`, ảnh trong `source/raw/` (kèm .json).
   - Ref lấy từ `gear/work/meshy_archive`, chép vào `source/ref/`: ảnh TVC down v2 / up v1 / side v3 / mace.
   - Trương Giác:
     - phác down bằng nano (ref style tvc_down_v2);
     - down pro (ref phác + tvc);
     - up pro (ref down + tvc_up);
     - side pro (**chỉ** ref tvc_side_v3);
     - kiếm gỗ đào bằng nano.
   - Lữ Bố:
     - ref ngựa là ảnh `art/mount/work/rgba/xich_tho_{down,up,side}.png`, đệm thêm khoảng trống phía trên (`source/ref/xt_*_pad.png`, 1024×1365). Prompt yêu cầu giữ đúng con ngựa và thêm người cưỡi.
     - phác down nano (ref xt_down_pad + tvc_down_v2);
     - down pro (ref phác + xt_down_pad);
     - up pro (ref down + xt_up_pad);
     - side pro (**chỉ** ref xt_side_pad);
     - Phương Thiên Họa Kích bằng nano.
2. **Sửa ảnh (0 credit)**
   - Side Trương Giác: ảnh pro vẽ tóc bạc. Đã tô lại thành tóc đen #2B2321 cho khớp với down/up (`tools/recolor_hair.py` → `tg_side_v1h.png`). Râu và tóc mai giữ màu bạc.
   - Kích: xoá 1 đốm rác ở góc ảnh.
   - Đã kiểm tra hình bát quái trên áo (ngực ở down, lưng ở up): chỉ có vạch quẻ và khung bát giác, **không có âm dương** (đúng quy tắc AD).
3. **Rig**
   - Dùng bản sao tool của `art/boss/tools/` (đã vá đường dẫn; `check.py` nhận mã boss) và project Godot riêng `godot/`.
   - Spec: `specs/boss_truong_giac.py`, `specs/boss_lu_bo.py`.
   - Lữ Bố là 1 khối người + ngựa:
     - xương `body` đặt tại yên;
     - ngựa có đầu, đuôi, 2 hoặc 4 chân (side: chân là con của `body` để ngựa chồm được);
     - người là xương `rider`, con của `body`. Người gồm: thân + áo choàng + chân ở bàn đạp, đầu, 2 lông trĩ (down/up 2 xương; side 1 xương), 2 tay (side: tay xa = bản sao tối của tay gần), kích.
   - Chiều cao:
     - Trương Giác 200 px;
     - Lữ Bố 222 px (down/side). Up là 208 px, để mũ / đầu cùng cỡ với down, vì ngựa nhìn từ sau thấp hơn.
4. **Chạy**
   - `sh art/gd2/boss/run.sh <mã>`: render Python để xem nhanh, ra `work/sheet_py`.
   - `sh art/gd2/boss/run.sh <mã> godot`: bản giao, qua `gd2/tools/render_locked.sh`, khoảng 1 phút mỗi boss.

## Kiểm tra §10 (`tools/check.py <mã>`)

| | Màu ngoài §6 | Cao idle | Đáy idle | Chạm mép | Mảnh rời 1x | IoU Godot/Python min |
|---|---|---|---|---|---|---|
| truong_giac down/up/side | 0 | 200–204 | 247 | 0 | 0 | 0.9997 / 0.9998 / 0.9998 |
| lu_bo down/up/side | 0 | 221–222 / 207–208 / 221–222 | 247 | 0 | 0 | 0.9997 / 0.9996 / 0.9997 |

Ghi chú về số đo:
- Đáy y < 247 chỉ gặp ở các frame chết nằm hoặc ngựa chồm (chân nhấc).
- Một số frame được assemble nâng 0.5–1 px cho khỏi lún đất.
- Lữ Bố: lông trĩ và kích không chạm mép ở mọi frame.
  - Rộng idle: down 137, side 182.
  - Kích dài 0.62 chiều cao khối, cầm ở giữa cán.
- up@2x của Lữ Bố còn 1 mẩu nhỏ rời ở 1 frame; bản 1x là 0.

## Credit (sổ `gear/credit_ledger.md`, `K2:gd2-boss`)

| Boss | Ảnh | Credit |
|---|---|---|
| Trương Giác | 2 nano + 3 pro | **33** |
| Lữ Bố | 2 nano + 3 pro | **33** |
| **Tổng** | | **66 / 90** |

Không ảnh nào phải vẽ lại.

Task id: xem các file `source/raw/*.json`. Ví dụ: tg_down_v1 `01a1afa4-3252-…`, lb_down_v1 `01a1afb2-6057-…`, lb_side_v1 `01a1afb3-5f77-…`.

## AD cần xem / tồn

1. **Trương Giác side:**
   - tay áo hẹp hơn ở down/up;
   - tóc đã tô đen bằng script (xem `source/raw/tg_side_v1h.png`).
2. **Trương Giác down:** mặt hơi lệch 3/4. Đuôi khăn bay sang một bên (phải màn hình); ở up thì đuôi khăn buông sau gáy.
3. **Lữ Bố side:**
   - mũ là kim quan nhỏ đội trên tóc đen; ở down/up là mũ đỏ có kim quan to;
   - người trông to hơn so với ngựa.

   Ở 1x khó thấy. Nếu cần sửa: vẽ lại side 1 lần pro (9), còn đủ ngân sách.
4. **Lữ Bố:** ngựa là bản Meshy vẽ lại theo ref Xích Thố, nên bờm hơi vàng hơn và không có vệt lửa lấm tấm như `mount_xich_tho`. Sheet không có tàn lửa khi chạy (`EMBERS` của mount); nếu muốn thì client gắn VFX.
5. **Lữ Bố down:** ngựa chồm (skill 1–2) chỉ thể hiện bằng chân nhấc và thân nhô lên. Ở góc nhìn chính diện thì động tác này yếu.
