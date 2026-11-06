# GĐ2 đợt C — NPC vùng 6 Kinh Châu / Xích Bích (nhánh npc_c), 2026-11-06

## Giao (1x đã chép `client/assets/sprites/`, không trùng tên; mục gộp: `sprites_entries.json`, 7 mục)
| File | Ai | Cầm (tay TRÁI màn hình) | Ghi chú |
|---|---|---|---|
| `npc_gia_cat_luong_down.png` | Gia Cát Lượng | quạt lông vũ trắng | đạo bào trắng ngà viền lam `#3A6EA5`, đai xanh đậm, ria + chòm râu nhỏ, mũ búi đen có dải sau gáy |
| `npc_trieu_van_down.png` | Triệu Vân (Dốc Trường Bản) | bế A Đẩu quấn tã vàng kem trước ngực | giáp bạc, mũ bạc chùm lông trắng, áo choàng xanh lục, thương chéo sau lưng (mũi trên vai phải + mũi dưới bên trái) |
| `npc_tu_thu_down.png` | Từ Thứ | cuộn thẻ tre | áo xám lam, khăn vấn xám lam, mặt buồn |
| `npc_dong_tu_long_trung_down.png` | Đồng tử Long Trung | quạt lò lá cọ tròn | búi 2 chỏm, áo vải nâu, quần nâu, dép rơm; **cao 80 px** (trẻ con, `height_px=80`) |
| `npc_bang_thong_down.png` | Bàng Thống (dùng lại vùng 7) | quạt lông đen | mặt xấu mũi to, mày rậm, râu lởm chởm, đạo bào xám đen |
| `prop_that_tinh_dan.png` + `_anim` | Thất Tinh Đàn | — | ô 512, pivot (256,504), vật 480×348; 3 tầng đất nâu viền đá, cầu thang giữa, lư hương đồng, 7 cờ xanh đen mỗi cờ 1 sao tròn (7 cờ = 7 sao Bắc Đẩu) |

NPC: ô 128, idle 4 + talk 4 (10 fps), pivot (64,120), 512×256 như `npc_luu_bi_down`. Prop anim: 2048×512 = 4 frame, gợi ý 6 fps
(cờ phấp phới: mặt cờ lệch dọc tăng dần từ cột cờ ra đuôi, cột cờ đứng yên; khói hương 3 cụm bay lên lặp liền). Frame 0 = file tĩnh.
`@2x` + GIF (`sprites/preview/`) chỉ trong nhánh.

## Cách làm (y `npc_b`, tool chép sang `tools/`, đổi đường dẫn)
1. 5 nano (`tools/gen1.sh`, ref style Lưu Bị, prompt `source/prompts/`). Cả 5 ra đồ cầm đúng bên ngay lần 1 → **không lật**.
2. `cutout_src.py` → `flatten.py`; rig `specs/params.py` + `npc_common.py` (thêm tham số `height_px` cho đồng tử).
3. Render Godot qua `render_locked.sh` (project `godot/`), đối chiếu Python.
4. Thất Tinh Đàn: nano v1 ra isometric góc chéo + 12 cờ → hỏng; v2 nano-pro (ref `prop_altar_zhang_jue`) nhìn thẳng chính diện, đạt.
   `tools/altar_prep.py` (xoá sợi khói AI vẽ, vẽ sao tròn lên 7 cờ) → `process_sprite.py --cell 512x512 --fit 480x0 --outline 2 --pivot-x center`
   → `tools/altar_anim.py` (anim 0 credit). Không chữ, không âm dương.

## Kiểm tra §10 (`tools/check.py`, `tools/check_purple.py`)
0 px ngoài §6 (1x, @2x) cả 5 NPC + prop + anim · cao idle#0 96 (đồng tử 80) · đáy y=119 mọi frame · prop đáy 503 mọi frame ·
không chạm mép, không mảnh rời · IoU Godot/Python min: gia_cat_luong 0,9998 · trieu_van 0,9998 · tu_thu 0,9999 · dong_tu 0,9998 · bang_thong 0,9998.
**Tím Độc #5A2E8F: 0 px** trên cả 7 file 1x (trước/sau = 0/0, không cần sửa).

## Credit (sổ `gear/credit_ledger.md`, K2:gd2-npc_c): **27 / 50** (6 nano + 1 pro). Vẽ lại 1 lần (Thất Tinh Đàn). Vùng 7 còn 23.

