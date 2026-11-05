# Bước 2 — Đợt 1: 3 hero nam — duyệt có điều kiện, đã sửa 3 điểm

## Sửa sau review (2026-11-05)

1. **Walk xuống / lên** (`art/rig/anims_common.py`, dùng chung mọi hero): chân nhấc luân phiên 7 px và co ngắn 14%,
   thân nhún 3.5 px, xoay thân tối đa 1.5° (≤ 3°), tay đánh ngược chân (chân trái màn hình nhấc → tay phải vung ra trước).
   Vũ khí bù 60% góc tay để đao dài không quét.
2. **Mãnh Tướng hướng ngang**: đao ngả ra sau **40°**, lưỡi lộ rõ phía trên và sau vai, không bị đầu che
   (đã soát ở 50%). Các đòn attack / cast / die tính theo góc mới.
3. **Chân ngồi khi cưỡi**: 1 cặp chân vẽ vector (đùi dạng, gối gập, giày) — hình dáng chung cho mọi hero
   (`rig_build.RIDE_LEG_SHAPES`), có 2 dạng: trước/sau (`front`, lật cho chân phải) và ngang (`side`, chân xa tối 22%).
   Màu quần / giày lấy theo từng hero (`RIDE_COLORS` trong spec) — **chỗ tự quyết**: dùng chung cả màu thì quần trắng
   của Quân Sư thành sai nhân vật. Hông vẫn ở **(64, 106)**. Chỉ hiện ở hàng ride_*, chân đứng ẩn.

Đã copy 9 sheet 1x vào `client/assets/sprites/` (không copy @2x, không copy preview).
GIF duyệt nhanh: `review/` (walk xuống/lên và idle hướng ngang của Mãnh Tướng, ride_walk cả 3 hero × 3 hướng).

**Đo lại sau sửa:** 396/396 frame Godot khớp bản Python (IoU ≥ 0.9996); 0 frame chạm mép ô; 0 mảnh rời; 0 màu ngoài bảng §6.
**Không đo bằng máy (chỉ soát mắt):** độ mượt khi chạy lặp và việc "nhận ra đang cầm đao ở 50%".

**Đối chiếu tài liệu tham khảo** (`Claude-Code-Game-Studios/.claude`, chỉ đọc): có 2 chỗ khác docs/ dự án, theo docs/:
tên file `[category]_[name]_[variant]_[size]` → giữ `hero_<hệ>_<giới>_<hướng>.png` theo YEU_CAU_SPRITE;
texture lũy thừa 2 → sheet 768×1152 (6×9 ô 128) theo YEU_CAU_SPRITE / client.

---

Ngày: 2026-11-05 · Ảnh gốc: Meshy `nano-banana-pro` (image-to-image, tham chiếu ảnh chuẩn) ·
Animation: Godot 4.7.2 Skeleton2D (render trong Docker) · Hậu kỳ: `art/rig/assemble.py`

## Bàn giao

**`sprites/`** — 9 sheet + 9 bản `@2x`, đúng tên mà client đang đọc (`client/scripts/sprite_sheet.gd`):

| File | Kích thước | @2x |
|---|---|---|
| `hero_chien_nam_{down,up,side}.png` | 768×1152 (6 cột × 9 hàng, ô 128) | 1536×2304 |
| `hero_muu_nam_{down,up,side}.png` | 768×1152 | 1536×2304 |
| `hero_cung_nam_{down,up,side}.png` | 768×1152 | 1536×2304 |

**Số frame thực tế = đúng bảng YEU_CAU_SPRITE §1** (không khác): idle 4 · walk 6 · attack 6 (frame 4 trúng đòn) ·
cast 6 · hurt 2 · die 6 (giữ frame cuối) · gather 4 · ride_idle 4 · ride_walk 6. Ô thừa trong hàng để trống.
Tốc độ thiết kế: 10 fps, attack và cast 12 fps.

Xem thử: `preview_scene_1x.png` / `preview_scene_50pct.png` (idle · trúng đòn · nằm, trên mẩu nền chuẩn).
GIF chạy lặp từng hàng: `sprites/preview/<code>_<dir>_<anim>.gif` (81 file).

**Source:**
- `art/rig/godot/` — project Godot: `hero_*_nam_{down,up,side}.tscn` (Node2D › Skeleton2D › Bone2D › Sprite2D,
  AnimationPlayer 9 animation, key rời từng frame), `parts/` (texture bộ phận đã cắt và vẽ bù), `render.gd`.
- `art/rig/specs/hero_*_nam.py` — đa giác cắt, điểm xoay, vùng vẽ bù, keyframe attack/cast riêng từng hero.
- `art/rig/anims_common.py` — idle, walk, hurt, die, gather, ride (dùng chung).
- `source/prompts/*.txt` + `source/raw/*.json` — prompt, model, task id Meshy của từng ảnh (không có seed).

