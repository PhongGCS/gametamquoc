# UI kit — Đợt 2 (nhánh H) — 2026-11-05

Toàn bộ vẽ bằng script (Pillow + numpy, siêu lấy mẫu 4× rồi thu nhỏ kiểu BOX), **0 credit AI**.
Chỉ nằm ở `art/ui/`, **chưa copy vào client**.

- Sinh lại ảnh: `/opt/homebrew/bin/python3.14 art/ui/tools/make_ui.py`
- Kiểm tra + preview: `/opt/homebrew/bin/python3.14 art/ui/tools/check_ui.py` (in số liệu, ghi `test_9slice.png`, `preview_ui.png`, `preview_ui_50pct.png`)

Kích thước theo đơn vị logic của client (viewport 1280×720, `stretch/mode=canvas_items`) — tức là bản 1x.

## Bảng file

| File | Kích thước | 9-slice / 3-slice (trái/trên/phải/dưới, px) | Dùng trong client |
|---|---|---|---|
| `ui_panel.png` | 128×128 | **32 / 32 / 32 / 32** | Khung cửa sổ gỗ + giấy cổ (hội thoại NPC, bảng tiêu đề trên nền giấy, chữ `#2A1A12`). `NinePatchRect` hoặc `StyleBoxTexture` (`texture_margin_* = 32`, `content_margin ≈ 22`). Lòng giấy bắt đầu từ px 18.5 tính từ mép. |
| `ui_panel_dark.png` | 128×128 | **32 / 32 / 32 / 32** | (thêm) Cùng khung gỗ, lòng `#1E1612` 90% — thay `StyleBoxFlat` của `base_panel.gd` (`UI_PANEL`) và `PlayerFrame`/`TargetFrame` trong `hud.gd`. |
| `ui_button_normal.png` | 192×64 | **24 / 24 / 24 / 24** | Theme `Button/normal` (+ `hover`: dùng normal với `modulate` sáng ~1.1 hoặc giữ nguyên) trong `game.gd::_make_theme()`. Chiều cao tối thiểu 48 (UI.btn đang dùng 52 → OK). |
| `ui_button_pressed.png` | 192×64 | **24 / 24 / 24 / 24** | `Button/pressed` — gỗ tối, viền vàng sáng `#FFD34D`, bóng lún phía trên. Gợi ý dịch chữ xuống 1–2 px. |
| `ui_button_disabled.png` | 192×64 | **24 / 24 / 24 / 24** | `Button/disabled` — xám khóa `#6E6A62`. Chữ nên dùng `#D8D2C4` viền `#2A1A12` (màu `UI_LOCKED` hiện tại sẽ chìm trên nền xám). |
| `ui_joy_base.png` | 200×200 | — | Đế joystick (`joystick.gd`, `BASE_R=100`). Vẽ tâm tại `_center`; lòng đã mờ sẵn (~59%), vành đục. Client đang tự nhân alpha 0.55/0.85 → nếu muốn giữ hiệu ứng, dùng `modulate.a` 0.75/1.0. |
| `ui_joy_knob.png` | 90×90 | — | Núm joystick (`KNOB_R=45`), vẽ tâm tại `_center + _knob`. |
| `ui_skill_btn.png` | 120×120 | — | Nút kỹ năng/đánh (`touch_button.gd`). Lỗ trong bán kính **44 px** (tâm 60,60) = chỗ đặt icon `skill_<id>.png` 88×88 (client dùng `ir = r*0.78` ≈ 44 ở 120 → khớp). Client hiện dùng kích thước 100 (kỹ năng), 144 (đánh), 70 (bình máu/nội lực/ngựa) → scale texture, không cần 9-slice. Khóa: `modulate` xám (0.45). |
| `ui_skill_cd.png` | 120×120 | — | Lớp phủ hồi chiêu: đĩa `#1E1612` alpha 70%, bán kính 44 (phủ đúng lỗ icon). Cách dùng: `TextureProgressBar` với `texture_progress = ui_skill_cd.png`, `fill_mode = FILL_CLOCKWISE` (5), `radial_initial_angle = 0` (12 giờ), `value = cd_frac*100`; hoặc trong `_draw()` vẽ polygon quạt như hiện tại với UV lấy từ texture. Chữ số giây vẽ đè lên (`#FFD34D`, viền `#2A1A12`). |
| `ui_bar_hp_frame.png` | 256×24 | **3-slice ngang: 12 / 0 / 12 / 0** (không giãn dọc) | Khung thanh máu. Vùng trong (máng tối): x 12 → w−12, y 4 → 20 (cao 16, khớp `hud.gd` thanh HP 16 px). |
| `ui_bar_hp_fill.png` | 32×16 | Kéo giãn ngang tự do (mọi cột giống nhau, lề 0) | Phần đổ máu `#D9433A`. Đặt tại (12,4) của frame, rộng = (frame_w − 24) × tỉ lệ. Dùng `TextureProgressBar` (`texture_under`=frame, `texture_progress`=fill, `stretch_margin_left/right=12` cho frame, `texture_progress_offset=(12,4)`) hoặc `draw_texture_rect`. |
| `ui_bar_mp_frame.png` | 256×22 | **3-slice ngang: 12 / 0 / 12 / 0** | Khung nội lực. Vùng trong: x 12 → w−12, y 4 → 18 (cao 14). |
| `ui_bar_mp_fill.png` | 32×14 | Kéo giãn ngang tự do | `#3A7FD9`, đặt tại (12,4). |
| `ui_bar_exp_frame.png` | 256×16 | **3-slice ngang: 8 / 0 / 8 / 0** | Khung kinh nghiệm (mảnh, không có đinh). Vùng trong: x 4 → w−4, y 4 → 12 (cao 8). |
| `ui_bar_exp_fill.png` | 32×8 | Kéo giãn ngang tự do | `#E8C547`, đặt tại (4,4), rộng = (frame_w − 8) × tỉ lệ. |
| `ui_avatar_chien.png` | 128×128 | — | Khung tròn + chân dung Mãnh Tướng (nền đỏ son). Vòng chân dung bán kính 48. `hud.gd::PlayerFrame` đang vẽ avatar tròn r≈46 tại (56,56) → vẽ texture 96×96 tại (8,8) hoặc 104×104 tùy. Huy hiệu cấp (Lv) client tự vẽ đè góc dưới-phải. |
| `ui_avatar_muu.png` | 128×128 | — | Quân Sư (nền lam `#3A6EA5`). |
| `ui_avatar_cung.png` | 128×128 | — | Thần Xạ (nền lục `#3E8E4E`). |
| `ui_logo.png` | **768×320** | — | Logo màn hình đăng nhập (`login.gd`) / màn hình chờ. Dòng chính **英雄三國** (LXGW WenKai TC Medium, làm đậm + mép mực loang, vàng `#FFD34D`/`#E8C547`, viền đỏ son `#B8322A`, viền ngoài `#2A1A12`, vát sáng/tối + bóng đổ) và dải lụa đỏ son có dòng phụ **ANH HÙNG TAM QUỐC** (Be Vietnam Pro Bold, vàng viền nâu). Vùng có hình: bbox (30,7)–(743,295). Dùng `TextureRect` `stretch_mode=KEEP_ASPECT_CENTERED`; dòng chính đọc rõ cả ở 200 px; dòng phụ rõ từ ~336 px (xem `logo_test_sizes.png`; preview HUD dùng 336×140). Bỏ ấn triện cũ. |

