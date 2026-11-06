# Áo choàng P5 Long Văn + P6 Thiên Tướng (dùng chung mọi hệ / giới) — 2026-11-06

**Credit (key 2, sổ `K2:P56-cape`): 9/25** — 1 ảnh pro (`raw/cape_up_p56_v1.png`), không phác, không làm lại.

## Giao (client/assets/sprites, bản 1x)
- `cape_p{5,6}_{down,side,up}.png` + `.json` (ô 64×64, neo giữ như P1–P4: down/up (32,7), side (46,7)).
- `icon_cape_p{5,6}.png` (64×64, cắt từ ảnh nhìn từ sau như P1–P4).
- `sprites_entries.json` (6 mục cape_p5/p6, cùng mẫu P1–P4) — luồng chính gộp vào sprites.json.
- **`cape_anchor.json` KHÔNG đổi**: neo theo hướng nằm ở `image.anchor` (dùng chung mọi phẩm), ô vẫn 64×64.

## Thiết kế
- P5: vải đen tuyền (#2B2A30, nếp sáng lam xám #374C5A/#4A5A78), viền vàng kim ở gấu + cổ, rồng vàng thêu sau lưng, khoá ngọc bích ở cổ.
  Hướng down (mặt lót) bỏ rồng (`lining_p5`), chỉ giữ viền vàng + khoá ngọc; tối ×0,9.
- P6: đỏ son #B8322A, viền VÀNG dày ở gấu, hai mép và cổ, mây vàng trên gấu. Dài hơn P4 rõ: tới mắt cá.
  Hướng down (mặt lót) tối ×0,82 (P1–P4 dùng ×0,72, ở P6 sẽ thành nâu).
- Không có hào quang.

## Kích thước (1x, chiều cao áo up / down / side)
- P1–P4 và P5: 38 / 44 / 41 (tới bắp chân).
- P6: 47 / 53 / 50, vạt side loe 27 (P1–P5 loe 23). Gấu áo cách cổ (hero y≈67): up khoảng 44 px (mắt cá, y≈111), down 50 (y≈117), side 47; chân ở y=119.
- bbox 1x: p6_up [14,3,49,51], p6_down [4,3,59,57], p6_side [11,3,44,54]: lề dưới còn ≥ 6 px, nên **không cần ô lớn hơn**.
  Ghi chú: client (`gear_draw.gd`) vẽ cả texture tại neo `cape_anchor.json image.anchor[dir]` và không đọc kích thước ô từ `cape_p<n>_<dir>.json`.
  Nếu sau này cần ô cao hơn 64, chỉ cần giữ neo (32,7)/(46,7) ở góc trên-trái là chạy, không phải sửa code.

## Cách làm (`tools/cape56.py`, `tools/preview56.py`)
1. Gọi pro 1 lần, ref = `gear/cape/raw/cape_up_v1.png`. Ảnh ra 3 áo nhìn từ sau: P4 (bản chép làm thước) | P5 | P6. Prompt ở `prompts/cape_up_p4p5p6.txt`.
2. `cape56.py` cắt 3 áo, bỏ áo P4, dựng up/down/side theo cách của `gear/cape/tools/cape.py`, chạy kèm icon.
   P5 qua `tone_p5`: vải tối đưa về #2B2A30, nếp sáng đưa về #4A5A78 để ở 1x không thành khối đen liền viền mà cũng không lẫn với lam P4.
3. Viền ngoài 2 px, ép màu §6, ra 1x.

## Kiểm tra
- 0 màu ngoài §6 (16 file 1x + @2x). Mỗi file 1 mảnh. Không ảnh nào chạm mép ô.
- `preview_capes_p56.png`: cột P4 | P5 | P6 × (idle#0, walk#2, die#5, ride_walk#2 có ngựa ngua_nau đặt như entity_view), hàng = 6 hero × 3 hướng (giáp + mũ P4).
  Áo P6 khi cưỡi: side nằm trên hông ngựa, không thò xuống dưới bụng; up dừng trên mông ngựa (mount up_fg vẽ đè sau); down chỉ lộ 2 dải vàng hai bên.
- GIF: `preview/cape_{chien_nam,muu_nu}_p6_<dir>_{walk,ride_walk}.gif`.

## Cần AD xem
- P6 chọn đỏ son, không chọn trắng ngà, để tách khỏi giáp P6 trắng ngà và áo muu trắng.
- Rồng P5 ở 1x chỉ còn là một nét chữ S vàng; ở icon thì đọc ra rồng.
- Lúc ngã (die) hướng side, vạt P6 lòi ra ở phía chân, giống P1–P4 nhưng dài hơn.
