# GĐ2 — map vùng 3 (nhánh map_v3), 2026-11-06

5 biome vùng 3 (Lạc Dương, Hổ Lao): `allied_camp` (doanh trại liên quân Toan Táo) · `sishui_road` (đường Tị Thủy) ·
`luoyang_burning` (Lạc Dương cháy) · `ruined_palace` (hoàng cung đổ nát) · `hulao` (Hổ Lao Quan).
65 file 1x đã chép vào `client/assets/sprites/` (không chép @2x, preview). Mục sprite: `sprites_entries.json` (65 mục; không sửa sprites.json).

## Terrain 512 liền mép (`terrain_<biome>.png`, ghép thử `sprites/terrain_*_2x2.png`)
| Biome | Cách làm | Nền |
|---|---|---|
| allied_camp | nano → `tools/recolor.py` (AI ra vàng giống camp Khăn Vàng) → `make_seamless --no-palette` → `tools/terrain_build.py` | `#B9A27E`, mảng `#BEA892`/`#A89A7E` |
| sishui_road | như trên + vết nứt mảnh | `#A89A7E`, mảng `#B9A27E`/`#AF9886` |
| hulao | dùng lại ảnh sishui (đá nhỏ) đổi nền xám + phiến đá phẳng, nứt (ảnh AI riêng có tảng đá to lặp lộ → bỏ) | `#8C8579`, phiến `#9C8F85` viền `#6E6A62` |
| luoyang_burning | nano → `make_seamless --contrast 0.8` (đất cháy, tro, than, đốm than hồng) | `#5A4632`/`#6E6A62` |
| ruined_palace | script `tools/palace_floor.py`: gạch vuông 64 px `#A39F97`, mạch `#6E6A62`, viên nứt/mất (lộ đất), vệt tro, cỏ khe | — |
`terrain_build.py`: mảng loang vẽ QUẤN VÒNG bằng màu có sẵn trong bảng §6 (không tông suy ra → ép màu không nhảy sang hồng), chi tiết (sỏi, cỏ) lấy từ ảnh AI đã liền mép. Soát mắt bản 2×2: không thấy mép.

## Decal 256 (`decal_<biome>_<tên>.png`, 4/biome, 20 file) — 5 tờ nano 2×2 (tham chiếu 4 decal GĐ1) → `art/tools/make_decals.py`
allied_camp_{hoofprints,arrows,hay,puddle} · sishui_road_{gravel,puddle,drygrass,stones} · luoyang_burning_{ash,embers,scorch,tiles} ·
ruined_palace_{gold_tiles,silk,shards,leaves} · hulao_{scree,broken_spear,drygrass,arrows}. Vết móng ngựa nằm trên vệt bùn (chấp nhận).

## Prop (pivot giữa đáy, cách đáy 8 px: đáy = cao ô − 9)
| Biome | File | Ô | Vật 1x | Ghi chú |
|---|---|---|---|---|
| allied_camp | `prop_allied_command_tent` | 512 | 488×248 | lều chỉ huy đỏ-trắng, biển **盟主**, 2 cờ **袁** |
| | `prop_allied_tent_{white,red,blue}` | 256 | 222×196 | đổi màu `prop_tent` (GĐ1, đã duyệt), 0 credit |
| | `prop_banner_{tao,vien,ton,cong_ton,luu}` + `_anim` | 256 (4 frame 1024×256) | 90×232 | **1 rig cờ** vải trắng → 5 màu + chữ **曹 袁 孫 公孫 劉**; vải bay sin, cột đứng yên |
| | `prop_allied_weapon_rack` · `prop_war_drum` · `prop_supply_stack` | 128 | 76×112 · 104×104 · 112×97 | |
| sishui_road | `prop_boulders` · `prop_stele` (bia rùa **汜水關**) · `prop_cart_wreck` | 256 | 220×138 · 120×160 · 200×117 | |
| | `prop_sishui_reeds` | 128 | 58×112 | lau sậy ven sông; sông dùng `terrain_water` có sẵn; đèo dùng `prop_hulao_cliff` / `prop_mine_wall` / `prop_cliff` |
| luoyang_burning | `prop_burnt_house_1/2` · `prop_rubble` · `prop_burnt_cart` | 256 | 240×192 · 240×164 · 210×126 · 200×128 | nhà 1 thêm ám muội bằng script |
| | `prop_blaze` + `_anim` (6 frame, 768×128) · `prop_blaze_big` + `_anim` (6 frame, 1536×256) | 128 / 256 | 71×104 / 137×208 | lửa cháy nhà, vẽ script: lưỡi lửa sin lệch pha, 4 lớp, tia lửa bay |
| | `prop_smoke` + `_anim` (8 frame, 2048×256) | 256 | ~123×204 | cột khói cel trôi lên, lặp liền; đáy từng frame thay đổi (khói bay, cố ý) |
| ruined_palace | `prop_pillar_fallen` · `prop_pillar_broken` | 256 | 236×176 · 84×236 | cột son đổ / gãy |
| | `prop_palace_well` + `_anim` (6 frame, 1536×256) | 256 | 180×211 | giếng bạch thạch, **ánh ngũ sắc** 5 tia đỏ/vàng/lục/lam/tím nhịp lệch pha + đốm sáng bay; thành trước vẽ đè. Tĩnh = frame 0 (có ánh) |
| | `prop_bronze_ding` | 128 | 112×87 | đỉnh đồng nứt + ngói vàng |
| hulao | `prop_hulao_gate` | 512 | 500×384 | **pro**; biển **虎牢關**, 2 cờ đen **呂** (Lữ Bố giữ ải); 2 cánh tường cắt thẳng để nối tường |
| | `prop_hulao_wall` | 384 | 384×204 | đoạn nối, **lặp ngang sát nhau bước 384** (chạm mép trái/phải cố ý), cao = cánh cổng; trụ gia cố giữa ô; vẽ script theo gạch cánh cổng |
| | `prop_hulao_wall_corner` | 384 | 201×342 | pháo đài góc nhìn thẳng + lầu canh thu nhỏ từ lầu cổng |
| | `prop_hulao_cliff` | 384 | 368×152 | vách núi 3 đỉnh |

