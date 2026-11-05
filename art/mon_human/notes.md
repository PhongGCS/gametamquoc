# Quái người — `mon_son_tac` (Sơn Tặc) và `mon_khan_vang` (Lính Khăn Vàng)

Ngày 2026-11-05. Theo `docs/STYLE_GUIDE.md` (§3, §4, §6, §7, §10), `docs/YEU_CAU_SPRITE.md` §2, `docs/PROMPT_MESHY.md` (B, C, G1, G3).

## File giao

| File | Ghi chú |
|---|---|
| `sprites/mon_son_tac_{down,up,side}.png` + `@2x` | 768×640 (1x), ô 128, 5 hàng × 6 cột |
| `sprites/mon_khan_vang_{down,up,side}.png` + `@2x` | như trên |
| `sprites/preview/*.gif` | GIF từng hàng để xem chạy lặp |
| `preview_mon_human.png` | khung chính mỗi hàng, 3 hướng, trên nền `terrain_grass`, kèm 1 ô hero Mãnh Tướng để so tỉ lệ (2x nearest) |
| `client/assets/sprites/mon_son_tac_*.png`, `mon_khan_vang_*.png` | chỉ bản 1x (đã copy) |

Thứ tự hàng (khớp `MON_ROWS`): idle 4 (10 fps) · walk 6 (10 fps) · attack 6 (12 fps, frame 4 = trúng đòn) · hurt 2 · die 6 (giữ frame cuối).
Hướng trái: game tự lật ảnh `side`.

- **Sơn Tặc**: áo vải xám tro rách, quần nâu bẩn, khăn bịt mặt đỏ đục, búi tóc buộc dây thừng. Đòn đánh: giơ rìu ngắn qua đầu (frame 1–2) rồi bổ xuống (frame 3), frame 4 rìu duỗi xa nhất ra trước–xuống.
- **Lính Khăn Vàng**: khăn vàng chít đầu, áo cộc nâu, đai vàng, quần vải thô, giáo tre có dải vải vàng. Đòn đánh: kéo giáo về sau (1–2), đâm (3), frame 4 giáo duỗi thẳng xa nhất (ngang: chĩa tới trước ngang ngực; xuống: chúi chéo xuống trước thân, rút ngắn theo phối cảnh; lên: vọt lên chéo ra xa camera).

## Cách làm

1. Ảnh gốc 2D bằng Meshy **nano-banana** (image-to-image, 3:4, nền magenta). Prompt nằm ở `source/prompts/`, ảnh và JSON ở `source/raw/`.
   - Hướng xuống: tham chiếu style `buoc1/source/raw/hero_chien_nam_v2_armorfix.png`.
   - Hướng lên / ngang: bản v1 dùng 2 ảnh tham chiếu (ảnh xuống + ảnh hero), model vẽ lại thành hero Mãnh Tướng (giáp đỏ) nên **bị loại**. Bản v2 chỉ dùng ảnh xuống đã duyệt làm tham chiếu và mô tả lại nhân vật trong prompt; kết quả đúng.
   - Vũ khí vẽ riêng (rìu, giáo tre), rồi gắn vào xương tay như hero.
2. Tách nền + lưới toạ độ: `tools/cutout_src.py` (bản sao của `art/tools/cutout_src.py`, ghi vào `work/`).
3. Rig: `art/rig/specs/mon_son_tac.py`, `art/rig/specs/mon_khan_vang.py`. idle / walk / hurt / die dùng chung `anims_common.py`. attack viết riêng. Ở hướng ngang có `die_` riêng: tay gần duỗi dọc thân để vũ khí không chọc xuống đáy ô. `height_px = 94`: lúc nghỉ cao 94 px, nhấp nhô idle lên tối đa 96.
   Hướng ngang: rìu nghiêng sẵn −30°, giáo −35° (vác ra sau vai). Hướng xuống / lên: giáo nghiêng −12° ra ngoài, để mũi giáo không bị đầu che.
4. Render bằng Godot 4.7.2 (docker `hero-rig-render`), project riêng `mon_human/godot`, rồi `rig/assemble.py`: ra sheet 1x và @2x, ép màu §6.
5. Kiểm tra: `tools/check.py`.

