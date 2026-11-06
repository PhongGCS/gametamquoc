# GĐ2 đợt C — map vùng 7 (nhánh map_v7), 2026-11-06

3 biome vùng 7: `jiameng` (Gia Manh Quan — doanh trại Lưu Bị trên đèo, khu NPC) · `luofeng` (Lạc Phượng Pha — dốc rừng nơi Bàng Thống trúng phục tên) · `bashu` (Rừng Ba Thục).
Định Quân Sơn + Hán Trung thuộc nhánh map_v7b (không làm). 39 file 1x đã chép `client/assets/sprites/` (kiểm trước: 0 trùng tên). `sprites_entries.json` 39 mục.

## Bảng tên
| Biome | Terrain | Decal (256) | Prop |
|---|---|---|---|
| jiameng | `terrain_jiameng` | `decal_jiameng_{hoofprints,campfire,gravel,cracks}` | `prop_jiameng_{gate (512, biển 葭萌關), command_tent (384, biển 劉), tent, weapon_rack, palisade, drum, supplies, cliff (512), banner(+_anim, cờ Thục ngọc bích chữ 劉)}` |
| luofeng | `terrain_luofeng` | `decal_luofeng_{arrows,leaves,roots,stones}` | `prop_luofeng_{tree, rocks, bush (bụi phục binh), white_horse (ngựa trắng ngã, 3 tên cắm), torn_banner (cờ Ích Châu rách, chữ 益)}` |
| bashu | `terrain_bashu` | `decal_bashu_{moss,mushrooms,branch,puddle}` | `prop_bashu_{ancient_tree, bamboo, vines, stream, boulders, fern, cliff (512), mist(+_anim)}` |

## Cách làm
- Terrain (0 credit, `tools/terrain_v7.py`, hàm terrain_v2/v5): jiameng = đất sỏi xám nâu `#A89A7E` + phiến đá lộ (viền `#6E6A62`, nứt `#524D4A`) + vệt đường quân; luofeng = cỏ rừng `#5E8F45` + đất lộ `#7A5230` + 2 gờ dốc ngang + rễ + lá khô; bashu = rêu tối `#316B2F/#3E8E4E` + mùn `#5A3A22` + đá rêu + dương xỉ. Ghép thử `sprites/terrain_*_2x2.png`.
- Decal (0 credit, `tools/decals_v7.py`; hoofprints/campfire dùng hàm decals_v5; arrows = tên cắm đất cùng một hướng bắn).
- Prop (nano, ref `map_v4/work/ref_props.png` + `prop_house_1`; ngựa thêm ref `mount_ngua_nau_side`): `prompts/props_jiameng.txt` (3×2), `prop_jiameng_gate.txt`, `props_cliffs.txt` (2 vách: đèo + rừng rêu), `props_luofeng.txt` (2×2), `prop_luofeng_horse.txt`, `props_bashu.txt` (3×2) → `tools/cut.py` → `tools/build_props.sh`. Không vẽ lại lần nào.
  Dây leo: AI tách cành-dây leo và gốc cây mục thành 2 vật → cắt chung cả ô làm 1 prop `prop_bashu_vines`.
- Chữ (`tools/text.py`, LXGW WenKai TC Medium, OFL, phồn thể): 葭萌關 vàng phù trên biển xanh đậm cổng ải · 劉 trên biển lều chỉ huy · 益 nâu sẫm trên cờ Ích Châu rách (vải vàng đất).
- Anim (0 credit): `prop_jiameng_banner_anim` 4 frame 1024×256, 8 fps (`tools/banner.py`, rig cờ map_v3: vải ngọc `#2E8B57`, viền `#D4A537`, chữ 劉 `#E8C547`);
  `prop_bashu_mist_anim` 6 frame 1536×256, 6 fps (`tools/mist_v7.py`: dải sương thấp cố định + 5 làn trôi ngang, trắng ngà/xám nhạt, alpha mềm ≤180, đáy 247 mọi frame). Tĩnh = frame 0.
- **Kiểm tím Độc** (`tools/fix_purple.py`, `tools/check.py`): #5A2E8F trước (1x) bamboo 4 · fern 1 · torn_banner 2 (@2x: bamboo 27, fern 13, torn_banner 12, palisade 6, vines 4, ancient_tree 3, bush 2, rocks 1, horse 1) → sau 0 mọi file (→ `#6B3A22`); viền hồng magenta: tents/rack/bush/vines vài chục px → 0. Sương: 2 px `#F4E6FF` (tím nhạt) đổi về trắng ngà trong script.

## Cỡ prop (1x, nội dung)
jiameng: gate 512 (480×239) · command_tent 384 (360×208) · tent 256 (220×137) · weapon_rack 128 (106×116) · palisade 256 (248×124) · drum 128 (98×116) · supplies 256 (187×150) · cliff 512 (496×102) · banner 256.
luofeng: tree 256 (126×240) · rocks 256 (200×91) · bush 256 (220×138) · torn_banner 256 (126×200) · white_horse 256 (240×112).
bashu: ancient_tree 256 (226×244) · bamboo 256 (206×240) · vines 256 (170×220) · stream 256 (240×86) · boulders 256 (200×100) · fern 128 (116×84) · cliff 512 (496×97) · mist 256.

## §10 (`tools/check.py`)
39 file: 0 màu ngoài §6, 0 magenta, 0 tím #5A2E8F, 0 mảnh rời, không chạm mép, đáy = cao ô − 9 mọi frame.

## Ảnh duyệt
`preview_map_v7.png` (3 khung 1024: jiameng có cổng ải nối 2 vách đèo + lều + cờ 劉 · luofeng có ngựa trắng ngã + cờ rách + tên cắm · bashu có vách rêu + suối + sương; hero P1 so cỡ) + `_50pct`.

## Credit (sổ K2:gd2-map_v7): 6 nano = **18 / 40**. Prompt `prompts/`, ảnh gốc + log `raw/`.

## Cho lập trình
- Gia Manh Quan: `prop_jiameng_cliff` đặt nối ngang (bước 496) hai bên `prop_jiameng_gate` làm dãy đèo; cờ `prop_jiameng_banner_anim` cạnh lều chỉ huy.
- Lạc Phượng Pha: `prop_luofeng_white_horse` đặt 1 cái giữa dốc (chỗ Bàng Thống ngã, gần nơi spawn `truong_nhiem`), quanh đó `decal_luofeng_arrows`; `prop_luofeng_bush` = chỗ phục binh.
- Ba Thục: `prop_bashu_cliff` nối ngang làm vách núi; `prop_bashu_mist_anim` vẽ trên cùng lớp prop (alpha mềm).

## AD cần xem
1. Lầu cổng ải mái ngói xám cột đỏ hơi giống kiểu Triều Tiên (AI vẽ). 2. Ngựa trắng nằm phủ phục (chân gập) chứ không nằm nghiêng hẳn. 3. Dây leo: cành vắt ngang + gốc mục đứng tách hai khối trong 1 prop. 4. Vách rừng Ba Thục dẹt (97 px cao) so với "vách núi cao" — có thể chồng 2 lớp. 5. Cờ Ích Châu màu vàng đất (phân biệt cờ Thục ngọc), ít rách. 6. Terrain luofeng gờ dốc lặp theo hàng ngang.
