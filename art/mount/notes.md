# Đợt 2 — Thú cưỡi (nhánh D) — xong 2026-11-05

Theo YEU_CAU_SPRITE §3, STYLE_GUIDE §3/§4/§6/§7/§10. Ô **160×128**, 3 hướng, hàng khớp `MOUNT_ROWS` của client:
hàng 0 = **idle** (4 frame, 10 fps) · hàng 1 = **walk** (6 frame, 10 fps, nước kiệu). Yên ngựa trống.

## File

| Mã | Tên | 1x (đã copy vào `client/assets/sprites/`) | Thêm (chỉ ở `art/mount/sprites/`) |
|---|---|---|---|
| `mount_ngua_nau` | Ngựa Nâu — lông nâu, yên da, chăn viền đỏ | `mount_ngua_nau_{down,up,side}.png` | `@2x`, `_down_fg`, `_up_fg` |
| `mount_ngua_o` | Ngựa Ô — đen ánh xanh, yên da tối viền bạc | `mount_ngua_o_{down,up,side}.png` | như trên |
| `mount_xich_tho` | Xích Thố — đỏ rực, bờm + đuôi lửa, yên vàng, tàn lửa khi chạy | `mount_xich_tho_{down,up,side}.png` | như trên |

Sheet 960×256 (6 cột × 2 hàng; hàng idle chỉ dùng 4 ô đầu). Hướng trái = lật ngang bản side (client tự lật).

## ĐIỂM YÊN (nơi đặt hông người cưỡi)

**Cả 3 con, cả 3 hướng, mọi frame: `(80, 58)` trong ô 160×128 ở 1x** (= `(160, 116)` ở @2x).

| Con | down | up | side |
|---|---|---|---|
| mount_ngua_nau | (80, 58) | (80, 58) | (80, 58) |
| mount_ngua_o | (80, 58) | (80, 58) | (80, 58) |
| mount_xich_tho | (80, 58) | (80, 58) | (80, 58) |

- Pivot chân ngựa vẫn mặc định `(80, 120)` (giữa ô, đáy chân ở hàng 119, cách đáy 8 px).
- Đã cố ý đưa điểm yên về **cùng một toạ độ ở cả 3 hướng**, nên code hiện tại chỉ đọc 1 giá trị `saddle` vẫn đúng.
  Toạ độ x = 80 (đúng trục lật), nên khi lật hướng trái điểm yên không đổi.
- Ghép: hông hero `(64, 106)` trong ô 128 (`SADDLE` trong `art/rig/anims_common.py`) đặt trùng `(80, 58)` của ngựa,
  tức là ô hero lệch `(+16, −48)` so với ô ngựa.
- Dòng cho `client/assets/sprites/sprites.json` (lập trình viên thêm vào):
  ```json
  "mount_*": { "cell": [160, 128], "pivot": [80, 120], "saddle": [80, 58] }
  ```
  `MOUNT_SADDLE` mặc định trong `sprite_sheet.gd` là (80, 50), nên **phải** ghi 58 thì người mới ngồi đúng yên.
- Cách đo:
  - `tools/saddle_check.py` tính biến đổi toàn cục của xương `body` (xương này đặt đúng điểm yên) theo dữ liệu `.tscn`.
    Kết quả ở mọi frame: down (80.000, 58.001), up (80.000, 58.003), side (80.000, 57.996).
  - Kiểm tra thực nghiệm: khớp mẫu vùng yên trên frame Godot 4x giữa các frame. Down/up lệch 0 px; side lệch ≤ 1 px @4x
    (≤ 0.25 px ở 1x, do thân chúi ±1° quanh chính điểm yên).

## Thứ tự vẽ (client cần làm)

Hiện `entity_view.gd` vẽ ngựa → người. Như vậy đúng với hướng **side**. Hai hướng còn lại cần thêm lớp phủ:

- **down (hướng xuống) — BẮT BUỘC.** Ngựa quay mặt về phía người xem, người ngồi sau đầu ngựa.
  - Vẽ theo thứ tự: `mount_X_down` → người cưỡi → `mount_X_down_fg` (cùng ô, cùng frame, cùng vị trí với sheet ngựa).
    `_down_fg` chỉ chứa đầu + cổ ngựa (đúng điểm ảnh của sheet chính).
  - Khi đó đầu ngựa che bụng / chân người. Nhìn thấy đầu, vai người phía trên tai ngựa, và mũi giày thò hai bên má ngựa.
  - Nếu KHÔNG vẽ lớp này, người sẽ che kín mặt ngựa. Xem `preview/ride_mount_ngua_nau_KHONG_fg.png`.
