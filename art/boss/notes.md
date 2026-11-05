# Boss Trình Viễn Chí — `boss_trinh_vien_chi` (xong 2026-11-05)

Theo YEU_CAU_SPRITE §2 (boss, ô 256, thêm hàng skill), STYLE_GUIDE §3 (cao ~200 px, đầu to, vai rất rộng), §4 viền, §6 hàng "Boss Trình Viễn Chí", §7 animation.

## File giao
- `client/assets/sprites/boss_trinh_vien_chi_{down,up,side}.png`: bản 1x, ô 256, sheet 2048×1536.
- `art/boss/sprites/`: bản 1x + `@2x` (ô 512) + GIF từng hàng trong `sprites/preview/`.
- Mỗi sheet có 8 cột × 6 hàng. Hàng khớp `BOSS_ROWS` (client/scripts/sprite_sheet.gd); ô thừa để trống.

| Hàng | Frame | fps | Nội dung |
|---|---|---|---|
| 0 idle | 4 | 10 | thở, nhấp nhô 3 px, tay lắc nhẹ |
| 1 walk | 6 | 10 | bước nặng: nhấc chân 10 px, thân nhún 5 px |
| 2 attack | 6 | 12 | giơ chùy lên sau đầu (1-2, anticipation) → bổ (3) → **frame 4 trúng đòn**: chùy đập xuống đất cạnh chân (down/up) hoặc chĩa ra trước (side) → thu về |
| 3 hurt | 2 | 10 | giật lùi, nén thân |
| 4 die | 6 | 10 | loạng choạng → đổ nghiêng → nằm, chùy rơi nằm ngang; giữ frame cuối |
| 5 skill (đập đất) | 8 | 10 | 0 thủ thế · 1 nhún lấy đà · 2 giơ chùy cao · 3 bật lên (đỉnh) · 4 lao xuống bổ · **5 chạm đất** (nén thân) · 6 dư chấn · 7 đứng dậy |

Bụi và nứt đất của skill **không** nằm trong sheet: đó là VFX riêng `fx_boss_slam`. Nên phát VFX ở frame 5 của hàng skill.

## Cách làm
1. **Ảnh gốc (Meshy):**
   - Có 3 hướng + chùy (`source/raw/`, prompt trong `source/prompts/`).
   - Down v1 (nano-banana) bị quay 3/4, mặt kiểu tả thực, nên đã bỏ. Dùng **down v2** (nano-banana-pro, tham chiếu style `buoc1/.../hero_chien_nam_v2_armorfix.png`).
   - **Up v1** (pro) lấy down v2 làm tham chiếu.
   - Hướng ngang:
     - side v1 nhắm mắt, có 2 tay;
     - side v2 ra lại ảnh nhìn thẳng;
     - **side v3** (pro, chỉ lấy side v1 làm tham chiếu) được chọn: mắt đỏ, nút khăn ở sau gáy, 1 tay.
   - **Chùy** `mace_v1` (nano-banana): chùy gai đồng thau, cán gỗ quấn da.
2. **Tách nền:** `tools/cutout_src.py`, bản sao của `art/tools/cutout_src.py` có trỏ lại đường ra. Kết quả gồm `work/rgba/` và ảnh lưới `work/grid_*.png`.
3. **Rig cutout Skeleton2D:**
   - Spec: `specs/boss_trinh_vien_chi.py`.
   - Bộ phận:
     - down / up: đầu, thân (gồm áo choàng), 2 giáp vai, 2 tay, 2 chân, chùy;
     - side: đầu, giáp vai, tay gần, tay xa (bản sao tối màu), 2 chân, chùy.
   - Giáp vai nằm trên xương riêng, xoay theo 28% góc tay (tối đa 40°), nên khi giơ tay giáp nhấc lên theo.
   - Tô bù:
     - inpaint gốc tay (sau giáp vai) và cổ;
     - mảng áo choàng phẳng sau 2 tay ở down: lộ ra khi tay vung;
     - mảng giáp phẳng sau tay ở side.
   - Phối cảnh: khi bổ về phía camera, tay và chùy được co ngắn theo chiều dài (sy 0.8–0.9).
4. **Công cụ riêng** (`tools/`, `godot/`), sao từ `art/rig`, không sửa bản dùng chung:
   - `rig_build.py`: CELL4 = 1024, FEET4 = (512, 984), HEIGHT4 = 784 (boss 200 px).
   - `preview_py.py`: canvas 1024.
   - `assemble.py`: `--cell 256`, 8 cột.
     - Thêm bước **giữ chân trên mặt đất**: frame nào có mũi giày hoặc thân chúi quá đáy pivot thì đẩy cả frame lên, tối đa 4.5 px ở 1x.
     - Đó là các frame side walk/attack/skill và die nằm.
   - `godot/render.gd`: viewport 1024.
   - `render.sh`: image docker `hero-rig-render`, project `art/boss/godot`.
   - Kèm `overlay.py`, `bbox.py`, `zoom.py`, `contact.py`, `check.py`, `preview_scene.py`.
5. **Chạy:**
   - `sh art/boss/run_py.sh`: render Python để xem nhanh, ra `work/sheet_py/`.
   - `sh art/boss/run_py.sh godot`: bản giao, ra `sprites/`.

## Kiểm tra §10 (`tools/check.py`)

| Mục | Kết quả |
|---|---|
| Màu ngoài bảng §6 | **0** điểm ảnh, cả 3 hướng, 1x và @2x |
| Chiều cao idle | **200–203 px**. Rộng: down 177, up 169, side 141 |
| Đáy (pivot) | **y = 247** (cách đáy ô 8 px) ở mọi frame đứng |
| Chạm mép ô | 0 frame |
| Mảnh rời | 0 |
| IoU Godot / Python | ≥ **0.9997** (min: down 0.9998, up 0.9999, side 0.9997) |

