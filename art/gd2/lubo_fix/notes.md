# lubo_fix — notes (2026-11-06)

Credit thật: **0** (sổ `gear/credit_ledger.md` không có dòng `K2:gd2-lubo_fix`). Toàn bộ làm bằng script.

## Việc 1 — Sửa Lữ Bố (`boss_lu_bo_{down,up,side}.png`)

Ý kiến AD và cách sửa:
- **Lông trĩ:** bản cũ mỗi bên là 1 dải dày 2 sợi, nhìn thành 4 cọng như râu ăng-ten.
  - `tools/fix_plume.py` xoá lông cũ (trong đa giác PLUME_* của spec cũ, rồi bỏ mẩu sót) và vẽ lại 2 cọng mảnh cong bằng Bezier thuôn, có vạch ngang kiểu lông trĩ. Lông nằm sau mũ. Kết quả ghi vào `work/rgba/lb_<dir>_v2.png`.
  - Down/up: lông vươn lên rồi cong ra ngoài, ngọn chỉ xuống tới ngang mũ (không buông xuống vai / ngựa nữa).
  - Side: 2 cọng vắt ra sau, cọng xa tối hơn.
  - Lông được vẽ bằng màu đánh dấu (G cao, R = 0). `tools/assemble.py` (bản copy) nhận ra màu này, tô lại đỏ sẫm + vạch vàng nhạt, và chỉ nới viền ngoài 1 px ở 1x (thường là 2 px). Nhờ vậy cọng lông ở 1x rộng khoảng 4 px; bản cũ khoảng 10–12 px.
- **Ngựa bị che (down/up):** người cưỡi (xương `rider` + các xương con) thu ×0.85 quanh yên. Cả khối phóng ×1.12 (`height_px` bù theo chiều cao ảnh v2). Kết quả: ngựa to hơn 12%, người nhỏ hơn khoảng 5% so với bản cũ.
  - Idle cao: down 217 (cũ 222), up 204 (cũ 208).
- **Mũ ở side:** mũ kim quan phóng ×1.3 quanh đáy mũ, ngay trên ảnh nguồn. Trong spec, đa giác đầu được nới lên y 95 và đặt trước đa giác lông. Idle side cao 225 (cũ 222).
- Up: `root` được nâng sẵn 0.5 px. Lý do: móng nằm đúng ngưỡng "nâng 0.5 px" của assemble, làm Godot và Python lệch 1 px (IoU 0.977). Sau khi nâng, hai bản khớp.
- Giữ nguyên: tên file, ô 256, sheet 2048×1536, 6 hàng (idle4 walk6 atk6 hurt2 dead6 skill8), pivot (128,248), đáy idle y 247. **Không cần đổi sprites_entries / code.**

Chạy lại:
1. `uv run ... python art/gd2/lubo_fix/tools/fix_plume.py`
2. `sh art/gd2/lubo_fix/run.sh boss_lu_bo` (Python) và `sh art/gd2/lubo_fix/run.sh boss_lu_bo godot` (bản giao)
3. `tools/check.py boss_lu_bo`
4. `tools/before_after.py`

### §10 (bản giao = Godot, `sprites/`)

| | Màu ngoài §6 | Idle cao | Đáy idle | Chạm mép | Mảnh rời 1x | IoU Godot/Py min 1x / @2x |
|---|---|---|---|---|---|---|
| down | 0 | 216–217 | 247 | 0 | 0 | 0.9996 / 0.9997 |
| up | 0 | 203–204 | 247 | 0 | 0 | 0.9995 / 0.9996 |
| side | 0 | 223–225 | 246–247 | 0 | 0 | 0.9997 / 0.9998 |

- up@2x còn 1 mẩu rời nhỏ, giống bản cũ; bản 1x không có.
- Side vẫn quay phải.

### Ảnh và file
- Ảnh duyệt: `before_after_lu_bo.png`. Gồm 3 hướng × idle#0 / walk#1 / walk#4, hai cột TRƯỚC | SAU, có hero P1 bên cạnh. Phần trên là 1x, phần dưới là 2x.
- Bản client cũ lưu ở `before/`.
- Đã chép 1x đè vào `client/assets/sprites/boss_lu_bo_{down,up,side}.png`.
- Thư mục `art/gd2/boss/` giữ nguyên, không sửa.

### Tồn / AD cần xem
- **Down skill#1–2** (ngựa chồm): có khe hở ngang ở ngực ngựa. Lỗi này có sẵn từ bản cũ, không thuộc phạm vi lần sửa này.
- **Side:** còn vài nét viền cắt thẳng trên thân ngựa (quanh yên / đuôi). Cũng có sẵn từ bản cũ.

## Việc 2 — IoU kỵ binh Khăn Vàng `mon_khan_vang_ky_binh` (HR, ô 160×128)

- Dựng lại rig từ `quai_v1b/specs_hr` (chỉ đọc) vào thư mục riêng `kvkb/` (godot_hr + godot copy), chạy bằng `sh kvkb/run.sh`.
- Render Python, và render Godot qua `render_locked.sh`. Ghép bằng `hr_compose`, rồi assemble.
- Bản Python dựng lại **trùng từng byte** với file đang có trong client, nên phép so sánh hợp lệ.
- IoU alpha theo từng frame (sheet):

| | 1x min | @2x min |
|---|---|---|
| down | 0.9996 (dead 3) | 0.9994 |
| up | 0.9993 (dead 4) | 0.9991 |
| side | 0.9993 (dead 1) | 0.9996 |

- Tất cả ≥ 0.998 → **ĐẠT**. Giữ bản client hiện tại, không chép đè.
- Mục TỒN tương ứng trong `quai_v1b/notes.md` đã xong (không sửa file đó vì thuộc nhánh khác).
