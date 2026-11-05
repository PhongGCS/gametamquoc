# Điểm khai thác `node_*` (Đợt 2 — nhánh E)

Ngày: 2026-11-05 · Theo YEU_CAU_SPRITE §6, STYLE_GUIDE §4/§6/§10, PROMPT_MESHY G1/G3.
Bản 1x đã copy vào `client/assets/sprites/` (không copy @2x, không copy preview).

## File → ô → frame

Mỗi file = 1 hàng, 2 frame cạnh nhau: **[đầy | cạn]** (frame 0 trái). Pivot: giữa cạnh dưới mỗi frame, hàng có hình thấp nhất
= cao ô − 9 (cách đáy 8 px) ở cả 2 frame — khớp `node_view.gd` (`-tex.get_height() + 8`, frame = rộng / 2). Nhìn chính diện, không isometric.

| File | Tên | Ô 1 frame | Cả file 1x | Vật 1x đầy / cạn | Quý (hào quang) |
|---|---|---|---|---|---|
| `node_quang_sat.png` | Quặng sắt — tảng đá xám, cục sắt xám thép / đá vỡ lỗ rỗng | 96×96 | 192×96 | 84×54 / 82×56 | không |
| `node_quang_dong.png` | Quặng đồng — đá xám, cục đồng cam / đá lỗ rỗng | 96×96 | 192×96 | 82×56 / 84×59 | không |
| `node_cay.png` | Cây thông nhỏ / gốc cây + vụn gỗ | 96×96 | 192×96 | 62×84 / 77×49 | không |
| `node_thao_duoc.png` | Bụi cỏ thuốc hoa tím / gốc thân đã hái | 96×96 | 192×96 | 70×52 / 64×29 | không |
| `node_mach_ngoc.png` | Mạch ngọc — đá nứt, tinh thể ngọc bích / chỉ còn gốc gãy | 96×96 | 192×96 | 74×66 / 73×45 | **có** — `#7EE07E` |
| `node_huyen_thiet.png` | Huyền thiết — thiên thạch đen ánh tím, nứt sáng tím / vỡ thành đá xám đen xỉn, tắt sáng | 96×96 | 192×96 | 60×54 / 74×47 | **có** — `#B36BFF` |
| `node_linh_chi.png` | Linh chi đỏ nâu trên gốc mục + đom đóm vàng / gốc mục đã hái | 96×96 | 192×96 | ~70×70 / 54×41 | **có** — `#FFD34D`, đom đóm `#FFF6C8/#FFD34D` |
| `node_cay_co_thu.png` | Cổ thụ thân xoắn, rêu / gốc cổ thụ to | **128×160** | 256×160 | 111×143 / 90×61 | **có** — `#7EE07E`, đốm sáng `#F0FFE0/#7EE07E` |

Node quý lấy theo `RARE` trong `client/scripts/node_view.gd` và mục "Điểm khai thác quý" §6: `cay_co_thu, mach_ngoc, huyen_thiet, linh_chi`.

## Cách làm
- 4 ảnh `nano-banana` (2×2 vật / ảnh, nền magenta, đoạn CAMERA "nhìn thẳng mặt trước, đáy nằm ngang"):
  - 2 tờ **đầy**: image-to-image, tham chiếu style `buoc1/source/raw/prop_cay_dao_v1.png`.
  - 2 tờ **cạn**: image-to-image lấy chính tờ đầy làm tham chiếu ("cùng vật, cùng vị trí, đã khai thác hết") → cùng hình dáng, cùng cỡ gốc.