Avatar: cắt đầu từ ô đầu tiên (đi xuống, frame 0) của `art/buoc2/sprites/hero_{chien,muu,cung}_nam_down@2x.png` (vùng 64,38–194,168 → thu 112 px), 0 credit. Chỉ có bản nam; bản nữ làm sau nếu cần (đổi tên file sheet là xong).

Ảnh phụ (không phải asset game): `test_9slice.png` (kéo giãn thử), `logo_test_sizes.png` (logo 768/336/200 px), `preview_ui.png` (khung điện thoại 1280×720), `preview_ui_50pct.png`.

## Font (tất cả SIL OFL 1.1 — bản sao font + `OFL.txt` để cạnh nhau trong `art/ui/fonts/`)

| Font | File | Nguồn | Dùng cho |
|---|---|---|---|
| **LXGW WenKai TC** Medium | `fonts/lxgwwenkaitc/LXGWWenKaiTC-Medium.ttf` + `OFL.txt` (© 2022-2026 The LXGW WenKai Project Authors) | `github.com/lxgw/LxgwWenkaiTC` (`fonts/TTF/`; repo không có bản Bold, Medium là đậm nhất) | **Dòng chính 英雄三國 — cả 4 chữ** (bản đang dùng) |
| **Ma Shan Zheng** Regular | `fonts/mashanzheng/MaShanZheng-Regular.ttf` + `OFL.txt` (© 2018 The Ma Shan Zheng Project Authors) | `raw.githubusercontent.com/google/fonts/main/ofl/mashanzheng/` | Phương án 1 (đã thử, không chọn) — còn giữ trong script: `LOGO_MODE=mashan` |
| **Zhi Mang Xing** Regular | `fonts/zhimangxing/ZhiMangXing-Regular.ttf` + `OFL.txt` (© 2018 The Zhi Mang Xing Project Authors) | `raw.githubusercontent.com/google/fonts/main/ofl/zhimangxing/` | Không dùng (cũng thiếu 國) |
| **Be Vietnam Pro** Bold | `fonts/bevietnampro/BeVietnamPro-Bold.ttf` + `OFL.txt` (© 2021 The Be Vietnam Pro Project Authors) | bản đã có sẵn trong `client/assets/fonts/` (google/fonts) — chỉ sao ra đây để lưu kèm logo | Dòng phụ ANH HÙNG TAM QUỐC; chữ trong ảnh preview |