### Đặt (cho lập trình)
- Cổng + tường: đáy cổng và đáy tường cùng một hàng y (cùng pivot cách đáy 8). Tường đặt pivot tại `cổng.x ± (250 + 192)`, rồi cứ 384 px một đoạn; góc đặt ở đầu tường. Xem `preview_hulao.png`.
- Lửa: `prop_blaze_big` đặt trước mặt nhà cháy (pivot y lớn hơn nhà vài px để vẽ đè), `prop_smoke` đặt sau/trên mái.
- Anim: dải ngang, ô vuông = cao ảnh, gợi ý 8 fps (`frames`, `fps` trong sprites_entries).

## Chữ Hán
Phồn thể, font **LXGW WenKai TC Medium** (`art/ui/fonts/lxgwwenkaitc/`, OFL) — theo quy tắc AD không dùng font hệ thống.
(MaShanZheng thiếu 孫 劉 關 呂.) Viết lên ảnh gốc trước hậu kỳ (`tools/text.py`), cờ viết trong `tools/banner.py`.

## Kiểm tra §10 (`tools/check.py`) — 65 file 1x
0 điểm ngoài bảng §6 · 0 viền magenta · đáy = cao ô − 9 ở mọi file/frame (trừ khói: frame 0 = 247, các frame khác cao hơn vì khói bay) ·
không chạm mép (trừ `prop_hulao_wall`, dải lặp ngang) · 0 mảnh rời < 12 px (tia lửa đã to lên).
Góc nhìn: nhìn thẳng mặt trước (soát mắt). Lượt 1 nhà cháy bị góc chéo isometric → vẽ lại 1 lần (ép “mặt tiền phẳng như phông sân khấu”), đạt.

## Ảnh duyệt
`preview_<biome>.png` (1024, 2×2 terrain + decal + prop + hero P1 `hero_chien_nam_p1` + `hair_chien_nam`) và `_50pct.png` cho 5 biome.

## Credit (sổ `K2:gd2-map_v3`): 18 lượt = **60 / 110**
terrain nano ×4 (12) · decal nano ×5 (15) · prop sheet nano ×6 (18) · cổng Hổ Lao pro ×1 (9) · vẽ lại nhà cháy nano (3) · vách núi nano (3).
Bỏ không dùng (đã tính credit): tường/núi trong `raw/props_hulao.png` (tường bán trong suốt lẫn magenta, núi chạm mép ảnh), ảnh `raw/terrain_hulao.png` (tảng to lặp), 2 nhà ở `raw/props_luoyang_burning.png` (isometric).
Prompt: `prompts/`, ảnh gốc + log: `raw/`.

## Sự cố
Lúc chép đã đè nhầm `client/assets/sprites/prop_reeds.png`, `prop_weapon_rack.png` của nhánh map_v2 → đã chép lại bản map_v2 (cmp khớp), đổi tên bản nhánh này thành `prop_sishui_reeds`, `prop_allied_weapon_rack`.

## AD cần xem
1. Màu terrain allied_camp / sishui_road: mảng loang cel khá rõ (ở 50% vẫn đọc ra đất). 2. Tia ngũ sắc giếng (đậm, kiểu “cầu vồng”) — có thể giảm nếu muốn kín đáo.
3. Tường Hổ Lao vẽ script: gạch phẳng hơn mặt cổng (cổng có lấm tấm hạt). 4. Lửa / khói vẽ script, không viền nâu như `prop_fire`.
5. Chưa làm tường ải chạy dọc (`_v`) — nếu map Hổ Lao cần tường Bắc–Nam thì làm theo `make_wall_v.py` (0 credit).