Chạy lại toàn bộ cho 1 hero:
```sh
sh art/rig/run_py.sh hero_chien_nam /tmp/x      # dựng rig + xem trước bằng Python (+ kiểm tra lỗi)
sh art/rig/render.sh hero_chien_nam              # Godot render từ .tscn (Docker image hero-rig-render)
uv run --python 3.12 --with pillow --with numpy --with scipy \
  python art/rig/assemble.py hero_chien_nam art/rig/godot/frames art/buoc2/sprites
```
Build image render một lần: `docker build -t hero-rig-render art/rig`.

## Toạ độ cần cho lập trình

- **Điểm hông khi cưỡi (hàng ride_idle, ride_walk): (64, 106) trong ô 128** — giống nhau cho cả 3 hero, cả 3 hướng.
  Ngựa chỉ cần đặt điểm yên trùng điểm này (pivot ô hero vẫn là giữa chân, cách đáy 8 px như các hàng khác).
- Pivot các hàng còn lại: giữa chân, cách đáy 8 px (kiểm tra tự động: frame idle đáy y = 119, cao 96 px).

## Cách làm

1. **Ảnh gốc mỗi hướng** (`source/raw/*_rig_v*.png`): tư thế dành cho rig — tay rời thân, tay không, chân hở —
   tạo bằng image-to-image từ ảnh chuẩn (Mãnh Tướng) hoặc từ ảnh hướng xuống của chính hero đó.
   Vũ khí và cuốc tạo riêng (`guandao_v1`, `feather_fan_v1`, `bow_v1`, `pickaxe_v1`).
2. **Cắt bộ phận** (đầu, thân, 2 tay, 2 chân, + miếng vai ở Mãnh Tướng hướng ngang) theo đa giác.
   **Vẽ bù phần bị che**: đoạn tay khuất dưới vai, đoạn chân khuất dưới vạt áo, cổ dưới cằm, phần thân sau cánh tay —
   tô phẳng bằng màu lấy mẫu tại chỗ, chỉ trong đường bao gốc; dọc mép cắt vẽ thêm nét #2A1A12.
   Mảnh rời nhỏ do đa giác cắt dính được trả về thân.
3. **Rig + animation** sinh `.tscn`; Godot render 4x (ô 512) → @2x (Lanczos, nới viền ngoài, mép sắc, ép màu §6) → 1x.
4. **Kiểm tra tự động** mọi frame: không chạm mép ô, không có mảnh rời, 0 màu ngoài bảng §6.
   Đối chiếu Godot với bản render Python cùng dữ liệu: 396/396 frame, IoU hình bao ≥ 0.9995, lệch màu TB 0.3/255.

Credit Meshy đợt này: 966 → 840 (tốn 126; 14 ảnh pro ≈ 9 credit/ảnh).

## Checklist §10

| | chien_nam | muu_nam | cung_nam |
|---|---|---|---|
| Đặt cạnh ảnh chuẩn: viền, bóng, độ đậm giống | ✅ | ✅ | ✅ |
| Màu trong bảng §6 (kiểm tra toàn bộ điểm ảnh, không chỉ 3 điểm) | ✅ 0 ngoài bảng | ✅ | ✅ |
| Nguồn sáng trên-trái | ✅ | ✅ | ✅ |
| Cao 96 px; pivot giữa chân, cách đáy 8 px | ✅ | ✅ | ✅ |
| Nền trong suốt sạch, không lem | ✅ | ✅ | ✅ |
| Không bóng dưới chân | ✅ | ✅ | ✅ |
| Đủ 9 hàng, đúng số frame; 3 hướng cùng số frame và cùng frame trúng đòn (4) | ✅ | ✅ | ✅ |
| Tên file đúng quy ước | ✅ | ✅ | ✅ |
| Xem ở 50% vẫn nhận ra nhân vật và hành động | ✅ | ✅ | ✅ |
| Xem chạy lặp (GIF) | ✅ | ✅ | ✅ |

## Câu hỏi đợt 1 — đã chốt

- Đao ngả ra sau: đồng ý, góc 35–45° (đang dùng 40°).
- Mũi tên và hào quang cast: VFX lo.
- Lật ảnh hướng ngang của Thần Xạ: chấp nhận.
- Chân ngồi khi cưỡi: đã làm (mục 3 ở trên).
- Copy vào client: đã copy 9 file 1x.
- Còn để ý (không chặn): Quân Sư và Thần Xạ ở hướng ngang có thân hơi xoay 3/4; walk hướng xuống/lên là nhấc chân, không sải bước (giới hạn của kiểu cắt bộ phận).