**Chọn font cho 英雄三國 — phương án nào thắng và vì sao**

1. *Phương án 1 — Ma Shan Zheng + 國 ghép (0 credit)*: Ma Shan Zheng / Zhi Mang Xing là font **giản thể**, thiếu 國 (kiểm `has_glyphs`). Lần ghép đầu (囗 + 或) bị art director từ chối: 囗 của font có nét đáy rất nặng, 或 nhỏ và lệch lên trên. Lần ghép thứ hai lấy **khung ngoài của 回** (tách bằng flood-fill thành phần liên thông), đặt 或 chiếm 86% lòng khung, bù độ đậm nét → đọc được ở 768 và 336 px, nhưng ở **200 px** 國 vẫn thành một khối nhòe, và 或 vẫn lệch lên vì lòng khung của font lệch trên. → **Không đạt.** Code vẫn giữ (`LOGO_MODE=mashan`).
2. *Phương án 2 — LXGW WenKai TC (0 credit)* ✅: có **國 phồn thể gốc** (thiếu 0/4 glyph). Dùng cho **cả 4 chữ** (không trộn với Ma Shan Zheng). Vì khải thư mềm, ít chất bút lông, script bù bằng: làm đậm nét 1.5 px, **mép mực loang/bút khô** (nhiễu tần thấp + cao trên mặt nạ đã làm mờ, `_ink_rough`), viền đỏ son dày hơn (6.5 px, cũng có mép loang), viền ngoài 4 px, bóng đổ đậm hơn (65%, lệch 6,9). Đọc rõ ở 768, 336 và 200 px (xem `logo_test_sizes.png`, nền tối và nền cỏ). → **Chọn.**
3. *Phương án 3 — nano-banana*: không cần, **0 credit**.

Không còn dùng font hệ thống macOS nào (đã bỏ SignPainter cho logo và Songti cho ấn triện).

## Kiểm tra (số liệu từ `check_ui.py`)

**Kích thước**: tất cả đúng như bảng trên (joy 200/90, skill 120, avatar 128, mọi file RGBA nền trong suốt).

**9-slice** (cắt theo lề rồi kéo giãn thử 2–3 cỡ; `corner_diff` = sai khác lớn nhất của 4 góc so với ảnh gốc; `edge_dev` = độ lệch giữa các cột/hàng trong dải sẽ bị kéo giãn, 0 = kéo không méo):

| File | Lề | edge_dev x / y | Cỡ thử → corner_diff |
|---|---|---|---|
| ui_panel | 32/32/32/32 | 0 / 0 | 128×128, 420×140, 260×380 → 0 |
| ui_panel_dark | 32/32/32/32 | 0 / 0 | 380×118, 200×300 → 0 |
| ui_button_normal | 24/24/24/24 | 0 / 0 | 120×52, 300×64, 192×96 → 0 |
| ui_button_pressed | 24/24/24/24 | 0 / 0 | 120×52, 300×64 → 0 |
| ui_button_disabled | 24/24/24/24 | 0 / 0 | 120×52, 300×64 → 0 |
| ui_bar_hp_frame | 12/0/12/0 | 0 / — | 140×24, 420×24 → 0 |
| ui_bar_mp_frame | 12/0/12/0 | 0 / — | 140×22, 420×22 → 0 |
| ui_bar_exp_frame | 8/0/8/0 | 0 / — | 140×16, 420×16 → 0 |

