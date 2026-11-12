# Hệ chế tạo trang bị

Code: `server/src/craft.rs` (quy tắc + số liệu), client `client/scripts/ui/forge_tab.gd` (4 tab lò rèn).

## 1. Nguyên tắc
- **Trang bị không rơi, không bán**: chỉ có từ chế tạo ở lò rèn.
  - Quái và boss rơi nguyên liệu.
  - Rương P1–P6 mở ra nguyên liệu.
  - Thợ rèn chỉ còn bán Đá Cường Hóa.
- Thú cưỡi không tính là trang bị: vẫn mua ở Mã phu.

## 2. Nguyên liệu
**Sơ cấp: 5 họ, mỗi họ 6 cấp.** Cấp nguyên liệu khớp phẩm đồ: cấp 1 = P1 (cấp 1–29) … cấp 6 = P6 (cấp 150–180).

| Họ | Cấp 1 | Cấp 2 | Cấp 3 | Cấp 4–6 |
|---|---|---|---|---|
| Gỗ | `go` | `nl_go_2` | `go_co_thu` | `nl_go_4..6` |
| Sắt | `quang_sat` | `nl_sat_2` | `huyen_thiet` | `nl_sat_4..6` |
| Vải | `nl_vai_1` | `nl_vai_2` | `nl_vai_3` | `nl_vai_4..6` |
| Da Mềm | `da_thu` | `nl_da_2` | `nl_da_3` | `nl_da_4..6` |
| Ngọc | `nl_ngoc_1` | `ngoc_bich` | `nl_ngoc_3` | `nl_ngoc_4..6` |

- Một số cấp dùng lại id cũ, nên nhiệm vụ, điểm khai thác và bảng rơi cũ không phải sửa.
- `quang_dong` (Quặng Đồng) được thay bằng Ngọc cấp 1:
  - Mỏ Đồng đổi tên thành **Mỏ Ngọc Thô**.
  - Đồ trong túi tự đổi khi đăng nhập.

**Nguồn nguyên liệu sơ cấp:**
- **Điểm khai thác:** ra nguyên liệu đúng cấp của vùng.
- **Quái thường:** 25 % rơi 1 viên đúng cấp vùng.
- **Boss:** rơi 3 loại, mỗi loại 3–6 viên.
- **Rương P*n*:** 3 loại nguyên liệu cấp *n*, kèm nguyên liệu cao cấp và đá Ngũ Hợp tuỳ phẩm.

**Cao cấp (NPC Phú Ông bán):** Gỗ Sưa, Bạc, Tơ Lụa, Da Cứng, Thủy Tinh.
- Mỗi họ sơ cấp đi kèm một loại cao cấp: Gỗ → Gỗ Sưa, Sắt → Bạc, Vải → Tơ Lụa, Da → Da Cứng, Ngọc → Thủy Tinh.
- Phú Ông có ở Trác Quận và cạnh thợ rèn mỗi vùng. Ông bán cả Đá Ngũ Hợp và Đá Ngũ Hợp Cao Cấp.

**Hợp thành (lò rèn):** đặt 3, 4 hoặc 5 viên cùng loại, cùng cấp để được 1 viên cấp trên.

| Số viên | Tỉ lệ thành công |
|---|---|
| 3 | 50 % |
| 4 | 70 % |
| 5 | 100 % |

Trượt thì mất hết số nguyên liệu đã đặt.

## 3. Công thức chế đồ
Mỗi món đồ sinh tự động (`gear.rs`) có một công thức: 486 công thức, cộng 15 công thức cũ (thuốc, đồ cũ, ngựa). Nguyên liệu gồm:
- **Nguyên liệu chính:** số lượng = (6 + 3 × bậc), với bậc 0–3 trong phẩm. Vũ khí và giáp nhân 1,5.
- **Nguyên liệu phụ:** bằng một nửa nguyên liệu chính.
- **Nguyên liệu cao cấp:** chỉ từ bậc II trở lên, lấy loại đi kèm họ chính. Số lượng = bậc, riêng vũ khí và giáp nhân đôi.
- **Vàng:** bằng 1/3 giá đồ.