## Ảnh duyệt
`preview_npc_v6.png` (×2): hàng trên hero P1 | 5 NPC idle/talk; hàng dưới Thất Tinh Đàn 1x với hero + Gia Cát Lượng đứng trước, 4 frame anim.

## AD cần xem
- Gia Cát Lượng đội mũ búi đen nhỏ có dải sau gáy, KHÔNG phải luân cân (khăn lượn) như brief — vẫn nhận ra nhờ quạt lông + đạo bào trắng viền lam. Muốn đúng luân cân: vẽ lại 1 nano.
- Áo choàng Triệu Vân ép bảng ra xanh lục ngả lam-ngọc (teal) ở 1x.
- Thương Triệu Vân có 2 mũi (trên vai + dưới hông trái) — Meshy vẽ vậy, đọc như thương vác chéo.
- Mã quest dùng `trieu_van_truong_ban` (q6_06) còn file là `npc_trieu_van_down` theo brief — luồng chính map tên.
- Sao trên cờ là đĩa tròn kem (kiểu tinh đồ cổ), không phải sao 5 cánh.

---
# Vùng 7 — doanh trại Gia Manh Quan / Ích Châu (cùng nhánh) + sửa 2 món vùng 6

| File | Ai | Cầm (tay TRÁI màn hình) | Ghi chú |
|---|---|---|---|
| `npc_hoang_trung_down.png` | Hoàng Trung, lão tướng | cung lớn dựng đứng | râu dài + mày bạc, mũ đồng chùm đỏ, giáp xanh ngọc `#2E8B57`/`#236830` viền đồng, ống tên sau lưng |
| `npc_phap_chinh_down.png` | Pháp Chính | quạt xếp gập | áo văn quan lục đậm viền vàng đất, mũ văn quan đen, ria nhọn + chòm râu, mặt sắc |
| `npc_su_gia_luu_chuong_down.png` | Sứ giả Lưu Chương | hộp lễ vật sơn đỏ buộc dây vàng | áo quan nâu viền + đai vàng đất, mũ đen |
| `npc_gia_cat_luong_down.png` (ĐÈ) | Gia Cát Lượng | quạt lông | **đổi mũ búi → khăn lượn (luân cân) xanh đen 2 dải buông sau vai** |
| `npc_trieu_van_down.png` (ĐÈ) | Triệu Vân | A Đẩu | **thương còn 1 mũi** (trên vai) |

Cách làm: 3 nano (ref Lưu Bị) ra đúng bên ngay lần 1, không lật. Gia Cát Lượng: 1 nano sửa ảnh (ref = ảnh gốc v1, prompt
`npc_gia_cat_luong_fix.txt`, chỉ đổi mũ) → `raw/npc_gia_cat_luong_v2.png`, thân trùng v1 (IoU mask phần dưới cổ 0,99) nên giữ
params, chỉ nới đa giác đầu tới y 648 cho 2 dải khăn. Bản cũ: `work/rgba/npc_gia_cat_luong_v1.hat.png`.
Triệu Vân: `tools/spear_one_tip.py` xoá mũi thương dưới ngoài mép áo choàng + kẻ lại viền 6 px (bản cũ `work/rgba/npc_trieu_van_v1.2tips.png`).
Hoàng Trung: giáp xanh ngọc Meshy hơi xám bị flatten ép ra xám → `tools/fix_jade.py` tô lại 2 tông xanh ngọc §6.
§10: 0 px ngoài §6 (1x, @2x), cao 96, đáy 119, không chạm mép / mảnh rời; IoU min hoang_trung 0,9997 · phap_chinh 0,9999 ·
su_gia 0,9998 · gia_cat_luong 0,9998 · trieu_van 0,9999. Tím #5A2E8F: 0 px cả 5 (trước/sau 0/0; hộp lễ đỏ không bị đẩy sang tím).
Ảnh duyệt `preview_npc_v7.png` (hàng 1: 3 NPC mới; hàng 2: Gia Cát Lượng + Triệu Vân trước | sau). sprites_entries.json: 10 mục.
Credit vùng 7: 12 (4 nano). **Cả nhánh: 39 / 50.** Không vẽ lại lần nào.
AD xem: hộp lễ vật có nơ kiểu quà hiện đại (nhỏ, khó thấy ở 1x); Pháp Chính và sứ giả cùng kiểu mũ đen (phân biệt bằng màu áo).