Khung panel dùng "mặt cắt" chỉ phụ thuộc khoảng cách tới mép (vân gỗ chạy dọc theo cạnh, mối ghép chéo 45° ở góc) và nẹp đồng nằm trọn trong ô góc 32×32 → kéo giãn cỡ nào cũng sạch.

**Bảng màu §6** (chỉ tính px đục alpha ≥ 250): mọi px hoặc là màu §6 / bóng-sáng theo quy tắc §5 (lệch ≤ 12), hoặc là pha trộn khử răng cưa giữa 2 màu đó. **Px lệch thật sau khi loại AA = 0.00% ở mọi file.** Tỉ lệ trúng chính xác màu gốc: panel 68%, panel_dark 58%, button 55–79%, joy 58–63%, skill 28% (lòng là bóng §5 của gỗ), bar frame 81–88%, fill 50% (50% còn lại là dải sáng/bóng §5), logo 63%, khung avatar 62% (chân dung lấy nguyên từ sheet đã duyệt nên không tính).
Màu ngoài bảng UI nhưng có trong §6: `#FFD34D` (tiêu đề/viền nút nhấn), `#FFF6C8` + `#C9873A` (vát sáng/tối chữ logo, đinh đồng), `#A0703A` (dải sáng nút), `#B8322A`/`#3A6EA5`/`#3E8E4E` (nền avatar theo hệ), `#D8D2C4` (gợi ý chữ nút khóa).
Bóng của giấy cổ quanh mép panel là gradient theo khoảng cách (texture giấy được phép cho UI, §5).

**Logo – glyph**: kiểm tự động bằng `has_glyphs()` (so ảnh glyph với .notdef/rỗng): LXGW WenKai TC thiếu 0/4 (英雄三國); Be Vietnam Pro Bold đủ toàn bộ "ANH HÙNG TAM QUỐC" (thiếu 0); Ma Shan Zheng / Zhi Mang Xing thiếu 國. Ảnh thử độ đọc 3 cỡ: `logo_test_sizes.png` (768 / 336 / 200 px, trên nền tối và nền cỏ). Xem phóng to: "HÙNG" có dấu huyền trên Ù, "QUỐC" có mũ + dấu sắc trên Ố, đúng vị trí. Bảng màu logo: lệch thật sau AA = 0.00%.

**Preview**: `preview_ui.png` (1360×780 = màn 1280×720 + viền máy) và `preview_ui_50pct.png`: nền cỏ + đường đất + giếng, đèn, nhà (art/map), hero Mãnh Tướng; khung người chơi (panel_dark 390×136, avatar, HP/MP/EXP), logo, joystick, nút Đánh 144 + 4 nút kỹ năng 100 (1 nút đang hồi chiêu 60%, "4s"), cửa sổ giấy 380×300 với 3 nút 3 trạng thái. Vị trí nút lấy đúng theo `hud.gd::_layout()`.

## Còn mở / gợi ý cho lập trình

1. **Logo**: WenKai là khải thư (chữ chân phương), chất "bút lông" chỉ được giả lập bằng mép mực loang. Nếu art director muốn nét thư pháp phóng khoáng hơn: một lần nano-banana (~3 credit, chưa dùng) cho dòng 英雄三國 rồi tô lại theo bảng màu + cùng lớp viền.
2. **Khung người chơi**: viền panel dày 18 px nên `PlayerFrame` 380×118 hơi chật; preview dùng 390×136. Đề nghị client nâng chiều cao lên ~136 hoặc dùng panel_dark chỉ cho nền + giữ bố cục cũ.
3. **Nút kỹ năng thứ 4** ở `hud.gd` (offset (80,−175) quanh tâm vs.x−110) tràn mép phải ở 1280 px (thấy rõ trong preview) — vấn đề bố cục client, không phải asset.
4. Chỉ có bản 1x. Nếu cần sắc nét trên màn hình mật độ cao, chạy lại script với hệ số nhân (đã vẽ bằng vector + siêu lấy mẫu, nâng @2x dễ).
5. Chưa có `ui_button_hover` riêng (dùng normal sáng hơn bằng modulate) và chưa có avatar bản nữ.
