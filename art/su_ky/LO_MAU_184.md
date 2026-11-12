# Lô ảnh mẫu — 50 nhiệm vụ đầu (năm 184) + map đầu tiên `uyen_thanh`

> Chỉ là prompt, **chưa sinh ảnh**. Chủ dự án duyệt xong mới chạy.
> Công cụ: `node tools/gpt-image.mjs <out.png> "<prompt>" --style <x>` (GPT Image 2, low, ~212 đ/ảnh). Khối STYLE của game (chibi 2,5 đầu, cel-shade 2 tông, viền nâu đậm `#3B2416`, sáng trên-trái, nền magenta, không âm dương) **tự gắn sau prompt**.
> Ảnh lưới cắt bằng `art/tools/split_grid.py`. Ra thư mục `art/su_ky/mau184/`.

## 0. 50 nhiệm vụ đầu cần gì

50 nhiệm vụ đầu là `q1` → `s184_14_2` (Đào viên, Đại Hưng sơn, Thanh Châu, Quảng Tông, Trường Xã, mở đầu thành Uyển).

| Loại | Đã có trong game | Cần làm mới |
|---|---|---|
| Quái | Tất cả (thỏ, sói, sơn tặc, Khăn Vàng, lực sĩ, cung thủ, rắn, hắc hổ, quỷ binh, Trình Viễn Chí, Trương Bảo…) | — |
| NPC đứng | Lưu Bị, Quan Vũ, Trương Phi, Lư Thực, Tào Tháo, Tôn Kiên, Quân y, Thợ rèn, Mã phu | 8 NPC (lô N1, N2) |
| Chân dung hội thoại | 0 (8 ảnh thử đã duyệt phong cách) | 19 người (lô P1, P2, P3) |
| Icon vật phẩm nhiệm vụ | vật phẩm cũ | 8 icon (lô I1) |
| Map | `trac_quan`, `rung_dong`, `doi_bac`, `mo_da_nam`, `khan_vang`, `doanh_trai_lu_thuc`, `dong_lua_hoang`, `dam_lay_cu_loc`, `rung_phu_chu` | **`uyen_thanh`** (map mới đầu tiên, lô M1–M3). Biến thể `dong_lua_hoang@lua` dùng lại đồ cháy có sẵn (`prop_bowang_reeds_burning`, `prop_fire_anim`, `decal_rice_field_burnt_stubble`) — không cần ảnh mới |
| Tranh Sử Ký | — | 2 tranh (lô T1) |

**Tổng: 11 lần sinh ≈ 2.300 đ** (+ làm lại nếu hỏng).

---

## 1. Chân dung (3×3, `--style portrait`)

Đầu mỗi prompt lưới:
`A 3x3 grid character sheet of 9 separate bust portraits, same art style, each portrait isolated in its own equal square cell with wide magenta gaps between cells, no borders, no labels, no text.`

### P1 — người Trác Quận và Thanh Châu → `p1.png`
1. **Mã phu** `ma_phu` — middle-aged horse groom, weathered tan face, short beard, brown head cloth, coarse hemp jacket
2. **Trương Thế Bình** `truong_the_binh` — plump wealthy horse merchant from Zhongshan, small mustache, round black hat, maroon silk robe
3. **Thợ rèn** `tho_ren` — burly blacksmith, bald head with sweat band, soot on cheeks, leather apron, thick arms
4. **Lão nông** `lao_nong` — old farmer, thin white beard, deep wrinkles, straw hat on back, patched grey-brown clothes
5. **Tín đồ Thái Bình** `tin_do_cu` — gaunt young peasant, yellow cloth headband, hollow cheeks, worried eyes, torn brown shirt
6. **Cung Cảnh** `cung_canh` — Han governor of Qingzhou, middle-aged, thin long beard, black official hat, dark green court robe
7. **Quân y** `quan_y` — young army physician, calm face, hair in topknot, white-grey robe, herb pouch strap on shoulder
8. **Dân chạy loạn** `dan_chay_loan` — tired young mother, messy hair with cloth, dusty face, holding a swaddled baby
9. **Chu Tuấn** `chu_tuan` — Han general Zhu Jun, stern middle-aged face, short black beard, bronze lamellar armor, red cape