- **up (hướng lên) — nên làm.** Vẽ `mount_X_up_fg` (mông + đuôi) sau người, để mông ngựa che cẳng chân người.
  Thiếu lớp này cũng tạm chấp nhận được: chân người nằm đè lên mông ngựa.
- **side:** không cần lớp phủ. Chân xa của người (vẽ sẵn trong sheet hero) nằm đè lên sườn ngựa, ở 1x gần như không thấy.
- Nhãn tên / thanh máu: khi cưỡi, đỉnh đầu người ở khoảng y = 58 − 86 = −28 so với ô ngựa (≈ 148 px trên gốc chân).

Ba file `_fg` chưa copy vào client vì đợt này chỉ giao 3 sheet chính. Khi code hỗ trợ lớp phủ thì copy
`art/mount/sprites/mount_*_{down,up}_fg.png` vào.

## Cách làm

1. **Ảnh gốc (Meshy, nano-banana)** — `source/raw/`, prompt trong `source/prompts/`:
   - `ngua_nau_side_v1`: lấy sói ảnh chuẩn làm style ref.
   - `ngua_nau_up_v1` và `ngua_nau_down_v1`: lấy ảnh side làm ref. Ảnh down/up dùng là bản v1 (camera thấp, đối xứng).
   - `down_v2` (nano), `down_v3` (pro), `down_v4` (nano sửa v3) là các lần thử camera cao để thấy yên phía trên đầu ngựa.
     **Không dùng** vì 2 lý do:
     - v3 bị nghiêng đầu;
     - v4 đặt điểm yên ở y ≈ 20, cao hơn hướng ngang 38 px, nên người cưỡi nhảy lên xuống khi đổi hướng.
     Đã chọn camera thấp + lớp phủ đầu ngựa: điểm yên đồng nhất ở cả 3 hướng.
2. **Tách nền:** `tools/cutout.py` → `work/rgba/` + lưới toạ độ `work/grid_*.png`.
3. **Hai con còn lại tô lại màu từ ĐÚNG hình Ngựa Nâu** (`tools/recolor.py`, không tốn credit).
   - Vì vậy cùng đường cắt, cùng xương, cùng điểm yên.
   - Phân lớp điểm ảnh theo độ sáng / hue + đa giác vùng (yên, bờm, đuôi, móng); ảnh kiểm tra ở `work/recolor_debug_*.png`.
   - Ngựa Ô: lông 3 tông #2B2A30 / #374C5A / ánh xanh #4A5A78; bờm và đuôi #2B2321; chăn viền đỏ → thép #9AA3AD (viền bạc);
     khoá → thép sáng.
   - Xích Thố: lông #C2321F; bờm + đuôi thành dải lửa (mảng tối cam #FF7A2A, mảng sáng vàng #FFD34D, nét trong đỏ lửa #B8321A);
     yên #D4A537; chăn #6B3A22.
