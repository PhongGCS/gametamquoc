# Nhánh C — icon trang bị P1–P4 (2026-11-05)

**Kết quả:** đủ 56/56 icon 64×64, đạt §10, đã chép bản 1x vào `client/assets/sprites/`.
**Credit theo sổ:** 24/25. Đây là 8 tờ nano-banana × 3; 4 lần dính lỗi 429 (hàng chờ đầy) không tạo task nên tính 0.
Không vẽ khung độ hiếm: `item_slot.gd` tự vẽ.

## Tên file (KE_HOACH_TRANG_BI §2.3)
- Theo hệ × phẩm: `icon_<slot>_<hệ>_p<n>.png`, với slot ∈ boots (giày), ring (nhẫn), glove (bao tay), belt (đai lưng); hệ ∈ chien / muu / cung; n = 1..4. Tổng 48 icon.
- Dùng chung 3 hệ: `icon_neck_p<n>.png` (dây chuyền), `icon_jade_p<n>.png` (ngọc bội), 8 icon.
- `bao tay` / `đai lưng` / `ngọc bội` là ô mới, chưa có trong §2.3. Tên slot `glove` / `belt` / `jade` do nhánh này tự đặt, lập trình cần thêm vào bảng ô trang bị.
- Mục cho `sprites.json`: `sprites_entries.json` (luồng chính gộp).

## Cách làm
1. 8 tờ Meshy nano-banana (image-to-image). Ref style là `art/icons/source/raw/items_b_v1.png`, nền magenta. Prompt và raw nằm trong `source/`.
   - **Lỗi bố cục:** AI KHÔNG giữ lưới 3×3 (ra 4×3, 4×4, có ô trùng hoặc ô thừa chép từ ref), nên cắt theo khối vật thể (`tools/objects.py`, ảnh đánh số `source/raw/*_objs.png`) rồi gán tên trong bảng `MAP` của `tools/make.py`.
   - **Làm lại (`g7`, `g8`):**
     - đai lưng P3 có màu hệ;
     - giày P4, bao tay P4 chien, ngọc bội P3/P4;
     - đai P4 chien/cung, bao tay P4 muu, đai P2 muu.
2. **Hậu kỳ (0 credit):**
   - `despill`: khử ánh magenta loang theo hue 270°–345°. Sắt ngả tím đưa về xám trung tính; viền tím sẫm đưa về nâu sẫm. Đỏ thật không đụng.
   - `recolor`: đổi điểm nhấn đỏ AI vẽ nhầm sang màu hệ, dùng cho giày P3 muu/cung và bao tay P3 muu.
   - Cặp găng P4 muu bị AI vẽ rời 2 chiếc, được ghép đôi lại.
3. **Như `art/icons/make_icons.py`:** vật thể vừa 112 px trong ô @2x 128, viền ngoài 2 px, mép sắc, ép màu §6, thu về 64. Bản @2x để ở `out/`, không chép vào client.

Chạy lại:
```
uv run --python 3.12 --with pillow --with numpy --with scipy python art/gear/C/tools/make.py
uv run --python 3.12 --with pillow --with numpy --with scipy python art/gear/C/tools/preview_check.py
```

## Kiểm tra (`tools/preview_check.py`)
- 0 màu ngoài bảng §6 (1x và @2x), 0 điểm magenta, không chạm mép, không đốm rời.
- Cạnh dài mọi món đều 58 px (đồng đều).
- Ảnh duyệt: `preview_icons.png` (hàng = món/hệ, cột = P1..P4, nền gỗ như ô túi đồ, ×2), đã xem bằng mắt.

## Cần AD xem
- **Đai lưng P4 chien và cung:** dù đã làm lại 2 lần, vẫn trông như da sáng màu với khoá và đai giữ bằng đồng, không ra thép bóng như muu P4. Vẫn khác rõ P3 (sắt sẫm).
- **Bao tay P4 cung:** thép + xanh lá, hơi giống P3 cung (xanh lá sẫm).
- **Nhẫn:** P2 cả 3 hệ cùng thân đồng, chỉ khác màu đá; P1 là nhẫn gỗ khắc hổ, chỉ khác màu dây.
- **Ngọc bội P1/P2:** khá giống nhau (đĩa ngọc nhạt và đậm).
- **Đai lưng P1:** mặt trong dải vải ánh hồng. Đây là tông bóng của màu be (§5), không phải magenta (máy đã kiểm 0 magenta).