### P2 — triều Hán và tướng giặc → `p2.png`
1. **Đổng Trác** `dong_trac` — fat arrogant general, thick black beard, small cruel eyes, heavy dark armor with gold trim
2. **Trương Giác** `truong_giac` *(làm lại — bản thử có âm dương)* — Yellow Turban leader, gaunt, long black hair, yellow taoist robe, yellow headband, holding a plain yellow paper talisman with red brush strokes
3. **Trình Viễn Chí** `trinh_vien_chi` — Yellow Turban commander, scarred face, wild beard, yellow headscarf, crude iron armor
4. **Trương Bảo** `truong_bao` — Yellow Turban sorcerer, sharp face, goatee, yellow-black taoist robe, holding a peach-wood sword
5. **Trương Lương** `truong_luong` — Yellow Turban giant, very broad face, bushy brows, yellow headband, bare muscular shoulders
6. **Lư Thực (trong xe tù)** `xe_tu_lu_thuc` — elderly Lu Zhi, grey beard, dishevelled hair, wooden cangue collar around neck, plain white prisoner robe, dignified calm face
7. **Hoạn quan Tả Phong** `ta_phong` — Han eunuch envoy, pale beardless face, smug smile, black court hat, purple robe
8. **Lính Khăn Vàng** `khan_vang` — young rebel soldier, yellow headband, angry face, padded brown armor
9. **Thầy đồ trong làng** `thay_do` — old village teacher, thin face, grey goatee, scholar cap, faded blue robe

### Dùng lại từ ảnh thử đã duyệt (không sinh lại)
Lưu Bị, Quan Vũ, Trương Phi, Lư Thực, Tào Tháo (trẻ), Tôn Kiên, Hoàng Phủ Tung — `art/su_ky/test/portraits/`.

> P2 ô 8–9 là người của các nhiệm vụ 184 sau số 50, để lấp đủ lưới.

---

## 2. NPC đứng toàn thân (`--style npc`, chỉ hướng xuống)

Đầu prompt: `A 3x2 grid of 6 separate full-body chibi NPC characters, same art style, front view, idle standing pose, each isolated in its own equal cell with wide magenta gaps, no labels, no text.`

### N1 → `n1.png`
1. `truong_the_binh` — plump horse merchant, maroon silk robe, round black hat, holding reins
2. `lao_nong` — old farmer, straw hat, patched clothes, leaning on a hoe
3. `tin_do_cu` — gaunt young peasant with yellow headband, torn brown shirt, barefoot
4. `cung_canh` — Han governor, dark green court robe, black official hat, hands in sleeves
5. `dan_chay_loan` — young mother holding a swaddled baby, dusty clothes, cloth bundle on back
6. `chu_tuan` — Han general, bronze lamellar armor, red cape, sword at hip

### N2 → `n2.png` (lưới 2×1, đầu prompt đổi `3x2 grid of 6` → `2x1 grid of 2`)
1. `hoang_phu_tung` — Han general Huangfu Song, middle-aged, bronze armor, red cape, short beard
2. `xe_tu_lu_thuc` — a wooden prisoner cart with bars on two wheels, elderly Lu Zhi inside wearing a wooden cangue, grey beard *(NPC dạng xe, nhìn chính diện 3/4)*

Sau khi cắt: NPC đi qua rig Skeleton2D như cũ để có idle 8 khung.

---

## 3. Icon vật phẩm nhiệm vụ (`--style icon`)

### I1 → `i1.png` (lưới 3×3, ô 9 để trống)
Đầu prompt: `A 3x3 grid of 8 separate game item icons, same art style, each object centered in its own equal square cell with wide magenta gaps, last cell empty, no labels, no text.`
1. `canh_dao` — a blooming peach blossom branch with pink flowers
2. `bua_thai_binh` — a yellow paper talisman with red brush strokes (no symbols, no yin-yang)
3. `co_kho` — a tied bundle of dry straw for a fire attack
4. `co_hoang_thien` — a torn yellow rebel war banner on a short pole
5. `thu_nha` — a letter on rolled bamboo slips tied with string
6. `tuong_dam_tu` — a small cracked painted wooden idol statue
7. `kiem_pho_tiep` — an old Han iron sword with a worn leather-wrapped hilt
8. `bao_luong` — a hemp sack of grain seed tied at the top