| Ô đồ | Chính / phụ |
|---|---|
| Đao, Thương | Sắt / Gỗ |
| Quạt | Gỗ / Vải |
| Trượng | Gỗ / Ngọc |
| Cung | Gỗ / Da |
| Nỏ | Gỗ / Sắt |
| Giáp | chiến: Sắt / Da · mưu: Vải / Ngọc · cung: Da / Vải |
| Mũ | chiến: Sắt / Vải · mưu: Vải / Ngọc · cung: Da / Vải |
| Giày | Da / Vải |
| Bao tay, Đai lưng | Da / Sắt |
| Nhẫn | Ngọc / Sắt |
| Dây chuyền | Ngọc / Vải |
| Ngọc bội | Ngọc / Da |
| Áo choàng | Vải / Da |

## 4. Phẩm chất và dòng phụ
Đồ chế ra luôn ở phẩm chất **Trắng**. Màu đồ (ô đồ, tên, vòng sáng dưới chân) đi theo phẩm chất của từng chiếc.

| Nâng | Đá | Tỉ lệ thành công | Số dòng phụ |
|---|---|---|---|
| Trắng → Xanh | Đá Ngũ Hợp | 100 % | 1 |
| Xanh → Cam | Đá Ngũ Hợp Cao Cấp | 75 % | 2 |
| Cam → Hoàn Mỹ (xanh lá) | Đá Ngũ Hợp Tinh Khiết | 50 % | 3 |

**Quy tắc nâng:**
- Mỗi lần cần số đá bằng phẩm đồ (P1 = 1 viên … P6 = 6 viên).
- Nâng trượt thì chỉ mất đá, đồ giữ nguyên.
- Đá Ngũ Hợp Tinh Khiết không bán ở đâu. Chỉ có từ rương P5–P6 (15 %).

**Cấp phẩm:**
- Mỗi lần lên phẩm chất, đồ được tung ngẫu nhiên một cấp phẩm: Nhất, Nhị, Tam, Tứ, Ngũ phẩm. Trọng số 40/28/18/10/4.
- Hoàn Mỹ chỉ có tới Tứ phẩm.

**Luyện lại:** dùng đá của phẩm chất hiện tại để tung lại cấp phẩm và dòng phụ, chắc chắn thành công.

**Cách tính giá trị dòng phụ** = gốc × (1 + 0,2 × (cấp phẩm − 1)) × hệ số phẩm chất × (0,8 + 0,1 × phẩm đồ). Hệ số phẩm chất: Xanh 1, Cam 1,3, Hoàn Mỹ 1,7.

| Dòng | Gốc | Trần | Tác dụng |
|---|---|---|---|
| Tấn công % | 3 | | nhân công |
| Phòng thủ % | 3 | | nhân thủ |
| Chí mạng | 1,5 | | cộng % chí mạng |
| Sát thương chí mạng | 8 % | | đòn chí mạng ×1,8 + % này |
| Bỏ qua phòng thủ | 4 % | 60 % | giảm thủ của mục tiêu |
| Phản sát thương | 3 % | 30 % | trả % sát thương nhận vào cho quái hoặc người đánh |
| Giảm sát thương vật lý | 3 % | 50 % | áp cho đòn thường và đòn đập của quái, và PK hệ chiến/cung |
| Giảm sát thương phép | 3 % | 50 % | áp cho phép vùng của quái, và PK hệ mưu |
| Cộng cấp kỹ năng | +1 | +3 | chỉ có từ Cam; tính như kỹ năng cao hơn khi ra đòn |

## 5. Chưa làm (đợt sau)
- Từ tài liệu tham khảo còn các vật phẩm: Bảo hiểm, Đá may mắn (hỗ trợ cường hoá), Ngọc Huyền Minh (khoá dòng phụ), Bảo thạch và Đục (khảm ngọc), ngũ hành.
- Hình NPC Phú Ông: tạm dùng hình của Lão Trương (tạp hoá). Icon nguyên liệu và đá đã có (GPT Image, 2026-11-12).
