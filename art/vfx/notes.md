# VFX kỹ năng (Đợt 2, nhánh G) — 18 hiệu ứng `fx_*`

Vẽ hoàn toàn bằng script Python (procedural: nét, đốm sáng, nhiễu, đa giác). **Không dùng Meshy / API ảnh (0 credit).**
Theo `docs/YEU_CAU_SPRITE.md` §5 và `docs/STYLE_GUIDE.md` §4 (VFX không viền), §6 (màu nguyên tố), §7 (anticipation → đỉnh → tắt dần).

## Bảng hiệu ứng

Mọi file là **1 hàng**, rộng = số frame × ô. FPS = **12** (mặc định của client, không cần `sprites.json`).
Neo: client (`fx.gd` → `SpriteSheets.draw_fx`) vẽ **tâm ô** tại điểm neo, blend **cộng sáng (ADD)**.
- **chân** = tâm ô đặt đúng chân người dùng / điểm đích (hiệu ứng mặt đất).
- **thân** = tâm ô = chân + (0, −48) → trong ô 192 chân nằm ở y = 144, trong ô 96 tâm là ngực.
- **đạn** = tâm ô bay từ người dùng tới mục tiêu, ảnh hướng sang phải, game tự xoay; phát lặp.

| File | Ô | Frame | Thời lượng | Neo | Lặp | Nguyên tố (lõi / chính / viền) |
|---|---|---|---|---|---|---|
| `fx_slash` | 192 | 5 | 0,42 s | thân, +46 px theo hướng đánh, **xoay theo hướng** | – | Chém `#FFFFFF / #FFE2B0 / #C9873A` |
| `fx_hoanh_tao` | 256 | 8 | 0,67 s | chân người dùng | – | Chém |
| `fx_dot_kich` | 192 | 6 | 0,5 s | thân mục tiêu; **có hướng, vẽ lướt sang phải (+x)**, client xoay theo hướng đánh. Điểm va chạm (mục tiêu) = **tâm ô (96,96)**; vệt lướt + bụi phía sau (x≈10–92), tia va chạm phía trước (x≈96–184) | – | Chém |
| `fx_thiet_bich` | 192 | 8 | lặp 0,67 s (game giữ 1,2 s) | thân, bám người dùng | ✔ | Buff vàng `#FFF6C8 / #FFD34D / #C9873A` |
| `fx_ba_vuong` | 384 | 10 | 0,83 s | chân người dùng | – | Lửa `#FFF1B0 / #FF7A2A / #B8321A` |
| `fx_phu_chu` | 64 | 4 | lặp | đạn | ✔ | Buff vàng |
| `fx_hoa_ke` | 256 | 10 | 0,83 s | chân điểm đích | – | Lửa |
| `fx_loi_kich` | 128×256 | 6 | 0,5 s | chân mục tiêu = tâm ô (y=128); sét từ mép trên xuống | – | Sét `#FFFFFF / #8FD3FF / #3A6EA5` |
| `fx_hoi_xuan` | 192 | 8 | 0,67 s | thân, bám người dùng | – | Hồi máu `#F0FFE0 / #7EE07E / #2E8B57` |
| `fx_bat_tran` | 384 | 12 | 1,0 s | chân điểm đích; vòng 8 quẻ bát quái + tâm là lưới "井" xoay ngược và lõi sáng trơn (**không có thái cực đồ** — biểu tượng thời Tống, bối cảnh Hán) | – | Trận pháp `#F4E6FF / #B36BFF / #5A2E8F` |
| `fx_arrow` | 64×16 | 1 | – | đạn | ✔ | Tên/gió `#E8FFFF / #6FE3FF / #2A8FA8` |
| `fx_lien_tien` | 192 | 4 | lặp | đạn | ✔ | Tên/gió |
| `fx_tien_vu` | 256 | 8 | 0,67 s | chân điểm đích | – | Tên/gió |
| `fx_ung_nhan` | 192 | 8 | lặp 0,67 s (game giữ 1,2 s) | thân, bám người dùng | ✔ | Tên/gió |
| `fx_xuyen_van` | 192 | 6 | lặp | đạn | ✔ | Tên/gió |
| `fx_hit` | 96 | 4 | 0,33 s | thân mục tiêu | – | Chém |
| `fx_levelup` | 192 | 12 | 1,0 s | thân (chân y=144), cột sáng lên tới mép trên, chữ 升 trên đầu | – | Buff vàng |
| `fx_boss_slam` | 384 | 8 | 0,67 s | chân boss; **frame 0 = lúc chạm đất** (server phát fx sau 500 ms = frame 5 của hàng skill) | – | Đất `#F3DFA8 / #C9A35A / #6B4A22` |

