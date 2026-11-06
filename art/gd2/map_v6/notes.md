# GĐ2 đợt C — map vùng 6 (nhánh map_v6), 2026-11-06

3 biome vùng 6: `xinye` (thành Tân Dã của Lưu Bị, khu NPC, skin tường `xinye`) · `bowang` (Bác Vọng Pha, đồi cỏ khô lau sậy, phóng hỏa) · `changban` (Dốc Trường Bản).
Giang Lăng + Xích Bích thuộc nhánh map_v6b (không làm). 39 file 1x đã chép `client/assets/sprites/` (kiểm trước: 0 trùng tên). `sprites_entries.json` 39 mục.

## Bảng tên
| Biome | Terrain | Decal (256) | Prop |
|---|---|---|---|
| xinye | `terrain_xinye` | `decal_xinye_{straw,puddle,footprints,cobbles}` | `prop_wall_xinye` / `_v` / `_corner`, `prop_gate_xinye`, `prop_xinye_{house,well,stall,jars,haystack,fence}` |
| bowang | `terrain_bowang` | `decal_bowang_{ash,scorch,fallen_reeds,rocks}` | `prop_bowang_{reeds,reeds_burning(+_anim),reeds_small,tree_burnt,rocks,cliff (512)}` |
| changban | `terrain_changban` | `decal_changban_{footprints,dropped_cloth,skid,pebbles}` | `prop_changban_{bridge (512),bridge_broken (512),willow,mound,cart,bundles,basket}` |

## Cách làm
- Terrain (0 credit, `tools/terrain_v6.py`, hàm terrain_v2 + strokes của terrain_v5): nhiễu tuần hoàn + hình quấn 9 bản dời, 1024 → 512, ép §6. Ghép thử `sprites/terrain_*_2x2.png`.
  xinye = đường đất nện `#C9A66B` + mảng `#D8C3A0/#B98A5E`, 2 cặp vết bánh xe, phiến đá lát lẻ, rơm vụn, cỏ khe · bowang = cỏ khô `#C8A866` + nét cỏ 2 chiều, chòm lau bông trắng ngà, mảng đất đồi `#A89A7E` ·
  changban = đất nâu đỏ `#B98A5E` + 2 gờ dốc xói (đồng mức tối + mép sáng), rãnh xói dọc, sỏi, cỏ úa.
- Decal (0 credit, `tools/decals_v6.py`, dlib map_v2; bowang_ash/scorch dựa hàm wuchao của map_v5b + gốc lau cháy).
- **Bộ tường xinye** (0 credit, `tools/xinye_walls.py`, hàm `xuzhou_walls.py`): hình học GĐ1 `prop_wall_town/_v/prop_wall_corner/prop_gate` → đất nện nâu (sẫm hơn GĐ1) + mũ tường / mái lầu LỢP TRANH (ngói xám lam → rơm) + mạch nện ngang 24 px có lỗ đầu cọc ván khuôn (neo đáy → lặp liền). Thành nhỏ, nghèo.
  Cùng cỡ ô / pivot / cách ghép guangzong/xuzhou/ye (ngang 384 pivot 192,376 · dọc 128×384 pivot 64,376 · góc 384 · cổng 512 pivot 256,504).
  Cổng: biển **新野** (nền xanh đậm `#1F4E5F`, viền `#D4A537`, chữ vàng) + 2 cờ dọc ngọc bích `#2E8B57` chữ **劉**.
