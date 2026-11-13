# Asset Specs — System: gear-v2 (vertical slice)

> **Source**: design/gdd/gear-v2.md
> **Art direction**: design/game-brief.md (Art & audio direction) — no art bible; chuẩn chi tiết ở docs/STYLE_GUIDE.md
> **Generated**: 2026-11-13 · solo mode (art-director/technical-artist không được gọi; ràng buộc kỹ thuật chưa thẩm định)
> **Status**: 5 nhóm (159 ảnh) specced / 5 approved / 0 in production / 0 done

Chung cho mọi nhóm:
- Công cụ: `node tools/gpt-image.mjs --model openai/gpt-image-2 --quality medium`.
- Nền magenta `#FF00FF`; cắt ô bằng `uv run --with pillow python art/tools/split_grid.py`.
- Ô sprite 128×128, nhân vật cao 96px (chibi 2.5 đầu), PNG RGBA.
- Mở đầu prompt bằng đoạn style cố định STYLE_GUIDE §9; màu theo STYLE_GUIDE §6.
- Ảnh thô lưu `art/gear_v2/raw/`, ảnh đã cắt lưu `art/gear_v2/out/`.

## ASSET-001 — Thân gốc v2
| Field | Value |
|---|---|
| Category | Sprite |
| Số lượng | 6 = {nam, nu} × {down, side, up} |
| Naming | `body2_<g>_<dir>.png` |
| Cách sinh | `--image` lưới 3 hướng ghép từ `art/bald/src/chien_<g>_p1_<dir>_bald.png`, size 1536x1024; 1 lần gọi mỗi giới |

**Visual:** giữ nguyên đầu trọc, mặt, tư thế, tỉ lệ. Chỉ mặc **áo lót vải mộc cổ chéo màu be (#D9C9A3)**, **quần vải ống túm nâu nhạt**, chân trần quấn vải. Không giáp, không mũ, không vũ khí.
**Brief anchor:** chibi cel-shade 2 tông, viền nâu đậm, sáng trên-trái.
**Prompt:** "Keep the exact same three characters, same pose, same head, same face, same proportions and same position in each cell. Replace all armor and clothes with a plain undyed beige cross-collar linen undershirt and loose light-brown linen trousers tied at the ankles, cloth-wrapped feet. Bald head, no hat, no weapon, no armor. Magenta #FF00FF background." · Negative: armor, helmet, hair, weapon, shadow.
**Status:** Needed

## ASSET-002 — Tóc v2
| Field | Value |
|---|---|
| Category | Sprite (lớp) |
| Số lượng | 96 = 16 kiểu × {full, nape} × 3 hướng |
| Naming | `hair2_<g>_<kieu>_<full|nape>_<dir>.png`; kiểu: nam `bui_to, bui_khan, xoa_vai, bui_rau, duoi_ngua, bui_lech, ngan_roi, bui_mai`; nu `bui_tram, song_bui, dai_xoa, duoi_dai, bui_thap, tet_doi, bui_mai_bang, buoc_nua` |
| Cách sinh | lưới 4 kiểu × 3 hướng (1536x1024) trên đầu trọc ASSET-001; 8 lần gọi |

**Visual:** tóc vẽ màu **xám trung tính** (để shader đổi 6 màu). Bản `nape` chỉ còn phần tóc gáy, đuôi tóc hoặc búi sau gáy, lộ dưới vành mũ, đỉnh đầu để trọc.
**Status:** Needed

## ASSET-003 — Mãnh Tướng mặc đủ bộ, bậc 1/50/100
| Field | Value |
|---|---|
| Category | Sprite → cắt thành lớp theo ô |
| Số lượng | 18 = 3 bậc × 2 giới × 3 hướng |
| Naming | thô `full_chien_<g>_t<tier>_<dir>.png` → lớp `g2_<slot>_chien_<g|x>_<tier>_<dir>.png` |
| Cách sinh | `--image` từ lưới thân gốc ASSET-001 (giữ tư thế); 6 lần gọi |

**Visual theo bậc:**
- t00 (cấp 1): khăn vấn đỏ, áo vải dày đỏ nâu, quần vải, giày cỏ, đai vải, bao tay vải, áo choàng ngắn vải thô.
- t05 (cấp 50): mũ trụ sắt, giáp vảy sắt viền đỏ sẫm (#B8322A), quần da, ủng da, bao tay sắt, đai đồng, áo choàng đỏ sẫm, dây chuyền đồng, ngọc bội xanh.
- t10 (cấp 100): mũ trụ tinh cương có tua đỏ, giáp lá thép sáng viền đồng (#C9873A), giáp đùi, ủng thép, đai khoá thú, áo choàng đỏ son dài, ngọc bội bạch ngọc.
**Status:** Needed

## ASSET-004 — Vũ khí Mãnh Tướng
6 = {đao, thương} × 3 bậc; naming `g2_weapon_<dao|thuong>_<tier>.png`; một lưới 3×2. Đao, thương nặng dần theo bậc: gỗ + sắt thô → thép + tua đỏ → thép sáng chạm đồng. **Status:** Needed

## ASSET-005 — Icon túi đồ
39 = 13 món × 3 bậc (mũ, áo nam, áo nữ, quần nam, quần nữ, giày, bao tay, đai, áo choàng, dây chuyền, ngọc bội, nhẫn, vũ khí); 128px, nền trong suốt, viền theo độ hiếm do game vẽ thêm; lưới 3×3, 5 lần gọi; naming `icon_g2_<slot>_chien_<g|x>_<tier>.png`. **Status:** Needed