Bản `@2x` (cùng tên + `@2x`) nằm ở `art/vfx/sprites/` để lưu trữ; chỉ bản 1x được chép vào `client/assets/sprites/`.

## Màu

Mỗi hiệu ứng chỉ dùng 5 màu: viền tối, highlight của viền tối, màu chính, highlight màu chính, lõi
(highlight theo đúng công thức §5 trong `palette_from_style_guide()`). Bậc màu chọn theo độ sáng năng lượng;
độ mềm của glow nằm ở **alpha**, nên RGB luôn đúng bảng màu tuyệt đối (không cần snap/ΔE).

Lưu ý: client vẽ VFX bằng **cộng sáng** — trên cỏ sáng (`terrain_grass`) màu đỏ/tím bị kéo về vàng/trắng
(kênh xanh lá của cỏ đã cao). Đây là tính chất của blend ADD, không phải lỗi màu ảnh.

## Dựng lại

```bash
cd server-hero-tam-quoc
uv run --python 3.12 --with pillow --with numpy --with scipy \
  python art/vfx/tools/build_vfx.py            # cả 18 (≈75 s); hoặc thêm tên: build_vfx.py fx_hit fx_slash
for f in art/vfx/sprites/fx_*.png; do case "$f" in *@2x*) ;; *) cp "$f" client/assets/sprites/;; esac; done
```

- `tools/vfx_lib.py` — Canvas vẽ trường sáng 2x, bậc màu theo nguyên tố, render RGBA.
- `tools/effects.py` — 18 hàm vẽ (mỗi frame), bảng `EFFECTS` (ô, số frame, nguyên tố, neo, lặp).
- `tools/build_vfx.py` — xuất sprite 1x/@2x, kiểm tra, GIF preview, contact sheet, `preview/checks.json`.
- Chữ 升 dùng font hệ thống macOS `/System/Library/Fonts/STHeiti Medium.ttc`.

## Kiểm tra (2026-11-05, xem `preview/checks.json`, `preview/build.log`)

- Kích thước = frame × ô, số frame đúng §5: **18/18 đạt**.
- Bảng màu: **0** điểm ảnh (alpha>0) có RGB ngoài bộ `palette_from_style_guide()`; cũng 0 điểm ngoài 5 màu của nguyên tố.
- Mép ô: alpha lớn nhất trên viền ô ≤ 15/255 ở mọi file (đa số 0). Mỗi frame được làm mờ về 0 trong 4 px sát mép;
  trước bước này các hiệu ứng thường chỉ chạm mép ≤ 23/255 (glow rất mờ). Ngoại lệ có chủ ý: `fx_loi_kich` (sét từ trời
  xuống, mờ dần 10 px ở mép trên), `fx_levelup` (đỉnh cột sáng), `fx_boss_slam`/`fx_tien_vu` (đuôi bụi/tên).
- Lặp liền mạch (thiet_bich, ung_nhan, phu_chu, lien_tien, xuyen_van): chênh alpha trung bình frame cuối → frame đầu
  bằng chênh giữa hai frame liền kề (vd. thiet_bich 5,35 / 5,33) → không giật.
- Không quá đặc: alpha trung bình mỗi frame ≤ 0,34 (bat_tran, boss_slam lớn nhất); hiệu ứng trên thân ≤ 0,12.
- Preview: `preview/fx_<tên>.gif` (cộng sáng trên `terrain_grass` + `hero_chien_nam_down` ô đầu), `preview/contact_sheet.png`.

## Việc còn mở

- Vòng tròn vùng đánh vẽ **tròn thật** (khớp bán kính trúng đòn của server, giống bản procedural cũ), không ép dẹt phối cảnh.
- Blend ADD trên cỏ sáng làm đỏ/tím ngả vàng/trắng — phía client đang xử lý.
- `fx_lien_tien` giữ 3 mũi tên (đã chốt).

## Sửa đổi 2026-11-05 (art director duyệt)

- `fx_dot_kich` vẽ lại thành hiệu ứng có hướng (lướt sang phải), client sẽ xoay theo hướng đánh.
- `fx_bat_tran` bỏ thái cực đồ ở tâm, thay bằng lưới 井 + lõi sáng.
- Kiểm tra chạy lại: 18/18 đúng kích thước, 0 px lệch bảng màu; dot_kich viền ô 0/255 (trước làm mờ 20).
