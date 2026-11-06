# GĐ2 đợt B — map vùng 5 (nhánh map_v5b), 2026-11-06

2 biome vùng 5: `wuchao` (Ô Sào, kho lương Viên Thiệu bị đốt) · `ye_snow` (thành Nghiệp phủ tuyết, skin tường `ye`).
Quan Độ / Bạch Mã / Diên Tân thuộc nhánh map_v5 (không làm). 29 file 1x đã chép `client/assets/sprites/` (kiểm trước: 0 trùng tên). `sprites_entries.json` 29 mục.

## Bảng tên
| Biome | Terrain | Decal (256) | Prop |
|---|---|---|---|
| wuchao | `terrain_wuchao` | `decal_wuchao_{ash,grain,scorch,torn_sack}` | `prop_wuchao_{granary,grain_stack,grain_stack_burning(+_anim),grain_stack_burnt,sacks,shelter,fence,smoke(+_anim)}` |
| ye_snow | `terrain_ye_snow` | `decal_ye_snow_{drift,footprints,ice,pine_twigs}` | `prop_wall_ye` / `_v` / `_corner`, `prop_gate_ye`, `prop_ye_{pine,house,firewood,snow_rock,banner_vien_frozen}` |

## Cách làm
- Terrain (0 credit, `tools/terrain_v5b.py`, hàm tlib của map_v2/v4b): nhiễu tuần hoàn FFT + hình quấn 9 bản dời, 1024 → 512, ép §6. Ghép thử 2×2 `sprites/terrain_*_2x2.png`.
  wuchao: đất kho `#C8A866` + mảng `#C9A66B/#A89A7E`, vết cháy loang tro `#9C8F85` → `#6E6A62` → than `#524D4A` → lõi `#2B2321` có đốm than hồng, hạt lương vãi, rơm vụn (cháy đen trong vết).
  ye_snow: trắng ngà `#EFE8D8` + bóng `#E6E2D9/#D8D2C4`, 2 cặp vết bánh xe chạy ngang (rãnh `#C7C3BA`, lộ bùn `#A89A7E`), mảng đất lộ, đá nhô có mũ tuyết, cành khô, lấp lánh `#DCE3EA`.
- Decal (0 credit, `tools/decals_v5b.py`, helper dlib của map_v2).
- **Bộ tường ye** (0 credit, `tools/ye_walls.py`, dùng hàm `xuzhou_walls.py`): hình học GĐ1 `prop_wall_town/_v/prop_wall_corner/prop_gate` → đá xám + mạch gạch (như xuzhou) → hạ 1 bậc tông đá (tối hơn Từ Châu để tuyết nổi) → phủ tuyết: mặt đi trên tường, mũ mỗi tầng mái/ngói, mũ răng châu mai, đỉnh cột trụ; mép tuyết gợn tuần hoàn theo ô (vẫn lặp liền), giữ viền `#2A1A12`.
  Cùng cỡ ô / pivot / cách ghép `prop_wall_guangzong*`/`xuzhou` (ngang 384 pivot 192,376 · dọc 128×384 pivot 64,376 · góc 384 · cổng 512 pivot 256,504).
  Cổng: biển **鄴** (nền đỏ son `#B8322A`, viền `#D4A537`, chữ vàng) + 2 cờ dọc đỏ chữ **袁** có mũ tuyết + nhũ băng.
- Prop (nano): `prompts/props_wuchao.txt` (3×2), `props_wuchao_v2.txt` (vẽ lại kho lương nhìn thẳng; lượt 1 góc chéo → bỏ, xe lương chéo → bỏ), `props_ye.txt` (2×2) → `tools/cut.py` → `tools/build_props.sh` (process_sprite chung, viền 2 px, pivot giữa đáy cách 8). Bao lương bị ép ra hồng → đổi về nâu đất (`tools/remap.py`).
- Cờ Viên đông cứng (0 credit, `tools/frozen_banner.py`): từ `prop_banner_vien` (map_v3, chữ 袁 font OFL) + tuyết đỉnh cột/xà, nhũ băng mép vải, sương giá, đống tuyết chân đá. Tĩnh, không anim (cờ đóng băng).
- Anim (0 credit, `tools/anim_v5b.py`, dựa map_v3 anim.py nhưng **CÓ VIỀN TỐI `#2A1A12`** — AD chê lửa script thiếu viền):
  `prop_wuchao_grain_stack_burning_anim` 6 frame 1536×256, 8 fps: nền = đụn cháy xém nano, 3 cụm lửa (đỉnh + 2 sườn) 5 lớp viền→`#B8321A`→`#FF7A2A`→`#FFD34D`→`#FFF1B0`, tia lửa có viền. Tĩnh = frame 0.
  `prop_wuchao_smoke_anim` 8 frame 2048×256, 8 fps: khói đen kho lương (than/tro/xám) viền tối, trôi lên lặp liền; đáy đổi theo frame (frame 0 = 247, cố ý như prop_smoke).
- Chữ Hán: LXGW WenKai TC Medium (OFL), phồn thể.

## Cỡ prop (1x, nội dung)
wuchao: granary 384 (360×153) · grain_stack / _burnt 256 (210×172) · grain_stack_burning 256 (lửa cao tới y=44) · shelter 256 (220×170) · fence 256 (248×98) · sacks 128 (116×85) · smoke 256.
ye: pine 256 (154×240) · house 256 (236×181) · firewood 256 (190×84, kèm gốc chặt + rìu) · snow_rock 128 (116×74) · banner_vien_frozen 256 (91×232).

## §10 (`tools/check.py`)
29 file: 0 màu ngoài §6, 0 magenta, 0 mảnh rời, đáy = cao ô − 9 mọi frame. Ngoại lệ có chủ đích: tường `prop_wall_ye*` giữ đúng hình học GĐ1/guangzong/xuzhou (đáy 376 / dải dọc full cao).

## Ảnh duyệt
`preview_map_v5b.png` (2 khung 1024: wuchao · ye_snow có ghép góc thành + tường ngang + tường dọc + cổng; hero P1 so cỡ) + `_50pct`.

## Credit (sổ K2:gd2-map_v5b): 3 nano = **9 / 65**. Prompt `prompts/`, ảnh gốc + log `raw/`.

## Cho lập trình
- `wall_skin = "ye"`: ghép y hệt guangzong/xuzhou. Cổng đặt như `prop_gate`.
- Kind mới: wuchao_granary, wuchao_grain_stack, wuchao_grain_stack_burning(+anim), wuchao_grain_stack_burnt, wuchao_sacks, wuchao_shelter, wuchao_fence (đặt nối ngang 256), wuchao_smoke(+anim); ye_pine, ye_house, ye_firewood, ye_snow_rock, ye_banner_vien_frozen.
- Khói `prop_wuchao_smoke` đặt ngay sau/trên đụn cháy (pivot y nhỏ hơn đụn vài chục px). Sau q5_08 có thể đổi đụn nguyên → đụn cháy → đụn cháy xém (`_burnt`).

## AD cần xem
1. Đụn cháy: phần đụn (nano) ép §6 ra nâu đỏ hơn là đen than. 2. Mái lầu tuyết thành sọc theo hàng ngói (mũ mỗi hàng ngói) — trông như tuyết đọng trên ngói; muốn mái trắng đặc thì tăng `roof_d`. 3. Tường ye = tường GĐ1 đổi màu + tuyết (cùng hình guangzong/xuzhou). 4. Đống tuyết chân cờ đông cứng hơi phẳng. 5. Terrain wuchao lặp vết cháy dễ thấy khi phủ diện rộng (nên rải decal).