- Prop (nano): `prompts/props_xinye.txt` (3×2), `props_bowang.txt` (2×2), `props_bowang_cliff.txt`, `prop_changban_bridge.txt`, `props_changban.txt` (3×2) → `tools/cut.py` → `tools/build_props.sh`. Không vẽ lại lần nào.
- Anim (0 credit, `tools/anim_v6.py`): `prop_bowang_reeds_burning_anim` 6 frame 1536×256, 8 fps — nền = bãi lau nano ám cháy (ngọn tro, thân sẫm), 4 cụm lửa dọc ngọn (hàm anim_v5b, 5 lớp **CÓ VIỀN TỐI `#2A1A12`**), tia lửa có viền. Tĩnh = frame 0.
- Cầu gãy (0 credit, `tools/bridge_broken.py`): từ `prop_changban_bridge@2x` khoét đoạn giữa 2 cột trước (mép lởm chởm viền tối #2A1A12 + thớ gỗ tươi), 1 mảng mặt cầu nghiêng cắm xuống suối có bọt, 3 ván trôi, 2 thanh lan can gãy chĩa ra. Cùng ô 512 / pivot (256,504), tím 0.
- **Kiểm tím Độc** (`tools/fix_purple.py`, `tools/check.py` đếm): #5A2E8F trước (1x) reeds 7 · reeds_small 2 · willow 3 · gate_xinye 1 · wall_xinye_corner 1 → sau 0 mọi file (đổi về `#6B3A22`); kèm hồng `#E94B97` viền magenta 320 px trong anim lau cháy → 0.
- Chữ Hán: LXGW WenKai TC Medium (OFL), phồn thể.

## Cỡ prop (1x, nội dung)
xinye: house 256 (236×187) · well 128 (88×116) · stall 256 (196×200) · jars 128 (116×100) · haystack 256 (132×130) · fence 256 (248×111).
bowang: reeds / reeds_burning 256 (240×152; lửa cao tới y=67) · reeds_small 128 (77×116) · tree_burnt 256 (165×240) · rocks 256 (200×109) · cliff 512 (496×126).
changban: bridge / bridge_broken 512 (496×131) · willow 256 (204×240) · mound 256 (240×95) · cart 256 (220×101) · bundles 128 (116×74) · basket 128 (85×84).

## §10 (`tools/check.py`)
39 file: 0 màu ngoài §6, 0 magenta, 0 tím #5A2E8F, 0 mảnh rời, đáy = cao ô − 9 mọi frame. Ngoại lệ có chủ đích: tường `prop_wall_xinye*` giữ hình học GĐ1 (đáy 376 / dải dọc full cao).

## Ảnh duyệt
`preview_map_v6.png` (3 khung 1024: xinye có ghép góc thành + tường ngang + dọc + cổng · bowang có vách hẻm núi trên/dưới + lau cháy · changban có cầu; hero P1 so cỡ) + `_50pct`.

## Credit (sổ K2:gd2-map_v6): 5 nano (cầu gãy 0 credit) = **15 / 40**. Prompt `prompts/`, ảnh gốc + log `raw/`.

## Cho lập trình
- `wall_skin = "xinye"`: ghép y hệt guangzong/xuzhou/ye. Cổng đặt như `prop_gate`.
- Bác Vọng: `prop_bowang_cliff` đặt nối ngang (bước 496) làm hai vách hẻm; trước q6_04 dùng `prop_bowang_reeds`, khi phóng hỏa đổi sang `prop_bowang_reeds_burning(_anim)`.
- Trường Bản: `prop_changban_bridge` có sẵn dải suối dưới cầu (đặt trên terrain_changban hoặc mép `terrain_water`); sau q6_07 thay tại chỗ bằng `prop_changban_bridge_broken` (cùng ô/pivot).

## AD cần xem
1. Tường xinye = GĐ1 đổi màu đất nâu + mái tranh (lầu cổng vẫn cột đỏ). 2. Cầu Trường Bản dạng vòm gỗ, 496 px ngang — người qua cầu theo trục ngang. 3. Vách hẻm núi màu nâu đỏ hơi nghiêng đỏ so với terrain bowang. 4. Giếng xinye mái ngói đỏ (AI vẽ). 5. Xe dân bỏ hơi thấy hông thùng (không isometric). 6. Terrain changban gờ dốc lặp theo hàng ngang khi phủ rộng.