---

## 4. Map đầu tiên: `uyen_thanh` — Thành Uyển (184 Tôn Kiên leo thành · 197 Điển Vi)

Kiểu: thành lớn nhà Hán, tường đất nện cao, ngoài tường là bãi công thành có hào nước. Nhìn **chính diện top-down 3/4, không isometric** (quy tắc cũ).

### M1 — Nền đất → `terrain_uyen_thanh.png` (`--style ground`, 1024×1024)
`Seamless top-down ground texture: trampled dry yellow-brown earth of a Han dynasty siege field, scattered pebbles, faint wheel ruts and hoof prints, sparse dry grass tufts, a few broken arrow shafts`
→ làm liền mạch bằng `art/tools/make_seamless.py`.

### M2 — Tường và cổng thành (`--style prop`, lưới 2×2) → `m2.png`
`A 2x2 grid of 4 separate building pieces for the same Han dynasty city wall, same art style, front-facing top-down 3/4 view (not isometric), each isolated in its own equal cell with wide magenta gaps, no text:`
1. `prop_wall_uyen` — a straight horizontal segment of tall rammed-earth city wall with grey brick top and crenellations, red Han banners
2. `prop_wall_uyen_v` — the same wall seen as a vertical segment running up the screen
3. `prop_wall_uyen_corner` — the corner tower where two walls meet, small tiled roof on top
4. `prop_gate_uyen` — the south city gate: wooden double doors with iron studs, a two-storey gate tower with dark tiled roof, red Han banner

> Nếu góc tường lại ra isometric, ghép góc từ mảnh thẳng bằng `art/tools/make_wall_corner.py` như các map trước.

### M3 — Đồ vật bãi công thành (`--style prop`, lưới 3×3) → `m3.png`
`A 3x3 grid of 9 separate siege battlefield props, same art style, front-facing top-down 3/4 view (not isometric), each isolated in its own equal cell with wide magenta gaps, no text:`
1. `prop_thang_cong_thanh` — a tall wooden siege ladder leaning upright
2. `prop_xe_phong_thanh` — a wooden battering ram cart with a tiled roof shield
3. `prop_lau_ten` — a wooden arrow tower on four legs
4. `prop_coc_go` — a row of sharpened wooden stakes (cheval de frise)
5. `prop_bao_cat` — a pile of earth sandbags
6. `prop_co_han` — a red Han army banner on a pole
7. `prop_co_khan_vang` — a ragged yellow Yellow Turban banner on a pole
8. `prop_xe_luong_do` — an overturned supply cart with spilled grain sacks
9. `prop_lu_dau` — a clay jar of oil with a cloth cover

Hào nước: dùng lại nước/bờ sông có sẵn (`terrain_huai_bank`).

---

## 5. Tranh Sử Ký năm 184 (`--style none`, 1536×1024)

Prompt chung đặt cuối: `Chibi Three Kingdoms storybook illustration, cel shaded 2-tone, thick dark brown outline, warm colors, light from top-left, wide scene, no text, no yin-yang symbol`

- **T1a** `sk_184_dao_vien.png` — `Three sworn brothers Liu Bei (green robe, long earlobes), Guan Yu (red face, long black beard, green robe) and Zhang Fei (black beard, fierce eyes) kneeling before an incense altar in a blooming peach garden, raising wine cups to swear brotherhood, pink petals falling`
- **T1b** `sk_184_truong_xa.png` — `Night fire attack at Changshe: Han soldiers led by Huangfu Song light dry grass upwind, a wall of fire sweeps into the Yellow Turban camp, young Cao Cao's cavalry charging in from the side under red banners`

---

## 6. Thứ tự chạy khi được duyệt

1. P1 → xem → nếu đạt mới chạy P2, I1 (cùng kiểu lưới).
2. N1, N2 → xem phong cách so với NPC trong game (ảnh so sánh cạnh `npc_dong_trac_down.png`).
3. M1–M3 → ghép thử một khung map `uyen_thanh` để xem tỉ lệ tường/cổng/đồ vật với nhân vật.
4. T1a, T1b.

Mỗi bước gửi ảnh xem trước; hỏng ô nào thì sinh lại riêng ô đó.