Đáy y = 247 không áp dụng cho các frame sau:
- frame nhảy của skill;
- die nằm (người nằm được nhấc lên giữa ô);
- walk down/up khi chân phải nhấc: chân trái trong ảnh gốc vẽ cao hơn, nên đáy là 239.

Preview:
- `preview_boss_1x.png` và `preview_boss_50pct.png`: frame chính từng hàng × 3 hướng trên `map/sprites/terrain_grass.png`, có hero Mãnh Tướng (ô 128) bên trái để so tỉ lệ;
- GIF từng hàng trong `sprites/preview/`.

## Task Meshy

| Ảnh | Model | Task id |
|---|---|---|
| boss_down_v1 (bỏ) | nano-banana | 01a1aabd-7ac8-703b-999c-81a4322af8ab |
| **boss_down_v2** | nano-banana-pro | 01a1aabe-1503-7678-9c59-98343836a314 |
| **boss_up_v1** | nano-banana-pro | 01a1aabe-b689-74c3-b2d6-2aa09796e1b9 |
| boss_side_v1 (bỏ) | nano-banana-pro | 01a1aabe-b694-710e-8cd3-47705fd77748 |
| boss_side_v2 (bỏ) | nano-banana-pro | 01a1aabf-9a1e-71bc-b12b-3ecfe8590400 |
| **boss_side_v3** | nano-banana-pro | 01a1aac0-9f1b-7775-9eaa-a4a249305a88 |
| **mace_v1** | nano-banana | 01a1aac1-5958-77dc-bbfb-fcea6df38736 |

**Credit:** khoảng **49–51** (2 × nano ≈ 3 + 5 × pro ≈ 9). Số dư tài khoản 385 → 336.

Trường `credits_spent` trong các file .json bị đội lên, vì nó tính bằng chênh lệch số dư khi các agent khác chạy song song trên cùng tài khoản.

## Hạn chế / còn mở
- Ảnh down hơi quay 3/4: chân trái cao hơn chân phải, nên đáy frame walk lúc chân phải nhấc là 239 thay vì 247.
- Tay sát thân trong ảnh gốc. Khi vung tay, chỗ trống được tô bằng mảng áo choàng hoặc giáp phẳng. Ở 1x thì ổn, phóng to vẫn thấy mảng phẳng.
- Hướng ngang khi giơ chùy lên cao: gốc tay (phần inpaint) hiện thành khối vai vuông phía sau.
- Hướng up: đòn bổ ra trước (xa camera) nên chùy phần lớn bị thân che (giống hero).

## Đợt 3 — chỉnh sửa (2026-11-05)

Yêu cầu: vẽ lại ảnh gốc down/side với tay tách khỏi thân, để vung tay không lộ mảng phẳng và vai hướng side không vuông.

### Ảnh mới đã thử (không dùng ảnh nào)

| Ảnh | Model | Task id | Kết quả |
|---|---|---|---|
| boss_down_v3 | nano-banana | 01a1ab06-38c0-7495-beb4-6e9e7080602e | T-pose, bàn tay xoè, vai nhỏ đi — bỏ |
| boss_down_v4 | nano-banana | 01a1ab06-c3e4-702a-9322-370f9bc3c5ac | gần như y hệt v2: tay vẫn áp vào áo choàng, không hở — không đổi |
| boss_side_v4 | nano-banana | 01a1ab06-38b4-75c4-b99d-f45f395d8994 | giống hệt v3 — bỏ |
| boss_side_v5 | nano-banana | 01a1ab06-c483-73ab-9195-b5129c0716e6 | mọc thêm tay thứ 3 chĩa ra trước — bỏ |
| boss_side_v6 | nano-banana-pro | 01a1ab07-3807-7343-a724-bf1e0d59c981 | vẫn 3 tay — bỏ |

Credit đợt này: 4 × nano + 1 × pro ≈ **21** (trần 24). Số dư 282 → 258; số đó gồm cả agent khác chạy song song.

Hết ngân sách nên không thử thêm. Ảnh gốc giữ nguyên down_v2 / up_v1 / side_v3.

### Sửa bằng rig
- **Down:** mảng áo choàng sau 2 tay không còn tô phẳng. Nay dùng inpaint chỉ lấy màu từ phần áo choàng lộ ra dưới nắm tay. Đây là tuỳ chọn mới `src_poly` trong bản sao `tools/rig_build.py`. Khi vung tay, áo choàng hiện liền với nếp gấp và bóng của chính nó, không còn tấm ván cam viền thẳng.
- **Side:**
  - giáp vai gắn cứng vào tay gần, xoay quanh tâm giáp (điểm xoay (355, 485));
  - vai dưới giáp được tô bù màu giáp;
  - tay xa (bản sao tối) giơ thấp hơn trong skill.
  - Khi giơ chùy, vai tròn xoay theo, hết khối vuông sau vai.
- Góc chùy hướng side ở attack #1–2 và skill #2–3 được chỉnh lại để không chạm mép trái.

### Kiểm tra lại (`tools/check.py`)

| Mục | Kết quả |
|---|---|
| Màu ngoài bảng | 0 |
| Chiều cao idle | 200–203 px |
| Đáy frame đứng | y = 247 |
| Chạm mép | 0 |
| Mảnh rời | 0 |
| IoU Godot / Python | min down 0.9998, up 0.9999, side 0.9998 |

Đã chép lại 3 sheet 1x vào client; preview và GIF đã cập nhật.