4. **Rig Skeleton2D 4 chân** (`specs/mount_common.py`, chung cho 3 con), theo cách của sói:
   - chân để sau thân, thân tô bù (inpaint) ở gốc chân;
   - đầu không vẽ nét cắt, thân tô bù dưới cổ.
   - **Xương `body` đặt đúng điểm yên.** Thân chỉ xoay / co giãn quanh điểm đó, root không dịch → yên cố định.
   - Các bộ phận:
     - side: đầu + cổ, đuôi (đè trước mông), 4 chân;
     - down: đầu, 2 chân trước;
     - up: đầu, đuôi, 2 chân sau, mông tách riêng (không nét cắt) để làm lớp phủ.
   - idle: thở (co giãn thân ≤0.6 % quanh yên), gật đầu nhẹ, vẫy đuôi.
   - walk:
     - side: nước kiệu, chân chéo đi cặp ±22°. Cặp đang bước lên nhấc 2.5 px; cặp chạm đất được bù để móng giữ y 119.
     - đầu gật ±3°, thân chúi ±1° quanh yên, đuôi đung đưa;
     - down/up: chân nhấc luân phiên 4 px, thân lắc ±1°.
     - Thân không nhún, vì người cưỡi đã tự nhún trong hàng ride_walk.
   - Tàn lửa Xích Thố (spec `EMBERS`):
     - 5 đốm/frame, chỉ ở hàng walk, bay ngược ra sau và lên;
     - màu Lửa §6 (#FFF1B0 / #FF7A2A / #FFD34D), không viền;
     - chỉ vẽ vào chỗ trống quanh ngựa. Nếu muốn mạnh hơn thì làm VFX riêng ở client.
5. **Tool riêng nhánh** (không sửa tool chung):
   - `tools/` gồm `rig_build.py`, `preview_py.py`, `assemble.py` (bản sao chỉnh ô 160×128 = render 4x 640×512),
     cùng `check.py`, `saddle_check.py`, `ride_preview.py`, `recolor.py`, `cutout.py`;
   - project Godot riêng `godot/` (viewport 640×512).
   - Chạy:
     - `sh art/mount/run_py.sh mount_<tên>`: xem nhanh bằng Python;
     - `sh art/mount/run_py.sh mount_<tên> godot`: bản giao, Godot 4.7.2 trong docker `hero-rig-render`.

## Kiểm tra §10 (bản Godot, 1x; @2x tương tự)

Cả 3 con cho kết quả giống nhau vì cùng hình:

| Hướng | Màu ngoài bảng §6 | Cao × dài (idle) | Đáy idle | Đáy walk | Chạm mép | Mảnh rời | IoU Godot/Python min |
|---|---|---|---|---|---|---|---|
| down | 0 | 99–100 × 43–44 | 119 | 119 | 0 | 0 | 1.0000 |
| up | 0 | 99–100 × 38 | 119 | 119 | 0 | 0 | 0.9997 |
| side | 0 | 99–100 × 115–121 (đuôi vẫy) | 119 | 117–119 (chân nhấc) | 0 | 0 | 0.9995 |

- Riêng Xích Thố có thêm 21–24 đốm tàn lửa mỗi hướng. Đó là VFX cố ý, không tính là mảnh rời.
- Không frame nào lòi quá đáy (assemble bản này không tự nâng frame, để giữ yên cố định).
- Đã xem sheet phóng to: không lộ vạch cắt ở cổ / đuôi / gốc chân. Có 1 đường viền ngang ở gốc chân (chỗ thân đè lên chân),
  giống sói.

## Preview

- `preview/mounts_sheets_2x.png`: cả 9 sheet, phóng 2x trên nền cỏ.
- `preview/mounts_sheets_50pct.png`: xem ở 50 %.
- `preview/ride_mount_<tên>.png`: ghép người cưỡi ở 3 hướng × idle 4 + walk 6, có lớp phủ.
  - Ngựa Nâu + Mãnh Tướng nam, Ngựa Ô + Thần Xạ nữ, Xích Thố + Quân Sư nam.
  - Kèm GIF ride_walk `preview/ride_mount_<tên>_{down,up,side}.gif`.
- `preview/ride_mount_ngua_nau_KHONG_fg.png`: cùng cảnh nhưng KHÔNG có lớp phủ (minh hoạ vì sao cần `_down_fg`).
- GIF từng hàng (ngựa không người): `sprites/preview/mount_<tên>_<hướng>_<idle|walk>.gif`.

## Credit Meshy

6 lần gọi, tổng **24 credit** (ngân sách 45):

| Lần gọi | Model | Credit | Task id | Dùng? |
|---|---|---|---|---|
| side_v1 | nano | 3 | 01a1aae5-480b-725a-b3d4-9ee354a53aa1 | dùng |
| up_v1 | nano | 3 | 01a1aae6-5636-709a-9ae2-82fc07c4e2a4 | dùng |
| down_v1 | nano | 3 | 01a1aae6-5644-708e-b990-b9969dba326c | dùng |
| down_v2 | nano | 3 | 01a1aae7-c08f-7709-af34-9969a015de54 | bỏ |
| down_v3 | pro | 9 | 01a1aae9-3119-77a4-9c91-67e28953f16d | bỏ |
| down_v4 | nano | 3 | 01a1aaea-2bb0-737a-89a0-332f327cfa4c | bỏ |

Ngựa Ô và Xích Thố không tốn credit (tô lại màu bằng script). Số dư sau khi xong: 282.

## Còn để ngỏ

- Ngựa dài ~115–121 px. STYLE §3 ghi ~140; dáng chibi đầu to nên ngắn hơn. Nếu cần dài hơn thì phải làm lại ảnh gốc
  (điểm yên vẫn giữ (80, 58) được).
- Lớp phủ `_down_fg` cần code client (xem mục Thứ tự vẽ).
