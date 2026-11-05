# Đánh bóng icon — 2026-11-06

**Credit (key 2, sổ `K2:icon`): 6/20** (2 tờ nano-banana).

- **Đai lưng P2–P4 (cả 3 hệ, 9 icon):** đổi sang dáng đai DẸT nằm ngang, khoá chữ nhật ở giữa, không còn tròn như vòng cổ.
  - **Phẩm:** P2 da thuộc + đinh đồng; P3 sắt sẫm / băng màu hệ + khoá bạc; P4 thép sáng + khoá đồng.
  - **Màu hệ:** chien đỏ, muu lam / trắng, cung xanh lá. Riêng muu P4: AI vẽ băng đỏ, đã đổi sang lam bằng `recolor`.
  - **Lỗi bố cục:** AI vẽ 4 hàng thay vì 3 nên bỏ hàng 0 thừa; bảng gán ô nằm trong `tools/make2.py`.
- **Dây chuyền P1** (`icon_neck_p1`): dây gai, hạt gỗ, mặt **nanh hổ gỗ**; khác hẳn ngọc bội P1 (đĩa ngọc tròn). 3 phương án khác (nanh xương, chuông đồng, cá gỗ) để trong `raw/neck_p1_v1.png`.
- **Xử lý:** dùng lại hàm của nhánh C (`gear/C/tools/make.py`): cắt theo khối, khử ánh magenta, ô 128 → 64, viền 2 px, ép §6.
  0 màu ngoài §6, không chạm mép. Đã chép đè 1x vào client (cùng tên, mục trong `sprites.json` không đổi).
- **Ảnh duyệt:** `preview_icons_fix.png`, hàng trên là bản trước (C), hàng dưới là bản sau, cạnh đó có ngọc bội P1 để so.
- **Cần AD xem:** đai P3 của muu / cung là băng vải sọc màu hệ + khoá bạc, chưa phải lá sắt như chien P3. Vẫn khác rõ P2 (da) và P4 (thép sáng).