- Hậu kỳ `work/build.py` (gọi hàm `art/tools/process_sprite.py`, không sửa tool chung): cắt góc phần tư, lọc trung vị, xoá nền + khử viền hồng,
  frame đầy và cạn **cùng tỉ lệ thu nhỏ**, đặt giữa đáy, viền ngoài 2 px (prop, STYLE §4), ép bảng §6, dời dọc để đáy đúng ô − 9.
  - Huyền thiết: bảng màu ép đá đen thành xanh đen → ép lại 3 tông `#2B2A30 / #31236B / #5A2E8F` (giữ vết nứt tím sáng).
    Frame cạn: bỏ hết ánh tím → đá xám đen xỉn `#2B2A30 / #524D4A / #6E6A62` (`dull_stone`), không phát sáng, giữ hình và pivot.
  - Thảo dược cạn: AI vẽ gốc thân màu nâu gỗ → đổi sang 3 tông cỏ `#5E8F45 / #6AA04B / #8FC266`.
  - Hào quang (chỉ frame đầy của node quý): vẽ bằng script, 1 màu bảng §6, alpha giảm dần theo khoảng cách tới viền vật (7 px ở 1x, 8 px cho cổ thụ),
    không viền, không kéo xuống dưới hàng pivot. Đom đóm / đốm sáng: chấm 2 tông, không viền.
- Kiểm tra: `work/check.py`; preview: `work/preview.py`; xem nhanh: `work/contact.py <out.png> [scale]`.

| Ảnh gốc | Nội dung | Task id |
|---|---|---|
| `nodes_basic_v1` | đầy: quặng sắt, quặng đồng, thông, thảo dược | 01a1aae4-13a7-7268-a1b6-14f5fac024b8 |
| `nodes_rare_v1` | đầy: mạch ngọc, huyền thiết, linh chi, cổ thụ | 01a1aae4-13c5-74ce-b448-403ee899cc29 |
| `nodes_basic_depleted_v1` | cạn của 4 node cơ bản | 01a1aae5-87bd-752a-8066-5ac075cbb453 |
| `nodes_rare_depleted_v1` | cạn của 4 node quý | 01a1aae5-87bc-74b2-94b5-ca8d69f15cbd |

Prompt: `source/prompts/*.txt`, ảnh gốc + json + log: `source/raw/`.

## Kiểm tra (§10)
- Màu ngoài bảng §6 (tính cả hào quang, đom đóm): **0 px** ở cả 8 file 1x và 8 file @2x.
- Hàng thấp nhất: **87** (ô 96) / **151** (ô 160) ở cả 2 frame mọi file = ô − 9 ✔ (@2x: 175 / 303 = 2×ô − 17, tương ứng 16 px @2x; `check.py` in đúng mốc này cho @2x).
- Chạm mép frame: không (lề nhỏ nhất 3 px — hào quang cổ thụ hai bên). Lem magenta: 0 px.
- Nhìn chính diện, không isometric; nguồn sáng trên-trái theo ảnh gốc.
- Tỉ lệ: thông ≈ cao bằng nhân vật (84 px vs 96), cổ thụ ≈ 1,5 lần nhân vật, đá quặng ~ nửa thân người. Xem 50% vẫn phân biệt được sắt (cục xám) / đồng (cục cam) / ngọc / huyền thiết.
- Preview: `preview_nodes.png` (đầy + cạn trên nền mỏ / rừng / cỏ / đồi, kèm `hero_chien_nam_down` để so cỡ), `preview_nodes_50pct.png`.

## Credit
4 lần gọi `nano-banana` × 3 = **12 credit** (số trong .json bị lẫn nhánh khác chạy song song). Số dư sau khi xong: 294.

## Ghi chú cho lập trình (không sửa code — chỉ ghi lại)
1. Khi có ảnh, `node_view.gd` **không** vẽ hào quang/đom đóm động nữa (chỉ chạy ở nhánh vẽ thay thế). Hào quang đã vẽ sẵn trong frame đầy
   (tĩnh). Nếu muốn nhấp nháy: vẫn gọi `_aura()` trước `draw_texture_rect_region` khi `active and kind in RARE`, hoặc điều chỉnh `modulate.a`.
2. Nhãn tên đặt cao `ty` theo bản vẽ cũ (cổ thụ −166, cây −98, mạch ngọc −72, còn lại −56). Với ảnh mới: cây thông cao ~84 px → −98 vẫn ổn;
   cổ thụ đỉnh ≈ −143 → −166 ổn; quặng/thảo dược đỉnh ≈ −55 → nhãn −56 sát đỉnh, nên đổi thành ~ −66.