### Ảnh dùng / task id (Meshy)

| Ảnh | Task id |
|---|---|
| son_tac_down_rig_v1 | 01a1aabd-af0f-771f-9a55-eb7c3fb44d11 |
| son_tac_up_rig_v2 | 01a1aabf-a774-72dc-930d-9f8ee9ca1546 |
| son_tac_side_rig_v2 | 01a1aabf-e793-7762-90e3-1b18603bf2db |
| khan_vang_down_rig_v1 | 01a1aabd-af15-7411-a58a-5325f180a81f |
| khan_vang_up_rig_v1 | 01a1aabe-c0e8-73b1-9ec6-9fd8e6d810c1 |
| khan_vang_side_rig_v2 | 01a1aac0-1b0d-712e-a107-2305c360091d |
| axe_v1 (rìu) | 01a1aabd-af40-7556-811b-88d9fd6f74a8 |
| bamboo_spear_v1 (giáo tre) | 01a1aabd-af23-73b9-8600-89a4f6170707 |
| bị loại: son_tac_up_rig_v1, son_tac_side_rig_v1, khan_vang_side_rig_v1 (ra hero giáp đỏ) | xem JSON |

## Kiểm tra (§10), số liệu bản cuối

| Mục | Sơn Tặc | Khăn Vàng |
|---|---|---|
| Pixel ngoài bảng màu §6 (1x và @2x, 3 hướng) | 0 | 0 |
| Chiều cao idle (1x) | 94–96 cả 3 hướng | 94–96 (xuống, lên); ngang 94–97: 1 px thừa là mũi giáo nhô trên đầu ở frame nhấp nhô cao nhất (vũ khí, không tính vào chiều cao người) |
| Đáy ô: idle | y = 119 mọi frame | y = 119 mọi frame |
| Đáy ô: hàng khác | walk 116–120, attack ngang 120 | walk 116–121, attack 119–121 |
| assemble | OK, không chạm mép, không mảnh rời | OK |
| IoU Godot vs Python (alpha>127, idle0 / walk2 / attack4 / hurt0 / die5) | ≥ 0.9998 | ≥ 0.9997 |

Ở hàng walk / attack, đáy lệch ±1–2 px là do chân nhấc hoặc xoay. Sheet hero đã duyệt cũng có mức lệch này (ví dụ `hero_chien_nam_side` walk 121, attack 121). Die nằm ngang nên đáy khác 119 (riêng frame cuối ngang của Sơn Tặc là 122, do chân).

Đã xem sheet phóng to: không thấy đường cắt hở, không có viền tối lạ ở chỗ nối, vũ khí không lọt ra ngoài ô.

## Credit

11 ảnh nano-banana có tham chiếu, khoảng **33 credit thật** (mỗi ảnh 3 credit, xem log các ảnh chạy tuần tự).
`credits_spent` trong JSON được tính bằng hiệu số dư trước và sau. Tài khoản dùng chung với agent khác đang chạy song song, nên vài file ghi 12–15. Cộng theo JSON là 90, vẫn dưới mức 100. Số dư cuối khoảng 348 trở lên.

## Cần art director quyết định

- Hướng **lên**: đòn đánh đi ra xa camera, nên lúc trúng đòn vũ khí phần lớn bị đầu / thân che. Rìu chỉ thấy rất ít, giáo thấy chéo ra bên phải. Đọc được động tác nhưng không mạnh bằng hướng xuống / ngang.
- Hướng **xuống**, die của Khăn Vàng: tay hất lên, giáo nằm ngang phía trên người, giống cách hero ngã.
- Ảnh ngang Sơn Tặc hơi quay 3/4 (không phải profile thuần), nhưng khớp được với rig.

## Sửa sau duyệt (điều phối, 2026-11-05)
- die hướng down/up của cả 2 quái: tay cầm vũ khí buông xuôi dọc thân, vũ khí song song thân (`die_` trong spec).
  Lý do: hàm die dùng chung với hero giữ tay giơ ra 50°, nên khi thân ngã 90° thì giáo/rìu chĩa lên trời như vẫn còn cầm.
  Đã render lại bằng Godot, 0 màu ngoài bảng, assemble OK, copy lại vào client.
