# Nhánh P56-icon — icon 64×64 P5 Long Văn + P6 Thiên Tướng (2026-11-06)

**Kết quả:** 40/40 icon. Gồm phần A 28 icon (giày, nhẫn, bao tay, đai theo 3 hệ; dây chuyền, ngọc bội) và phần B 12 icon (giáp, mũ theo 3 hệ).
Tất cả đạt §10 và đã chép bản 1x vào `client/assets/sprites/`. Mục cho `sprites.json` nằm ở `sprites_entries.json` (40 mục, luồng chính gộp).
**Credit (key 2, `K2:P56-icon`): 21/30**, tức 7 tờ nano-banana. Không dùng pro.
Không vẽ khung độ hiếm, không vẽ hào quang.

## Phần A — tờ Meshy (`raw/`, prompt `prompts/`, gọi bằng `run.sh`)
| tờ | nội dung | ref | dùng |
|---|---|---|---|
| s1_p5_v1, s2_p6_v1 | giày/nhẫn/găng P5, P6 | lưới icon P4 (`ref/`) | **bỏ**: ref P4 quá mạnh, AI chép gần y thép xám P4 |
| s1_p5_v2 (làm lại 1) | giày/nhẫn/găng P5 | items_b (phong cách) + phác giáp chien P5 (chất liệu) | cả 9 |
| s2_p6_v2 (làm lại 1) | giày/nhẫn/găng P6 (AI vẽ 4×4) | items_b + phác chien P6 | 9/16 |
| s3_belt_neck_v1 | đai P5/P6, dây chuyền, ngọc bội P5 | lưới P4 | chỉ dây chuyền P5, P6 |
| s4_fix_v1 (làm lại 1) | đai, ngọc bội P5/P6 | items_b + phác P5 + P6 | ngọc bội P5 (ngọc xanh), P6 (ngọc ngà); đai vẽ toàn vải màu hệ nên bỏ |
| s5_belt_v1 (làm lại 2, chót) | đai P5/P6 (AI vẽ 4×2) | như trên | đai P5 (0,0), đai P6 (3,0) |

Hậu kỳ (0 credit), `tools/make_p56.py`, dùng hàm nhánh C để cắt khối, khử magenta, đặt ô 128/112, viền 2 px, ép §6 và thu 64:
- `lift` (P5): mặt đen ánh tím được đưa về ánh lam #4A5A78 hoặc #374C5A, để ở 1x không thành khối tối.
- `cuff` (găng P5): AI vẽ 3 găng giống nhau, không có màu hệ. Đã tô thân cổ găng (giữa 2 dải vàng) bằng màu hệ.
- `band` (đai): sọc màu hệ AI vẽ quá mảnh, mất ở 1x. Đã tô 1/3 dưới thân đai (trừ khoá) bằng màu hệ. Mỗi phẩm dùng 1 dáng đai chung cho 3 hệ.
- `ivory` (P6): ngà bị ép §6 thành màu da/hồng nên giảm bão hoà để về #EFE8D8. Riêng nhẫn P6: thân vòng đồng được đổi sang ngà để khác nhẫn đồng P4.

## Phần B — giáp, mũ (`tools/cut_armor.py`)
Cắt từ ảnh pro hướng down mà nhánh giáp đã đánh giá ĐẠT: `gear/P56/<hệ>/source/raw/<hệ>_nam_p{5,6}_down_v1.png` (chỉ đọc).
Toạ độ cắt (ảnh 896×1200) ghi trong bảng `P` của tool.
- **Giáp:** thân từ cổ tới mép vạt. Giữ dải vai rộng (vai giáp đầu rồng / đầu sư tử). Dưới vai chỉ giữ khoảng x của thân, bỏ tay và da (cổ, bàn tay). Lấp lỗ do hoa văn ngà bị nhận nhầm là da.
- **Mũ:** bỏ da ngoài mặt (tai). Vùng mặt (bao lồi khối da) tô màu lòng mũ tối #2B2321, rồi cắt ngang ở 42% chiều cao mặt (ngang mắt), nên chỉ còn dải lòng mũ thấp.
  Cung: chặn x để bỏ ống tên.
- **P5:** mặt lam-xám của ảnh pro được làm tối 22% (`darken`), hợp tone "đen tuyền" mà nhánh giáp đang dùng.
- **Nếu nhánh giáp vẽ lại ảnh down:** sửa đường dẫn hoặc toạ độ trong `P` rồi chạy lại. Icon cắt từ ảnh pro chưa tone, nên màu có thể lệch nhẹ so với sprite đã tone.

## Chạy lại
```
uv run --python 3.12 --with pillow --with numpy --with scipy python gear/P56/icon/tools/make_p56.py
uv run --python 3.12 --with pillow --with numpy --with scipy python gear/P56/icon/tools/cut_armor.py
uv run --python 3.12 --with pillow --with numpy --with scipy python gear/P56/icon/tools/preview_p56.py
uv run --python 3.12 python gear/P56/icon/tools/deliver.py      # chép 1x vào client + sprites_entries.json
```

## Kiểm tra (`preview_p56.py`)
- 40 icon: 0 màu ngoài §6 (1x và @2x), 0 magenta, không chạm mép, không đốm rời. Cạnh dài mọi món đều 58 px, như P1–P4.
- **Ảnh duyệt** `preview_icons_p56.png`: mỗi hàng một món/hệ, các cột P4 | P5 | P6, nền ô túi đồ, ×2.
  Cột P4 của giáp/mũ là icon dự phòng server đang dùng (`icon_giap_sat` / `icon_mu_sat`), vì chưa có icon giáp/mũ P4 riêng.

## Cần AD xem
- **Đai:** dáng dài dẹt nên ở 1x khá mảnh. Dải màu hệ là tô hậu kỳ. Khoá P5 (vàng + ngọc) và khoá P6 (đầu sư tử) nhỏ.
- **Găng P5/P6:** chỉ vẽ 1 chiếc, còn P1–P4 vẽ một đôi.
- **Nhẫn:** nhẫn P5 (vàng + hạt ngọc) và P6 (ngà + đế hoa vàng) cùng dáng nhẫn P4, khác nhau chủ yếu ở màu.
- **Ngọc bội P5:** đĩa ngọc xanh sẫm, khá nhỏ trong ô vì dây treo dài.
- **Mũ:** nhìn thẳng, có dải lòng mũ tối, đáy cắt ngang. Mũ muu P5 tối (đen + vàng).
- **Màu P5 lệch giữa 2 phần:** phần A ánh lam #4A5A78 theo brief, còn giáp cắt (phần B) tối hơn theo tone "đen tuyền" của nhánh giáp.
