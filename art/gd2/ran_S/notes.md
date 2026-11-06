# Nhánh ran_S — rig rắn S + mon_ran_dam_lay (GĐ2 đợt A, 2026-11-06)

## Kết quả
- `mon_ran_dam_lay_{down,up,side}.png`: ô 128, pivot (64,120), sheet 768×640. Hàng: idle 4 (8 fps) · walk 6 (10 fps, trườn lượn sóng) · attack 6 (12 fps, ngóc đầu mổ, frame 4 trúng) · hurt 2 · die 6 (giữ frame cuối). Side vẽ hướng PHẢI.
- Đã chép bản 1x vào `client/assets/sprites/`. Mục sprites.json để gộp: `sprites_entries.json` (`{"cell":[128,128],"pivot":[64,120]}`, theo MON_ROWS mặc định).
- Bản @2x + GIF từng hàng: `sprites/`, `sprites/preview/*.gif`. Ảnh duyệt cạnh hero P1: `preview_mon_ran_dam_lay_2x.png`.

## Ảnh gốc (credit thật theo sổ: 12 / 45)
| file | model | credit | ghi chú |
|---|---|---|---|
| `source/raw/ran_concept_side_v1.png` | nano | 3 | phác side, ref style = sói Bước 1 (`source/ref_style_soi_xam_side.png`) |
| `source/raw/ran_sheet3_v1.png` | pro | 9 | 1 tấm 3 hướng (trái = down, giữa = up, phải = side), ref = phác. Đạt ngay, không vẽ lại |

Prompt: `source/prompts/`. Màu: lưng lục đầm `#5E8F45`, đốm thoi nâu `#5A4632`, bụng kem `#EAD9B5`, mắt `#E8C547`, lưỡi `#B8322A` (đều trong STYLE §6, sheet 1x ép bảng §6: 0 màu ngoài).
Tách nền + cắt 3 hướng: `tools/cutout3.py` -> `work/rgba/ran_<dir>.png`, lưới toạ độ `work/grid_ran_<dir>.png`.

## Rig S (mới, dùng lại được)
Tệp:
- `tools/rig_build_s.py` — bản CHÉP `art/rig/rig_build.py` (không sửa bản chung), thêm kiểu khớp CHUỖI:
  - `D["chain"] = {"pts": [...], "parts": [...]}`: điểm ảnh ngoài đa giác đầu/lưỡi được gán cho đốt có đoạn sống lưng gần nhất (Voronoi theo đoạn thẳng) -> cắt đốt tự động; mẩu rời nhỏ nhập đốt kề.
  - `part["overlap"] = {"center", "r", "from"}`: chép thêm điểm ảnh gốc của đốt cha quanh khớp, đặt dưới đốt cha (z giảm dần từ thân ra 2 đầu) -> uốn không hở khe, không vạch cắt (cut_outline False).
  - ảnh kiểm tra cắt đốt: `work/owner_<code>_<dir>.png` (màu từng đốt + sống lưng + khớp).
- `specs/rig_s_common.py` — `make_dir(...)` dựng xương/bộ phận từ điểm sống lưng + animation chung (idle/walk/attack/hurt/die) viết theo danh sách xương `role["tails"]`, `role["necks"]` nên chạy với mọi số đốt.
- `specs/mon_ran_dam_lay.py` — chỉ khai báo ảnh, điểm sống lưng, đốt gốc, đa giác đầu/lưỡi, feet_x.
- `tools/run_py_s.sh <code> <out> [frames]` — dựng + render Python + ghép (gọi `art/rig/preview_py.py`, `assemble.py` dùng chung, không sửa).
- Godot riêng: `godot/` (project.godot + render.gd chép từ `art/mon/godot`), render qua `art/gd2/tools/render_locked.sh`.

Cấu trúc xương: `root > body (đốt gốc) > t1 > t2 …` (phía đuôi) và `body > n1 > n2 … > head (> tongue)` (phía cổ).
mon_ran_dam_lay: side 8 đốt (3 đuôi + thân + 4 cổ) + đầu + lưỡi = 10 khớp; down 14 đốt (10 đuôi cuộn sau đầu + thân + 3 cổ); up 12 đốt (8 + thân + 3).
Lưỡi (chỉ side): bộ phận riêng, hiện ở idle f2–3, walk f3–4, attack f4–5 (lè lưỡi khi mổ).

