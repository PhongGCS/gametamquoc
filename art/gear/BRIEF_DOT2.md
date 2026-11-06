# Quy tắc chung cho agent — trang bị ĐỢT 2: P5 Long Văn + P6 Thiên Tướng (cấp 120–180), 2026-11-06

ĐỌC TRƯỚC: `art/gear/BRIEF_DOT1.md` (mọi luật đợt 1 vẫn giữ: credit, thư mục, render, quy trình, tên file, kiểm tra),
`art/gear/notes.md` (M0, quy tắc màu hệ, cỡ mũ), `docs/KE_HOACH_TRANG_BI.md`, `docs/STYLE_GUIDE.md` §6/§10.
Mẫu gần nhất đã duyệt: `art/gear/P34/{muu,chien,cung}/` (P3/P4 — đọc notes.md từng nhánh).

## Thay đổi so với đợt 1
- Thư mục nhánh: `art/gear/P56/<nhánh>/`. Agent gen.py: `P56-<nhánh>` với `--key 2` (sổ ghi `K2:P56-<nhánh>`).
- Làm lại tối đa **2 lần / ảnh**; quá thì ghi TỒN, không gọi tiếp. Hết ngân sách nhánh (exit 3) → `CẦN QUYẾT:` xin luồng chính cấp dự phòng, không tự vượt.
- KHÔNG gộp `client/assets/sprites/sprites.json` (agent tổng hợp làm), không sửa code game, không commit, không xoá `art/gear/work/meshy_archive`.

## Chủ đề phẩm
- **P5 Long Văn (cấp 120–149):** giáp ĐEN TUYỀN chạm rồng (hoa văn rồng nổi ở ngực / vai), khoá NGỌC BÍCH, viền VÀNG KIM.
  Mũ có sừng hoặc rồng nhỏ trên chóp.
  Dải màu §6 gợi ý: đen #2B2A30 → ánh xanh #4A5A78 (mặt giáp sáng) → highlight #6E6A62/#9AA3AD rất ít; vàng #D4A537 / #E8C547; ngọc #2E8B57 / #1F4E5F.
  **Tỉ lệ tông (luồng chính chỉnh 11:15):** ~55–60% diện tích giáp #2B2A30 (đen), #4A5A78 chỉ làm mặt sáng / highlight bản giáp (~30%), vàng kim viền + rồng, ngọc ở khoá. Ở 1x trên nền cỏ phải đọc là "đen + vàng", KHÔNG thành xanh lam (trùng màu hệ muu). Giáp tách khỏi viền #2A1A12 nhờ highlight + vàng.
- **P6 Thiên Tướng (cấp 150–180):** giáp thần tướng TRẮNG NGÀ #EFE8D8 + VÀNG #D4A537/#E8C547 + ĐỎ SON #B8322A, vai giáp HÌNH ĐẦU THÚ (sư tử/hổ), mũ thần tướng có cánh/lông vũ lớn.
  **Áo choàng dài KHÔNG vẽ vào sheet giáp** — áo choàng là lớp riêng (nhánh cape). **Hào quang KHÔNG vẽ** (game tự làm hiệu ứng Huyền thoại).
- **Mọi phẩm:** viền vẫn giữ màu nhận diện hệ (chien đỏ, muu lam/trắng, cung xanh lá/nâu) — ở P5 là dải viền/dây/tua; ở P6 đỏ son của chien phải khác đỏ trang trí chung (dùng ở vị trí viền hệ như P3/P4).
- **Ở 1x, P5 và P6 phải nhìn rõ là xịn hơn P4** (P4 = thép sáng viền đồng). Ảnh duyệt bắt buộc có cột P4 cạnh P5/P6.
- Mũ / sừng / cánh cao: không chạm mép ô ở mọi frame; thu mũ side 92% / up 85% như cũ; up không rộng hơn vai.

## Quy trình giáp (như P3/P4 — dùng tool đã chạy được, copy vào nhánh)
1. Phác nano hướng down (nam) → pro 3 hướng (ref1 = ảnh rig gốc hero đúng hướng, ref2 = phác). Bản nữ: ref2 = ảnh pro nam cùng phẩm (bỏ phác).
2. Căn khung, tone (dải phẩm mới + màu hệ), split mũ.
3. **Cấy tóc gốc vào sheet giáp** để tóc chung `hair_<hero>_<dir>` (client) chồng khớp: xem `P34/chien/tools/layers34.py`, `P34/cung/tools/fixcut.py`, `fixremnant.py`.
   Không xuất lớp tóc riêng theo giáp.
4. **fg tạo từ sheet render Godot GỐC (trước khi cấy)** — `P34/cung/tools/post.py` (fg), `fgcheck.py`; `P34/chien/*/tools/fg_layer.py`.
5. Kiểm: 0 màu ngoài §6 (1x + @2x), 0 mảnh rời (alpha > 40) ở giáp+mũ VÀ giáp+tóc chung, không chạm mép, đáy idle y=119, IoU Godot/Python ≥ 0,998 (lớp mặt dưới mũ được giải trình), cũ/mới lệch tâm thân ≤ ~2 px.
   Chỗ lấp thân sau tay (inpaint) phải dùng tông chất liệu trung, không lấy mẫu trúng da / màu viền.
6. Tên client: `hero_<hệ>_<giới>_p<5|6>_<dir>.png`, `helm_<hệ>_p<n>[_nu]_<dir>.png`, `hero_<hệ>_<giới>_p<n>_fg_<dir>.png`. Chỉ chép 1x.
7. `notes.md`, `sprites_entries.json` (mẫu `P34/chien/sprites_entries.json`), ảnh duyệt `preview_<hero>_p<n>.png`, overlay, GIF; thêm `preview_<hero>_p4p5p6.png` (idle/attack 3 hướng, P4 | P5 | P6).

## GIAO TIẾP BẮT BUỘC (luồng chính giám sát mỗi phút)
File `art/gear/P56/<nhánh>/STATUS.md`: APPEND 1 dòng mỗi khi bắt đầu/xong một bước, ít nhất mỗi ~3 phút khi chạy lâu:
`HH:MM | <bộ> | <bước> | <kết quả / số đo ngắn> | tiếp: <việc tiếp>`
- `CREDIT: <lý do> <số>` trước mỗi lần gọi Meshy; sau khi có ảnh, 1 dòng tự đánh giá ảnh (đúng phẩm/hướng/tư thế chưa).
- `CẦN QUYẾT: <vấn đề> — đề xuất: ...` khi lệch quy ước / cần duyệt / cần thêm credit; làm việc khác trong lúc chờ.
- Tin nhắn luồng chính đến sau mỗi lượt gọi tool: đọc, làm theo ngay, ghi `ĐÃ NHẬN: ...`.
- Xong: dòng `XONG` + báo cáo ngắn (xong/tồn từng món, credit thật, số đo, vấn đề cần AD xem, đường dẫn ảnh duyệt).