Animation:
- idle: thở, cổ đung đưa nhẹ, chóp đuôi ngoe nguẩy, lè lưỡi.
- walk: sóng chạy từ cổ về chóp đuôi (mỗi khớp trễ pha 1,1 rad, side ±9°/khớp tăng dần về đuôi; trước/sau ±2,2° đều vì thân cuộn nhiều khớp), đốt cổ cuối bù góc để đầu ổn định.
- attack: side rụt cổ lấy đà (f2–3) -> mổ tới chúi đầu sát đất (f4, root +6 px) -> thu về. Down/up: cổ vươn đều từng đốt về phía người xem (đầu to 1,12×) / ra xa (0,92×).
- hurt: giật lùi, cổ ngả sau. die: side cổ đổ gục, đầu nằm sát đất; down/up cổ sụp (đốt cổ trượt dưới đốt cha), đầu ngả nghiêng 65°.

## Kiểm tra §10
- 0 màu ngoài §6 (1x) cả 3 hướng · 0 mảnh rời · không frame nào chạm mép ô.
- Đáy y = 119 ở idle mọi hướng; walk 117–120; attack mổ tới 120 (side) / 121 (down, lao về phía người xem); die nằm 117–120.
- Cỡ (idle #0, 1x): side dài 80 × cao 48 · down 48 × 65 · up 63 × 68 (cùng tỉ lệ 0,13 px/px gốc cho 3 hướng). Hero P1 cao ~96.
- Godot vs Python: 72 frame, IoU min 0,99935 (side walk_4), TB 0,99987.

## Dùng rig S cho giao long (vùng 6) / trăn gấm (vùng 7)
1. Ảnh gốc 1 tấm pro 3 hướng như `source/prompts/ran_sheet3.txt` (đổi mô tả con vật; giữ ý: thân KHÔNG tự cắt chéo/không thắt nút, side duỗi gần thẳng, cổ dựng). Tách nền: `tools/cutout3.py <ảnh>` (đổi tên đầu ra nếu cần).
2. Spec mới chép `specs/mon_ran_dam_lay.py`: đổi `CODE`, ảnh, `pts` (điểm sống lưng đuôi -> khớp đầu, xem `work/grid_*`), `root_seg` (đốt gần giữa thân / chân cổ), `head_poly`, `feet_x`, `bbox_h` (in ra từ cutout3).
   Phụ kiện đầu (sừng, râu giao long) nằm trong `head_poly` là đi theo đầu.
3. Phóng to: đổi `k` trong `make_dir(..., k=...)` (mặc định 0,13). Giao long là quái thường ô 128 thì giữ k sao cho dài ≤ ~100 px; nếu làm tinh anh/boss ô 256 thì gọi assemble với `--cell 256` và tăng k (FEET4/ô render trong rig_build_s đang theo ô 128 — cần chỉnh CELL4 nếu đổi ô).
4. Tinh chỉnh biên độ qua `role` (tuỳ chọn trong D["role"]): `die_side`, `die_head`, `die_drop`, `die_head_front`. Hàng skill (tinh anh) thì thêm hàm vào ANIM_LIST riêng spec.
5. `sh tools/run_py_s.sh <code> work/py_sheets` xem nhanh -> render Godot `RIG_GODOT=<godot nhánh> sh art/gd2/tools/render_locked.sh <code>` -> `tools/iou.py` -> `run_py_s.sh <code> sprites godot/frames` -> `tools/check_preview.py` (đổi `code`).

## Tồn / AD cần xem
- Không tồn. AD xem: rắn nhỏ hơn sói (side 80×48) — đúng tầm quái cấp 18; nếu muốn to hơn chỉ cần tăng `K` rồi chạy lại (0 credit).
- Down: thân cuộn phía sau đầu, khi trườn chỉ lắc nhẹ (nhiều khớp nối tiếp, góc lớn sẽ vặn thân) — cảm giác "trườn" ở hướng này chủ yếu do game dịch chuyển.
