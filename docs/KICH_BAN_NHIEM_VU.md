# Anh Hùng Tam Quốc — Kịch bản nhiệm vụ (Giai đoạn 2, cấp 1–180)

Tài liệu này là nguồn để nhập dữ liệu nhiệm vụ (bước L1 trong `KE_HOACH_GD2.md`).
Lời thoại trong cột **Lời giao** và **Khi trả** là chữ hiện trong game, có thể chép thẳng.

## 0. Quyết định đã chốt (2026-11-06)

- **Cấp tối đa 180.** Mỗi vùng mới khoảng 30 cấp, khớp 6 phẩm trang bị (P1 cấp 10–29 … P6 cấp 150–180).
- **Thêm 30 map mới** = 6 vùng mới × 5 map. Cộng 5 map Trác Quận là **35 map, 7 vùng**.
- Thêm **vùng 7: Ích Châu – Hán Trung** (211–219). Kết giai đoạn 2 khi Lưu Bị xưng Hán Trung Vương.

| # | Vùng (năm) | Cấp | Phẩm đồ | Map trung tâm | 4 map dã ngoại (map cuối có boss) |
|---|---|---|---|---|---|
| 1 | Trác Quận (184) ✅ | 1–12 | P1 | Thành Trác Quận | Rừng Đông · Đồi Bắc · Mỏ Đá Nam · Trại Khăn Vàng |
| 2 | Quảng Tông, Ký Châu (184) | 12–30 | P1 | Doanh trại Lư Thực | Đồng Lúa Hoang · Đầm Lầy Cự Lộc · Rừng Phù Chú · **Thành Quảng Tông** |
| 3 | Lạc Dương, Hổ Lao (190) | 30–60 | P2 | Doanh trại Liên quân Toan Táo | Đường Tị Thủy · Lạc Dương Cháy · Hoàng Cung Đổ Nát · **Hổ Lao Quan** |
| 4 | Từ Châu, Hạ Phì (194–199) | 60–90 | P3 | Thành Từ Châu | Bến Sông Hoài · Núi Mang Đãng · Đồng Hạ Bi · **Thọ Xuân** |
| 5 | Quan Độ, Hà Bắc (200) | 90–120 | P4 | Doanh trại Quan Độ | Bạch Mã · Bến Diên Tân · Ô Sào · **Thành Nghiệp** |
| 6 | Kinh Châu, Xích Bích (207–208) | 120–150 | P5 | Thành Tân Dã | Bác Vọng Pha · Dốc Trường Bản · Giang Lăng · **Xích Bích** |
| 7 | Ích Châu, Hán Trung (211–219) | 150–180 | P6 | Doanh trại Gia Manh Quan | Lạc Phượng Pha · Rừng Ba Thục · Định Quân Sơn · **Hán Trung** |

Mỗi map dã ngoại phủ khoảng 7–8 cấp. Quái map sau mạnh hơn map trước.

## 1. Quy tắc chung

**Loại nhiệm vụ** (đều đã có trong server, không cần cơ chế mới):

| Loại | Nghĩa |
|---|---|
| `talk` | Nói chuyện với NPC đích (có thể ở map khác, kể cả NPC đứng ngoài map dã ngoại) |
| `kill` | Diệt N con quái |
| `collect` | Thu N vật phẩm nhiệm vụ (rơi từ quái được ghi trong bảng) |
| `gather` | Khai thác N node |
| `craft` | Đúc 1 món ở lò rèn |

**Cần thêm vào dữ liệu nhiệm vụ** (nhỏ, làm trong L1):
- Trường `done` — câu NPC nói khi trả nhiệm vụ (cột **Khi trả**). Đây là chỗ kể chuyện chính.
- NPC đứng trên map dã ngoại (Xe tù Lư Thực, Tôn Kiên, Triệu Vân…), ghi ở bảng NPC từng vùng.
- **Mở vùng:** vào được map trung tâm vùng N khi đạt cấp tối thiểu **và** xong nhiệm vụ boss vùng N−1.
- **Nhiệm vụ lặp lại:** đề xuất giới hạn **5 lần mỗi ngày** cho mỗi nhiệm vụ (hiện chưa giới hạn).

**Thưởng tính theo công thức**, để khỏi sửa tay khi đổi đường cong EXP. `E(lv)` = EXP cần để lên cấp kế tiếp ở cấp `lv`.

| Kiểu nhiệm vụ | EXP | Vàng |
|---|---|---|
| `talk` | 15% E(lv) | lv × 20 |
| `kill` / `collect` / `gather` thường | 40% E(lv) | lv × 40 |
| Hạ tinh anh | 80% E(lv) | lv × 60 |
| Hạ boss vùng | 150% E(lv) | lv × 150 |
| Lặp lại | 15% E(lv) | lv × 15 |
| Phụ | 25% E(lv) | lv × 25 |

Cột **Thưởng thêm** chỉ ghi vật phẩm đặc biệt ngoài EXP và vàng.
`Rương phẩm X` = rương mở ra 1 món trang bị ngẫu nhiên đúng hệ, cấp gần cấp nhiệm vụ.

Mã nhiệm vụ: `q<vùng>_<số>` (chính), `sp<vùng>_<số>` (phụ), `qd<vùng>_<số>` (lặp lại). Vùng 1 giữ mã cũ `q1`–`q8`, `qd1`.

---

## Vùng 1 — Trác Quận (cấp 1–12) · bổ sung

Tuyến chính `q1`–`q8` giữ nguyên (xem `COT_TRUYEN.md`). Thêm câu khi trả cho `q8` và nhiệm vụ nối sang vùng 2, cùng 3 nhiệm vụ phụ cho 5 quái mới của vùng 1.

| Mã | Tên | NPC | Loại · mục tiêu | Cấp | Lời giao | Khi trả | Thưởng thêm |
|---|---|---|---|---|---|---|---|
| q8 *(sửa)* | Trảm Trình Viễn Chí | Lưu Bị | kill `trinh_vien_chi` ×1 | 10 | *(giữ)* | "Giặc ở Trác Quận đã tan. Nghe nói thầy ta là Lư Thực đang vây Trương Giác ở Quảng Tông, chính lúc cần người." | Rương phẩm P1 |
| q9 | Lên đường Quảng Tông | Lưu Bị | talk `lu_thuc` | 12 | "Ta dẫn năm trăm nghĩa binh đi trước. Ngươi qua Trạm dịch, đến doanh trại Lư Trung Lang ở Quảng Tông gặp ta." | (Lư Thực) "Huyền Đức có người như ngươi, ta yên lòng. Ở đây giặc đông gấp mười Trác Quận." | — |
| sp1_1 | Lợn rừng phá ruộng | Trương Phi | kill `lon_rung` ×10 | 2 | "Lũ lợn rừng ủi nát ruộng dưa nhà lão hàng xóm. Đi dạy chúng một bài!" | "Tối nay có thịt nướng! Ha ha!" | — |
| sp1_2 | Gấu nâu trong rừng | Trương Phi | kill `gau_nau` ×6 | 6 | "Tiều phu bảo trong Rừng Đông có gấu to bằng con trâu. Ngươi dám đi không?" | "Khá lắm! Da gấu này may áo được đấy." | 1 Đá Cường Hóa Cao Cấp |
| sp1_3 | Thủ lĩnh sơn trại | Quan Vũ | kill `son_tac_dau_muc` ×1 | 7 | "Bọn sơn tặc Đồi Bắc có kẻ cầm đầu. Chặt đầu rắn thì thân rắn tự tan." | "Ngươi dùng binh có phép tắc. Tốt." | Rương phẩm P1 |

`khan_vang_phu_thuy` và `khan_vang_ky_binh` chỉ thả thêm vào Trại Khăn Vàng, không cần nhiệm vụ riêng.

---

## Vùng 2 — Quảng Tông, Ký Châu (184) · cấp 12–30

**Chuyện:** Trung Lang Tướng **Lư Thực**, thầy cũ của Lưu Bị, vây **Trương Giác** ở Quảng Tông. Hoạn quan Tả Phong đòi hối lộ không được, vu cho Lư Thực trễ quân. Lư Thực bị bắt bỏ xe tù giải về kinh. Trương Phi đòi phá xe tù, Quan Vũ can. Tướng thay là **Đổng Trác** đánh thua, nghĩa quân cứu hắn. Đổng Trác hỏi chức tước, biết là áo vải thì khinh bạc; Trương Phi suýt rút kiếm (gieo mầm cho vùng 3). Anh em Trương Giác dùng yêu thuật gọi gió cát; nghĩa quân dùng máu thú phá phép, trảm **Trương Bảo**, **Trương Lương**, cuối cùng hạ **Trương Giác** ở thành Quảng Tông.

**NPC doanh trại:** Lư Thực (giao chính, đến q2_05) · Lưu Bị (giao chính từ q2_06) · Trương Phi (lặp lại) · Quan Vũ (gợi ý boss, lặp lại) · Quân y Hoa Đà *(trẻ)* (bán thuốc) · Thợ rèn quân doanh · Trạm dịch · Thủ kho.
**NPC trên map dã ngoại:** Xe tù Lư Thực (Đồng Lúa Hoang, đường lớn) · Đổng Trác (Đầm Lầy Cự Lộc, sau q2_06).

**Quái và map:**

| Map | Cấp | Quái |
|---|---|---|
| Đồng Lúa Hoang | 12–18 | `tin_do_thai_binh` 12 · `luc_si_khan_vang` 15 |
| Đầm Lầy Cự Lộc | 18–24 | `ran_dam_lay` 18 · `cung_thu_khan_vang` 20 · `hac_ho` 22 |
| Rừng Phù Chú | 24–28 | `dao_si_hoang_can` 24 · `quy_binh_phu_chu` 25 · tinh anh `truong_bao` 26 |
| Thành Quảng Tông | 28–30 | `quy_binh_phu_chu` · tinh anh `truong_luong` 28 · boss `truong_giac` 30 |

**Vật phẩm nhiệm vụ:** `mat_ran` Mật Rắn (rơi `ran_dam_lay`) · `huyet_hac_ho` Huyết Hắc Hổ (rơi `hac_ho`).

| Mã | Tên | NPC | Loại · mục tiêu | Cấp | Lời giao | Khi trả | Thưởng thêm |
|---|---|---|---|---|---|---|---|
| q2_01 | Lương thảo nghĩa quân | Lư Thực | kill `tin_do_thai_binh` ×20 | 12 | "Tín đồ Thái Bình đốt ruộng, cướp xe lương của ta. Dọn sạch Đồng Lúa Hoang." | "Đường lương thông rồi. Quân ta có cơm ăn mới có sức đánh." | 10 Bình Máu Vừa |
| q2_02 | Lực sĩ chặn đường | Lư Thực | kill `luc_si_khan_vang` ×20 | 15 | "Bọn lực sĩ khăn vàng to như hộ pháp, một mình chặn cả đoàn xe. Chớ đánh tay đôi, dùng chiêu cho khéo." | "Ngươi đánh khá lắm. Huyền Đức chọn người không lầm." | — |
| q2_03 | Xe tù | Lưu Bị | talk `xe_tu_lu_thuc` | 17 | "Có chuyện rồi! Triều đình sai bắt thầy ta giải về kinh. Ra đường lớn Đồng Lúa Hoang, xem thầy có dặn gì không." | (Lư Thực trong xe tù) "Tả Phong đòi hối lộ, ta không có. Đừng để Dực Đức làm liều. Trương Giác còn đó, các ngươi đánh thay ta." | — |
| q2_04 | Đầm lầy rắn độc | Lưu Bị | collect `mat_ran` ×10 | 18 | "Lính ta bị rắn đầm lầy cắn, chân sưng tím. Lấy Mật Rắn về cho quân y làm thuốc giải." | "Quân y bảo đủ thuốc cho cả doanh. Đa tạ." | 10 Thuốc Giải Độc |
| q2_05 | Cứu Đổng Trác | Lưu Bị | kill `cung_thu_khan_vang` ×25 | 20 | "Quân triều đình của Đổng Trác bị cung thủ Khăn Vàng vây giữa đầm. Dù sao cũng là quân Hán, phải cứu." | (Đổng Trác) "Các ngươi giữ chức gì? … Áo vải à? Lui ra." — (Trương Phi) "Ta cứu mạng hắn mà hắn coi ta như cỏ rác! Để ta chém!" — (Lưu Bị) "Dực Đức, thôi đi." | Rương phẩm P1 |
| q2_06 | Máu phá yêu thuật | Quan Vũ | collect `huyet_hac_ho` ×10 | 22 | "Trương Bảo làm phép, gió cát mù trời, quân ta tự đánh lẫn nhau. Người xưa nói máu thú dữ phá được tà thuật. Đem Huyết Hắc Hổ về." | "Tẩm máu vào tên và cờ. Lần này phép của hắn hết linh." | — |
| q2_07 | Đốt bùa giấy | Quan Vũ | kill `quy_binh_phu_chu` ×25 | 24 | "Rừng Phù Chú có binh lính làm từ giấy bùa, chém rồi lại đứng dậy. Diệt hết trước khi đánh Trương Bảo." | "Tro bùa bay đầy rừng. Đường đến Trương Bảo đã mở." | — |
| q2_08 | Địa Công Tướng Quân | Lưu Bị | kill `truong_bao` ×1 | 26 | "Trương Bảo trốn sau trận bùa giữa Rừng Phù Chú. Đem máu thú phá phép rồi trảm hắn." | "Gió cát tan rồi! Quân Khăn Vàng kêu khóc chạy về Quảng Tông." | Rương phẩm P1 |
| q2_09 | Nhân Công Tướng Quân | Lưu Bị | kill `truong_luong` ×1 | 28 | "Trương Lương giữ cổng thành Quảng Tông, sức địch muôn người. Hạ được hắn thì thành vỡ." | "Cổng thành mở. Chỉ còn Trương Giác." | — |
| q2_10 | Thiên Công Tướng Quân | Lưu Bị | kill `truong_giac` ×1 | 29 | "Trương Giác đứng trên đàn tế gọi sấm. 'Trời xanh đã chết'? Hôm nay cho hắn biết trời nào còn sống." | "Loạn Khăn Vàng đến đây coi như dẹp xong. Nhưng nghe nói Đổng Trác vào kinh, phế vua… Thiên hạ chưa yên đâu." | Rương phẩm P1 (Sử thi) · 1 Huyết Ngọc |
| q2_11 | Hịch chư hầu | Lưu Bị | talk `tao_thao` | 30 | "Tào Mạnh Đức phát hịch kêu gọi chư hầu đánh Đổng Trác. Ngươi đến Toan Táo trước, ta theo Công Tôn Toản đến sau." | (Tào Tháo) "Lại một người của Lưu Huyền Đức? Tốt, liên quân đang cần người dám đánh." | — |

**Phụ / lặp lại:**

| Mã | Tên | NPC | Loại · mục tiêu | Cấp | Lời giao |
|---|---|---|---|---|---|
| sp2_1 | Cứu đói dân chạy loạn | Quân y | gather `thao_duoc` ×15 | 13 | "Dân chạy loạn đói lả bên đường. Hái thảo dược về nấu cháo thuốc." |
| sp2_2 | Đạo sĩ Hoàng Cân | Quan Vũ | kill `dao_si_hoang_can` ×20 | 24 | "Đạo sĩ Hoàng Cân gọi quỷ binh ra đánh. Giết người gọi thì quỷ tự tan." |
| qd2_1 | Diệt lực sĩ | Trương Phi | kill `luc_si_khan_vang` ×25 | 15 | "Ta đếm được hai mươi lăm thằng lực sĩ. Ai giết nhanh hơn, người đó mời rượu!" |
| qd2_2 | Giữ yên Rừng Phù Chú | Quan Vũ | kill `quy_binh_phu_chu` ×25 | 25 | "Bùa của chúng chưa cháy hết, quỷ binh lại dậy. Đi dẹp tiếp." |

---

## Vùng 3 — Lạc Dương, Hổ Lao (190) · cấp 30–60

**Chuyện:** **Đổng Trác** phế Thiếu Đế, lập Hiến Đế, chuyên quyền giết người. **Tào Tháo** phát hịch, mười tám lộ chư hầu hội ở Toan Táo, **Viên Thiệu** làm minh chủ. Tướng Đổng là **Hoa Hùng** chém liền mấy tướng liên quân ở Tị Thủy. **Quan Vũ** xin ra trận, Tào Tháo rót chén rượu nóng; Quan Vũ chém Hoa Hùng về, rượu vẫn còn ấm. Đổng Trác đốt Lạc Dương, dời đô về Trường An. **Tôn Kiên** vào hoàng cung đổ nát, vớt được **Ngọc tỷ truyền quốc** dưới giếng rồi giấu đi (mầm cho vùng 4). **Lữ Bố** cưỡi Xích Thố chặn hậu ở Hổ Lao Quan; ba anh em Lưu, Quan, Trương cùng đánh, Lữ Bố phải lui.

> Thứ tự map đảo nhẹ so với sử (Hổ Lao để cuối) để boss mạnh nhất nằm ở map cuối vùng.

**NPC doanh trại:** Tào Tháo (giao chính đến q3_03) · Lưu Bị (giao chính từ q3_04) · Quan Vũ · Trương Phi (lặp lại) · Viên Thiệu (minh chủ, chỉ nói chuyện) · Công Tôn Toản · Trạm dịch, tạp hóa, thợ rèn, kho.
**NPC trên map dã ngoại:** Tôn Kiên (Hoàng Cung Đổ Nát, cạnh giếng).

**Quái và map:**

| Map | Cấp | Quái |
|---|---|---|
| Đường Tị Thủy | 30–38 | `cho_san` 30 · `tay_luong_binh` 33 · tinh anh `hoa_hung` 37 |
| Lạc Dương Cháy | 38–46 | `no_thu_ho_lao` 39 · `tay_luong_ky` 42 · `thich_khach` 45 |
| Hoàng Cung Đổ Nát | 46–54 | `hoan_quan` 47 · `thiet_ve_dong_gia` 50 · tinh anh `ly_giac` 53 |
| Hổ Lao Quan | 54–60 | `thiet_ve_dong_gia` · `tay_luong_ky` · boss `lu_bo` 60 |

**Vật phẩm nhiệm vụ:** `the_ho_tich` Thẻ Hộ Tịch (rơi `tay_luong_ky`).
**Đổi bảng rơi** (theo kế hoạch GĐ2): Xích Thố chuyển sang rơi từ Lữ Bố. Trình Viễn Chí đổi sang rơi Ngựa Ô.

| Mã | Tên | NPC | Loại · mục tiêu | Cấp | Lời giao | Khi trả | Thưởng thêm |
|---|---|---|---|---|---|---|---|
| q3_01 | Chó săn Tây Lương | Tào Tháo | kill `cho_san` ×25 | 30 | "Đổng Trác thả chó săn Tây Lương đánh hơi trại ta. Diệt sạch, đừng để chúng báo tin." | "Mắt của Đổng Trác đã mù một bên." | — |
| q3_02 | Thám đường Tị Thủy | Tào Tháo | kill `tay_luong_binh` ×30 | 33 | "Hoa Hùng đóng quân ở Tị Thủy, đã chém Du Thiệp, Phan Phượng. Dò xem hắn có bao nhiêu binh." | "Hắn tự cho là vô địch, binh lính kiêu căng. Kiêu binh tất bại." | — |
| q3_03 | Rượu còn ấm | Quan Vũ | kill `hoa_hung` ×1 | 36 | "Minh chủ chê ta chỉ là mã cung thủ. Ngươi theo ta ra trận, cho họ biết thế nào là tướng." | (Tào Tháo) "Chén rượu ta rót… vẫn còn ấm! Vân Trường quả là thần nhân." | Rương phẩm P2 |
| q3_04 | Lạc Dương bốc cháy | Lưu Bị | kill `no_thu_ho_lao` ×30 | 39 | "Đổng Trác đốt Lạc Dương rồi bỏ chạy! Nỏ thủ của hắn còn bắn tên lửa vào nhà dân. Dẹp chúng đi." | "Lửa đã ngừng lan. Kinh đô bốn trăm năm… thành tro trong một đêm." | — |
| q3_05 | Dân bị lùa đi | Lưu Bị | collect `the_ho_tich` ×12 | 42 | "Kỵ binh Tây Lương lùa dân về Trường An như lùa trâu. Lấy lại thẻ hộ tịch, để dân còn đường về." | "Mấy trăm nhà được đoàn tụ. Đây mới là việc người làm tướng nên làm." | — |
| q3_06 | Thích khách trong tro | Quan Vũ | kill `thich_khach` ×30 | 45 | "Đổng Trác để thích khách trốn trong đống tro, giết lính canh ban đêm. Đi tuần cẩn thận." | "Thích khách đã tuyệt. Doanh trại ngủ yên được rồi." | — |
| q3_07 | Hoạn quan áo tím | Lưu Bị | kill `hoan_quan` ×30 | 47 | "Bọn hoạn quan theo Đổng Trác giữ hoàng cung, rải độc khắp nơi. Vào cung dẹp chúng." | "Thì ra Thập Thường Thị chưa chết hết… Thiên hạ hỏng từ bọn này." | — |
| q3_08 | Giếng hoàng cung | Lưu Bị | talk `ton_kien` | 50 | "Nghe nói Tôn Văn Đài ở giếng trong cung, đêm qua có ánh sáng ngũ sắc. Đến hỏi xem." | (Tôn Kiên) "Ánh sáng gì? Không có gì cả. … Ngươi chưa thấy gì, hiểu chứ?" — (Lưu Bị) "Nếu là Ngọc tỷ… e rằng mầm loạn lại sinh." | — |
| q3_09 | Thiết vệ Đổng gia | Quan Vũ | kill `thiet_ve_dong_gia` ×30 | 51 | "Thiết vệ của Đổng gia mặc giáp nặng, đao kiếm khó vào. Dùng chiêu đánh vùng mà phá." | "Giáp dày mấy cũng có khe." | — |
| q3_10 | Lý Giác chặn hậu | Lưu Bị | kill `ly_giac` ×1 | 53 | "Lý Giác dẫn quân chặn đường ra khỏi cung. Hạ hắn, đường đến Hổ Lao sẽ mở." | "Lý Giác bỏ chạy về Trường An. Phía trước là Hổ Lao Quan… và Lữ Bố." | Rương phẩm P2 |
| q3_11 | Tam anh chiến Lữ Bố | Lưu Bị | kill `lu_bo` ×1 | 58 | "Lữ Phụng Tiên cưỡi Xích Thố, cầm Phương Thiên Họa Kích, đánh một mình tám tướng. Ba anh em ta cùng ngươi, phải đánh cho hắn lui." | (Trương Phi) "Tam tính gia nô, chạy đâu!" — (Lưu Bị) "Liên quân mỗi người một bụng, rồi sẽ tan. Ta về Bình Nguyên, chờ thời." | Rương phẩm P2 (Sử thi) · Mảnh Phương Thiên Họa Kích |
| q3_12 | Từ Châu cầu viện | Lưu Bị | talk `dao_khiem` | 60 | "Tào Tháo kéo quân đánh Từ Châu báo thù cha, giết dân như ngả rạ. Đào Cung Tổ cầu cứu. Ngươi đi trước." | (Đào Khiêm) "Lưu sứ quân đến rồi sao? Trời chưa bỏ dân Từ Châu." | — |

**Phụ / lặp lại:**

| Mã | Tên | NPC | Loại · mục tiêu | Cấp | Lời giao |
|---|---|---|---|---|---|
| sp3_1 | Ngựa chiến cho liên quân | Công Tôn Toản | kill `tay_luong_ky` ×25 | 42 | "Ngựa Tây Lương tốt lắm. Hạ kỵ binh, ngựa của chúng về tay ta." |
| sp3_2 | Cổ vật trong tro | Tào Tháo | gather `quang_dong` ×20 | 46 | "Đồ đồng trong cung chảy thành cục. Nhặt về, đúc lại thành binh khí." |
| qd3_1 | Tuần Tị Thủy | Trương Phi | kill `tay_luong_binh` ×30 | 33 | "Bên Tị Thủy lại có giặc! Đi thôi, ta ngứa tay quá." |
| qd3_2 | Giữ cổng Hổ Lao | Quan Vũ | kill `thiet_ve_dong_gia` ×30 | 54 | "Tàn quân Đổng gia vẫn bám quanh Hổ Lao. Dọn tiếp." |

---

## Vùng 4 — Từ Châu, Hạ Phì (194–199) · cấp 60–90

**Chuyện:** **Đào Khiêm** ba lần nhường Từ Châu, cuối cùng Lưu Bị nhận. **Lữ Bố** thua Tào Tháo, chạy đến nương nhờ. Lưu Bị đi đánh **Viên Thuật**, để Trương Phi giữ thành; Trương Phi say rượu đánh Tào Báo, Tào Báo mở cửa cho Lữ Bố. Từ Châu mất. Viên Thuật có Ngọc tỷ (từ nhà họ Tôn) liền xưng đế ở Thọ Xuân. Tào Tháo và Lưu Bị vây **Hạ Phì**, khơi nước sông ngập thành; **Cao Thuận**, **Trần Cung** bị bắt, Lữ Bố chết ở Bạch Môn Lâu. Cuối cùng Lưu Bị chặn đường Viên Thuật ở Thọ Xuân; ngụy đế thua chạy, Ngọc tỷ trở về triều.

**NPC thành Từ Châu:** Đào Khiêm (giao đến q4_02) · Lưu Bị (giao chính) · Mi Trúc (giao, thương nhân) · Trần Đăng (gợi ý boss) · Trương Phi (lặp lại) · Quan Vũ (lặp lại) · Trạm dịch, tạp hóa, thợ rèn, kho, chợ.

**Quái và map:**

| Map | Cấp | Quái |
|---|---|---|
| Bến Sông Hoài | 60–68 | `thuy_tac_hoai_ha` 60 · `ca_sau_song_hoai` 64 |
| Núi Mang Đãng | 68–76 | `dao_tac_mang_dang` 68 · `tinh_chau_lang_ky` 71 · `quan_vien_thuat` 74 |
| Đồng Hạ Bi | 76–84 | `ham_tran_doanh` 77 · tinh anh `cao_thuan` 80 · tinh anh `tran_cung` 83 |
| Thọ Xuân | 84–90 | `phuong_si_vien_thuat` 85 · `quan_vien_thuat` · boss `vien_thuat` 90 |

**Vật phẩm nhiệm vụ:** `rang_ca_sau` Răng Cá Sấu (rơi `ca_sau_song_hoai`) · `vo_ruou` Vò Rượu Tào Báo (rơi `tinh_chau_lang_ky`).

| Mã | Tên | NPC | Loại · mục tiêu | Cấp | Lời giao | Khi trả | Thưởng thêm |
|---|---|---|---|---|---|---|---|
| q4_01 | Thủy tặc sông Hoài | Đào Khiêm | kill `thuy_tac_hoai_ha` ×30 | 60 | "Nhân lúc Tào binh tràn vào, thủy tặc sông Hoài cướp thuyền lương. Dân Từ Châu sắp chết đói." | "Thuyền lương đã cập bến. Lão phu đội ơn." | — |
| q4_02 | Ba lần nhường Từ Châu | Đào Khiêm | talk `luu_bi` | 63 | "Lão phu già yếu, con cái bất tài. Ngươi nói giúp với Huyền Đức: Từ Châu này, xin người nhận cho." | (Lưu Bị) "Ta nhận Từ Châu là bất nghĩa… Nhưng nếu không nhận, dân Từ Châu ai che chở? Thôi, ta nhận." | 1 Ngựa Ô (nếu chưa có) |
| q4_03 | Cá sấu ăn người | Mi Trúc | collect `rang_ca_sau` ×12 | 65 | "Bến Hoài có cá sấu kéo người xuống nước. Nhà họ Mi trả hậu cho mỗi chiếc răng." | "Bến sông yên rồi, thương thuyền lại qua lại. Ngươi là ân nhân của nhà họ Mi." | Rương phẩm P3 |
| q4_04 | Đạo tặc Mang Đãng | Lưu Bị | kill `dao_tac_mang_dang` ×30 | 68 | "Núi Mang Đãng là đất cũ của Hán Cao Tổ, giờ thành ổ đạo tặc. Dẹp đi, để thương lộ thông suốt." | "Đường núi đã an. Nghe nói Lữ Bố đang đến xin nương nhờ…" | — |
| q4_05 | Rượu hỏng việc | Trương Phi | collect `vo_ruou` ×10 | 71 | "Ta… ta say, đánh Tào Báo, hắn mở cổng cho Lữ Bố. Từ Châu mất là tại ta. Kỵ binh Tịnh Châu còn chở rượu của hắn đi khắp núi. Đập hết! Từ nay ta không uống nữa!" | "… Thôi, uống chén cuối, thề lần này là chén cuối." | — |
| q4_06 | Bắn kích viên môn | Lưu Bị | kill `quan_vien_thuat` ×30 | 74 | "Viên Thuật sai Kỷ Linh đánh ta. Lữ Bố bắn một mũi tên trúng cán kích ngoài trăm bước để giảng hòa, nhưng quân Viên vẫn quấy phá. Đuổi chúng đi." | "Lữ Bố mạnh thật, nhưng lòng hắn như gió. Không thể tin." | — |
| q4_07 | Hãm Trận Doanh | Quan Vũ | kill `ham_tran_doanh` ×30 | 77 | "Hãm Trận Doanh của Cao Thuận chỉ bảy trăm người mà đánh đâu thắng đó. Đánh vỡ đội hình của chúng." | "Đội hình đã loạn. Cao Thuận sẽ phải tự ra mặt." | — |
| q4_08 | Cao Thuận | Quan Vũ | kill `cao_thuan` ×1 | 80 | "Cao Thuận trung với Lữ Bố, không bao giờ uống rượu, không nhận quà. Kẻ như vậy đáng kính, nhưng phải đánh." | "Hắn bị trói vẫn không cúi đầu. Tiếc thay." | Rương phẩm P3 |
| q4_09 | Nước ngập Hạ Phì | Lưu Bị | kill `tran_cung` ×1 | 83 | "Tào Tháo khơi sông Nghi, sông Tứ cho nước ngập Hạ Phì. Trần Cung vẫn giữ thành bày mưu. Phá mưu hắn, thành sẽ vỡ." | "Lữ Bố bị chính thủ hạ trói nộp ở Bạch Môn Lâu. Vô địch thiên hạ… mà chết vì không ai tin." | — |
| q4_10 | Phương sĩ Thọ Xuân | Trần Đăng | kill `phuong_si_vien_thuat` ×30 | 86 | "Viên Thuật nuôi phương sĩ đoán điềm trời, nói hắn có mệnh làm vua. Phá đám phương sĩ trước, lòng quân hắn sẽ lung lay." | "Đến phương sĩ của hắn cũng bỏ chạy. Ngụy đế sắp hết thời." | — |
| q4_11 | Ngụy Đế Thọ Xuân | Lưu Bị | kill `vien_thuat` ×1 | 88 | "Viên Công Lộ cầm Ngọc tỷ xưng đế, hoang dâm vô độ, dân Hoài Nam đói chết đầy đường. Ta chặn đường hắn, ngươi đánh thẳng vào cung." | "Hắn chạy rồi, khát nước đòi mật ong cũng không có… Ngọc tỷ đã về triều." | Rương phẩm P3 (Sử thi) · Mảnh Gia Cát Liên Nỏ |
| q4_12 | Ba anh em thất tán | Mi Trúc | talk `quan_vu` | 90 | "Tào Tháo phá Từ Châu, chúa công chạy sang Viên Thiệu, Dực Đức không rõ tung tích. Quan tướng quân đang ở doanh trại Quan Độ… bên phía Tào. Ngươi đến tìm ngài." | (Quan Vũ) "Ta hàng Hán, không hàng Tào. Khi biết tin đại ca, ta sẽ đi ngay." | — |

**Phụ / lặp lại:**

| Mã | Tên | NPC | Loại · mục tiêu | Cấp | Lời giao |
|---|---|---|---|---|---|
| sp4_1 | Hàng của nhà họ Mi | Mi Trúc | gather `quang_dong` ×20 | 66 | "Nhà ta cần đồng đúc tiền. Mỏ quanh sông Hoài còn nhiều." |
| sp4_2 | Lang kỵ Tịnh Châu | Trần Đăng | kill `tinh_chau_lang_ky` ×25 | 72 | "Kỵ binh Tịnh Châu của Lữ Bố cướp làng. Ta với ngươi lập công, ngày sau dễ nói chuyện với Tào công." |
| qd4_1 | Giữ bến Hoài | Trương Phi | kill `thuy_tac_hoai_ha` ×30 | 62 | "Thủy tặc lại đến! Lần này ta tỉnh, đi cùng ngươi!" |
| qd4_2 | Tàn quân Hạ Bi | Quan Vũ | kill `ham_tran_doanh` ×30 | 78 | "Tàn binh Hãm Trận còn lẩn trong đồng ngập. Dẹp nốt." |

---

## Vùng 5 — Quan Độ, Hà Bắc (200) · cấp 90–120

**Chuyện:** **Quan Vũ** tạm ở dưới trướng Tào Tháo với ba điều ước, nhận ấn Hán Thọ Đình Hầu. **Viên Thiệu** đem mười vạn quân xuống phía Nam. Quan Vũ chém **Nhan Lương** ở Bạch Mã, giết **Văn Sửu** ở bến Diên Tân để trả ơn Tào, rồi biết tin Lưu Bị, treo ấn gói vàng, qua năm cửa ải đi tìm anh. Trước khi đi, Quan Vũ nhờ người chơi giúp **Trương Liêu** đánh đến cùng. Mưu sĩ **Hứa Du** bỏ Viên sang Tào, hiến kế đốt kho lương **Ô Sào**. Quân Viên tan vỡ; người chơi đuổi đến tận thành Nghiệp phủ tuyết.

**NPC doanh trại Quan Độ:** Quan Vũ (giao chính đến q5_06, rời doanh trại sau q5_06) · Trương Liêu (giao chính từ q5_07) · Tào Tháo · Hứa Du (đến sau q5_06) · Tuân Du (gợi ý boss) · Trạm dịch, tạp hóa, thợ rèn, kho.

**Quái và map:**

| Map | Cấp | Quái |
|---|---|---|
| Bạch Mã | 90–98 | `ha_bac_kich_binh` 90 · `tien_dang_no_thu` 93 · tinh anh `nhan_luong` 97 |
| Bến Diên Tân | 98–106 | `dai_kich_si` 99 · `o_hoan_ky` 102 · tinh anh `van_su` 105 |
| Ô Sào | 106–114 | `hoa_cong_o_sao` 107 · `muu_si_vien_gia` 110 |
| Thành Nghiệp (tuyết) | 114–120 | `gau_tuyet` 114 · `dai_kich_si` · boss `vien_thieu` 120 |

**Vật phẩm nhiệm vụ:** `binh_thu_vien_gia` Binh Thư Viên Gia (rơi `muu_si_vien_gia`) · `long_gau_tuyet` Lông Gấu Tuyết (rơi `gau_tuyet`).

| Mã | Tên | NPC | Loại · mục tiêu | Cấp | Lời giao | Khi trả | Thưởng thêm |
|---|---|---|---|---|---|---|---|
| q5_01 | Kích binh Hà Bắc | Quan Vũ | kill `ha_bac_kich_binh` ×30 | 90 | "Mười vạn quân Viên Thiệu đã vượt sông, vây Bạch Mã. Đẩy tiền quân của chúng lùi lại." | "Quân Hà Bắc đông nhưng loạn. Nhan Lương là tướng giữ tiền quân." | — |
| q5_02 | Nỏ Tiên Đăng | Quan Vũ | kill `tien_dang_no_thu` ×30 | 93 | "Nỏ thủ Tiên Đăng bắn một loạt che kín trời. Phá đội nỏ, ta mới xông vào được." | "Đội nỏ tan rồi. Ta thấy cờ của Nhan Lương." | — |
| q5_03 | Trảm Nhan Lương | Quan Vũ | kill `nhan_luong` ×1 | 96 | "Ta phải trả ơn Tào công một lần, rồi mới đi được. Mở đường cho ta đến dưới cờ Nhan Lương." | "Giữa muôn quân lấy đầu thượng tướng, dễ như lấy đồ trong túi. Ơn đã trả một phần." | Rương phẩm P4 |
| q5_04 | Kỵ binh Ô Hoàn | Quan Vũ | kill `o_hoan_ky` ×30 | 101 | "Viên Thiệu mượn kỵ binh Ô Hoàn, vừa chạy vừa bắn. Đánh chúng ở bến Diên Tân." | "Kỵ Ô Hoàn rút về Bắc. Văn Sửu tự dẫn quân đến báo thù cho Nhan Lương." | — |
| q5_05 | Văn Sửu | Quan Vũ | kill `van_su` ×1 | 104 | "Văn Sửu ngang tài Nhan Lương. Lần này đánh xong, ơn Tào công ta trả đủ." | "Ơn đã trả đủ… Ngươi nghe chưa? Có tin đại ca ở bên Viên Thiệu!" | Rương phẩm P4 |
| q5_06 | Treo ấn gói vàng | Quan Vũ | talk `tao_thao` | 106 | "Ta treo ấn, gói vàng, xin từ biệt Tào công. Ngươi mang thư này đến cho ngài. Còn trận Quan Độ… ngươi giúp Văn Viễn đánh đến cùng, rồi đến Tân Dã tìm ta." | (Tào Tháo) "Vân Trường đi thật sao… Người ta ai cũng có chủ của mình. Cho đi. Kẻ nào chặn đường, giết không tha." | — |
| q5_07 | Hứa Du hiến kế | Trương Liêu | talk `hua_du` | 107 | "Có kẻ tự xưng là bạn cũ của Tào công, chân không giày chạy sang trại ta. Ngươi tiếp hắn xem sao." | (Hứa Du) "Lương thảo mười vạn quân Viên đều chứa ở Ô Sào. Đốt Ô Sào, quân Viên tự tan." | — |
| q5_08 | Đốt Ô Sào | Trương Liêu | kill `hoa_cong_o_sao` ×30 | 108 | "Lính giữ kho Ô Sào mang dầu, ném lửa vào kẻ đến gần. Hạ chúng, ta sẽ đốt kho." | "Lửa Ô Sào cháy đỏ cả trời! Quân Viên đói rồi." | — |
| q5_09 | Binh thư Viên gia | Tuân Du | collect `binh_thu_vien_gia` ×12 | 111 | "Mưu sĩ Viên gia có Điền Phong, Thư Thụ, kế nào cũng hay, chỉ tiếc chủ không nghe. Thu binh thư của chúng về đây." | "Điền Phong bảo đừng đánh, Viên Thiệu bỏ tù. Có mưu sĩ giỏi mà không dùng, thua là phải." | Rương phẩm P4 |
| q5_10 | Gấu tuyết Bắc địa | Trương Liêu | collect `long_gau_tuyet` ×12 | 115 | "Lên Bắc trời rét cắt da. Lấy lông gấu tuyết may áo cho quân, rồi mới đánh thành Nghiệp." | "Áo đủ ấm. Thành Nghiệp đã ở trước mặt." | — |
| q5_11 | Bốn đời tam công | Trương Liêu | kill `vien_thieu` ×1 | 118 | "Viên Bản Sơ nhà bốn đời làm tam công, giờ chỉ còn thành Nghiệp. Hạ hắn, Hà Bắc yên." | (Tào Tháo) "Bản Sơ ơi, thuở nhỏ chúng ta cùng nhau trộm cô dâu…" — (Trương Liêu) "Vân Trường có thư: ngài đã gặp lại Lưu sứ quân ở Nhữ Nam, nay về Tân Dã." | Rương phẩm P4 (Sử thi) · Mảnh Bá Vương Cung |
| q5_12 | Đến Tân Dã | Trương Liêu | talk `luu_bi` | 120 | "Ngươi giúp ta nhiều, ta không giữ. Đi Tân Dã đi, Vân Trường đang chờ." | (Lưu Bị) "Ngươi còn sống! Ba anh em ta lại đoàn tụ… chỉ thiếu một người bày mưu." | — |

**Phụ / lặp lại:**

| Mã | Tên | NPC | Loại · mục tiêu | Cấp | Lời giao |
|---|---|---|---|---|---|
| sp5_1 | Đại kích sĩ | Trương Liêu | kill `dai_kich_si` ×30 | 100 | "Đại kích sĩ của Viên cầm kích dài, đánh một phát bay ba người. Học cách tránh rồi hạ chúng." |
| sp5_2 | Quá ngũ quan | Quan Vũ | gather `quang_sat` ×25 | 105 | "Đường qua năm cửa ải dài lắm. Đào sắt rèn thêm móng ngựa cho xe tẩu tẩu." |
| qd5_1 | Giữ Bạch Mã | Trương Liêu | kill `ha_bac_kich_binh` ×30 | 92 | "Quân Hà Bắc lại kéo đến Bạch Mã. Đi với ta." |
| qd5_2 | Lửa Ô Sào | Tuân Du | kill `hoa_cong_o_sao` ×30 | 108 | "Tàn quân Ô Sào còn giữ mấy kho nhỏ. Đốt nốt." |

---

## Vùng 6 — Kinh Châu, Xích Bích (207–208) · cấp 120–150

**Chuyện:** Lưu Bị đóng ở **Tân Dã**, ba lần đến **Long Trung** mới gặp được **Gia Cát Lượng** (Tam cố thảo lư). Khổng Minh ra kế đầu tiên: phóng hỏa **Bác Vọng Pha**, đánh tan **Hạ Hầu Đôn**. Tào Tháo dẫn đại quân xuống Nam, Lưu Bị dắt dân chạy. Ở **Trường Bản**, **Triệu Vân** một mình bảy lần xông vào trận cứu ấu chúa A Đẩu; **Trương Phi** đứng một mình ở cầu Trường Bản quát lui quân Tào. Liên minh Tôn – Lưu ở **Xích Bích**: Khổng Minh mượn tên bằng thuyền cỏ, Bàng Thống dâng kế liên hoàn, gió Đông nổi, hỏa thuyền lao vào chiến thuyền xích liền nhau. **Tào Tháo** đại bại, chạy về đường Hoa Dung.

**NPC thành Tân Dã:** Lưu Bị (giao đến q6_02) · Gia Cát Lượng (giao chính từ q6_03) · Quan Vũ · Trương Phi · Triệu Vân (lặp lại) · Từ Thứ (gợi ý) · Trạm dịch, tạp hóa, thợ rèn, kho, chợ.
**NPC trên map dã ngoại:** Đồng tử Long Trung, Gia Cát Lượng *(trước khi về Tân Dã)* (góc núi Bác Vọng Pha) · Triệu Vân ôm A Đẩu (Dốc Trường Bản) · Thất Tinh Đàn (Xích Bích).

**Quái và map:**

| Map | Cấp | Quái |
|---|---|---|
| Bác Vọng Pha | 120–128 | `thanh_chau_binh` 120 · `thuy_quan_kinh_chau` 123 · tinh anh `ha_hau_don` 127 |
| Dốc Trường Bản | 128–136 | `ho_bao_ky` 129 · `thiet_lien_binh` 132 · tinh anh `hua_chu` 135 |
| Giang Lăng | 136–144 | `cung_thu_chien_thuyen` 137 · `giao_long` 141 |
| Xích Bích | 144–150 | `hoa_thuyen_cam_tu` 144 · `thiet_lien_binh` · boss `tao_thao` 150 |

**Vật phẩm nhiệm vụ:** `mui_ten_tao` Mũi Tên Quân Tào (rơi `cung_thu_chien_thuyen`).

| Mã | Tên | NPC | Loại · mục tiêu | Cấp | Lời giao | Khi trả | Thưởng thêm |
|---|---|---|---|---|---|---|---|
| q6_01 | Ngọa Long chưa dậy | Lưu Bị | talk `dong_tu_long_trung` | 120 | "Từ Thứ nói ở Long Trung có Ngọa Long, được người ấy thì được thiên hạ. Ta đã đến hai lần không gặp. Ngươi đi trước xem." | (Đồng tử) "Tiên sinh đang ngủ trưa. Khách cứ đứng chờ." — (Lưu Bị, sau khi về) "Lần thứ ba, ta tự đứng chờ đến khi người dậy." | — |
| q6_02 | Long Trung đối | Lưu Bị | talk `gia_cat_luong` | 121 | "Tuyết rơi cũng phải đi. Ngươi theo ta lần nữa." | (Gia Cát Lượng) "Phía Bắc nhường Tào Tháo thiên thời, phía Đông nhường Tôn Quyền địa lợi, tướng quân chiếm nhân hòa: lấy Kinh Châu, rồi Ích Châu. Thế chân vạc sẽ thành." | Rương phẩm P5 |
| q6_03 | Phóng hỏa Bác Vọng | Gia Cát Lượng | kill `thanh_chau_binh` ×30 | 122 | "Hạ Hầu Đôn dẫn mười vạn quân đến. Đường Bác Vọng hẹp, hai bên lau sậy khô. Dọn bớt quân tiền tiêu, chờ gió nổi." | (Quan Vũ) "Thằng nhãi mới ra núi mà sai được cả ta…" | — |
| q6_04 | Hạ Hầu Đôn | Gia Cát Lượng | kill `ha_hau_don` ×1 | 126 | "Lửa đã cháy. Hạ Hầu Đôn rút mũi tên ra, nuốt luôn con mắt, vẫn xông lên. Hạ được hắn, quân Tào phải lui." | (Quan Vũ) "Khổng Minh quả thật là anh kiệt." | — |
| q6_05 | Dắt dân qua Trường Bản | Lưu Bị | kill `ho_bao_ky` ×30 | 129 | "Mười vạn dân theo ta, ngày đi chỉ mười dặm. Hổ Báo Kỵ của Tào đã đuổi kịp. Chặn chúng lại!" | "Dân bỏ ta thì được, ta không bỏ dân." | — |
| q6_06 | Thất tiến thất xuất | Lưu Bị | talk `trieu_van_truong_ban` | 131 | "Phu nhân và A Đẩu lạc giữa loạn quân! Tử Long đã quay lại tìm. Ngươi vào trận giúp hắn." | (Triệu Vân) "Ấu chúa đây! Bảy lần xông vào, bảy lần ra… Đường về nhờ ngươi mở!" | — |
| q6_07 | Cầu Trường Bản | Trương Phi | kill `hua_chu` ×1 | 134 | "Ta đứng trên cầu, ngươi chặn Hứa Chử bên này. Hắn là hổ tướng của Tào, đừng khinh." | (Trương Phi) "Ta là Trương Dực Đức đây! Kẻ nào dám ra quyết tử!" — quân Tào lùi ba dặm, cầu đứt. | Rương phẩm P5 |
| q6_08 | Thủy trại Giang Lăng | Gia Cát Lượng | kill `cung_thu_chien_thuyen` ×30 | 137 | "Tào Tháo chiếm Giang Lăng, có cả thủy quân Kinh Châu. Ta sang Đông Ngô thuyết Tôn Quyền. Ngươi đánh mạn thuyền phía Bắc, làm chúng rối." | "Đông Ngô đã chịu liên minh. Chu Công Cẩn lại muốn làm khó ta: mười ngày phải có mười vạn mũi tên." | — |
| q6_09 | Thuyền cỏ mượn tên | Gia Cát Lượng | collect `mui_ten_tao` ×20 | 139 | "Ba ngày là đủ. Đêm sương mù, ta cho thuyền cỏ đánh trống. Ngươi nhặt tên rơi trên thuyền giặc cho đủ số." | "Mười vạn mũi tên, đa tạ Thừa tướng đã gửi." | — |
| q6_10 | Giao long khuấy sông | Gia Cát Lượng | kill `giao_long` ×20 | 141 | "Dưới Trường Giang có giao long, thuyền ta bị lật mấy chiếc. Trừ chúng trước khi hỏa công." | "Sông đã yên. Chỉ còn thiếu một trận gió." | — |
| q6_11 | Mượn gió Đông | Gia Cát Lượng | talk `that_tinh_dan` | 144 | "Muốn phá Tào phải dùng lửa, mọi việc đã sẵn, chỉ thiếu gió Đông. Ngươi canh Thất Tinh Đàn cho ta." | "Gió Đông nổi rồi! Hoàng Cái, thả hỏa thuyền!" | — |
| q6_12 | Hỏa thiêu Xích Bích | Gia Cát Lượng | kill `tao_thao` ×1 | 147 | "Bàng Thống đã khuyên Tào xích thuyền liền nhau. Một mồi lửa, tám mươi vạn quân thành tro. Lên kỳ hạm, đánh thẳng vào Tào Tháo!" | "Tào Tháo chạy về đường Hoa Dung… Vân Trường, ta biết ngươi sẽ tha hắn. Ơn cũ rồi cũng phải trả." | Rương phẩm P5 (Sử thi) · Mảnh Vũ Phiến Ngọa Long |
| q6_13 | Lưu Chương mời vào Thục | Gia Cát Lượng | talk `bang_thong` | 150 | "Lưu Chương ở Ích Châu mời chúa công vào đánh Trương Lỗ. Sĩ Nguyên đi cùng chúa công. Ngươi đến Gia Manh Quan gặp hắn." | (Bàng Thống) "Ngọa Long, Phượng Sồ, được một người là đủ yên thiên hạ. Ta là Phượng Sồ đây." | — |

**Phụ / lặp lại:**

| Mã | Tên | NPC | Loại · mục tiêu | Cấp | Lời giao |
|---|---|---|---|---|---|
| sp6_1 | Thủy quân Kinh Châu | Từ Thứ | kill `thuy_quan_kinh_chau` ×30 | 124 | "Thủy quân Kinh Châu theo Thái Mạo hàng Tào. Đánh chúng trước khi chúng dạy Tào đánh thủy." |
| sp6_2 | Thiết liên binh | Gia Cát Lượng | kill `thiet_lien_binh` ×30 | 133 | "Bộ binh giáp xích của Tào đi đến đâu như tường đến đó. Tìm khe hở mà đánh." |
| qd6_1 | Hỏa thuyền cảm tử | Triệu Vân | kill `hoa_thuyen_cam_tu` ×25 | 145 | "Tàn quân Tào thả thuyền lửa ngược lại đốt ta. Chặn chúng trước khi cập bến." |
| qd6_2 | Hổ Báo Kỵ | Trương Phi | kill `ho_bao_ky` ×30 | 130 | "Hổ Báo Kỵ còn lảng vảng ở Trường Bản. Lần này ta không để chúng thoát!" |

---

## Vùng 7 — Ích Châu, Hán Trung (211–219) · cấp 150–180

**Chuyện:** Lưu Bị vào Thục theo lời mời của **Lưu Chương**, rồi trở mặt đánh Thành Đô. **Bàng Thống** đi đường tắt, cưỡi ngựa trắng của Lưu Bị, bị **Trương Nhiệm** phục tên chết ở **Lạc Phượng Pha** (dốc Phượng Rơi). Trương Phi vượt **Ba Thục**, nghĩa thích lão tướng Nghiêm Nhan. Lưu Chương mở cửa Thành Đô đầu hàng. Tào Tháo chiếm Hán Trung; lão tướng **Hoàng Trung** "lấy nhàn chờ mệt" chém **Hạ Hầu Uyên** ở **Định Quân Sơn**. Tào Tháo thân chinh đến **Hán Trung**, đánh mãi không thắng, ra khẩu lệnh "gân gà" rồi lui quân. Lưu Bị xưng **Hán Trung Vương**, phong Ngũ Hổ Tướng. **Kết giai đoạn 2.**

**NPC doanh trại Gia Manh Quan:** Bàng Thống (giao đến q7_03) · Gia Cát Lượng (giao chính từ q7_04) · Lưu Bị · Trương Phi · Hoàng Trung · Pháp Chính (gợi ý boss) · Sứ giả Lưu Chương · Trạm dịch, tạp hóa, thợ rèn, kho.

**Quái mới vùng 7** (thêm 10 loại vào danh sách 60 quái của `KE_HOACH_GD2.md`):

| Mã | Tên | Cấp | Rig | Kiểu |
|---|---|---|---|---|
| `ich_chau_binh` | Ích Châu Binh | 150 | H | cận chiến |
| `no_thu_lac_thanh` | Nỏ Thủ Lạc Thành | 153 | H | tầm xa, bắn loạt |
| `bao_den_ba_thuc` | Báo Đen Ba Thục | 158 | Q2 | phục kích, xung phong |
| `tran_gam_thuc_son` | Trăn Gấm Thục Sơn | 161 | S | cận chiến, quấn (làm chậm) |
| `nguy_binh_han_trung` | Ngụy Binh Hán Trung | 166 | H | cận chiến, đội hình |
| `phuc_binh_dinh_quan` | Phục Binh Định Quân Sơn | 169 | H | ẩn thân, đánh lén |
| `ho_ve_quan` | Hổ Vệ Quân | 175 | H | cận chiến nặng |
| `truong_nhiem` | Trương Nhiệm | 156 | H | **tinh anh** tầm xa (mưa tên) |
| `ha_hau_uyen` | Hạ Hầu Uyên | 172 | HR | **tinh anh** xung phong |
| `tao_thao_han_trung` | Tào Tháo (Hán Trung) | 180 | B | **boss** (dùng rig `tao_thao`, áo giáp đổi màu, gọi Hổ Vệ) |

**Map:**

| Map | Cấp | Quái |
|---|---|---|
| Lạc Phượng Pha | 150–158 | `ich_chau_binh` · `no_thu_lac_thanh` · tinh anh `truong_nhiem` |
| Rừng Ba Thục | 158–166 | `bao_den_ba_thuc` · `tran_gam_thuc_son` |
| Định Quân Sơn | 166–174 | `nguy_binh_han_trung` · `phuc_binh_dinh_quan` · tinh anh `ha_hau_uyen` |
| Hán Trung | 174–180 | `ho_ve_quan` · `nguy_binh_han_trung` · boss `tao_thao_han_trung` |

**Vật phẩm nhiệm vụ:** `da_tran_gam` Da Trăn Gấm (rơi `tran_gam_thuc_son`).

| Mã | Tên | NPC | Loại · mục tiêu | Cấp | Lời giao | Khi trả | Thưởng thêm |
|---|---|---|---|---|---|---|---|
| q7_01 | Quân Ích Châu trở mặt | Bàng Thống | kill `ich_chau_binh` ×30 | 150 | "Lưu Chương nghe lời gièm, đóng cửa ải với ta. Đã vậy thì đánh vào Thành Đô." | "Quân Thục yếu mà đất hiểm. Phải nhanh trước khi chúng giữ được ải." | — |
| q7_02 | Nỏ Lạc Thành | Bàng Thống | kill `no_thu_lac_thanh` ×30 | 153 | "Lạc Thành có nỏ thủ giữ trên thành. Ta đi đường tắt qua dốc núi phía Nam, ngươi đánh nỏ thủ phía Bắc cho ta." | "Chúa công thấy ngựa ta xấu, đổi cho ta con ngựa trắng của người… Đi thôi." | — |
| q7_03 | Phượng rơi | Gia Cát Lượng | kill `truong_nhiem` ×1 | 156 | "Sĩ Nguyên… trúng phục tên ở dốc Phượng Rơi. Trương Nhiệm tưởng người cưỡi ngựa trắng là chúa công. Báo thù cho Sĩ Nguyên." | "Trương Nhiệm thà chết không hàng. Kẻ trung như vậy, chôn cất cho tử tế. … Phượng Sồ ơi." | Rương phẩm P6 |
| q7_04 | Vượt Ba Thục | Trương Phi | kill `bao_den_ba_thuc` ×25 | 158 | "Quân sư bảo ta đi đường Ba Thục, đừng hấp tấp. Rừng có báo đen rình người. Dọn đường cho quân ta." | "Ta bắt được lão tướng Nghiêm Nhan, lão chửi ta không sợ chết. Ta cởi trói, mời lão ngồi ghế trên. Ha! Ta cũng biết dùng mưu đấy!" | — |
| q7_05 | Trăn gấm Thục Sơn | Trương Phi | collect `da_tran_gam` ×12 | 162 | "Trong rừng có trăn to quấn chết cả ngựa. Lấy da về làm yên ngựa cho kỵ binh vượt núi." | "Yên da trăn bền lắm, đi núi không trượt." | — |
| q7_06 | Thành Đô mở cửa | Gia Cát Lượng | talk `su_gia_luu_chuong` | 164 | "Thành Đô bị vây, Lưu Chương cho sứ giả ra. Ngươi tiếp hắn, nói chúa công không giết dân Thục." | (Sứ giả) "Chúa ta nói: cha con ta ở Ích Châu hai mươi năm, chưa làm ơn gì cho dân, nay lại để dân chết vì ta… Mở cửa thành." | Rương phẩm P6 |
| q7_07 | Hán Trung báo động | Pháp Chính | kill `nguy_binh_han_trung` ×30 | 166 | "Tào Tháo đã lấy Hán Trung, Hạ Hầu Uyên đóng ở Định Quân Sơn. Hán Trung là cửa ngõ của Thục, không giữ thì mất cả Ích Châu." | "Quân Ngụy đã lùi về chân núi. Định Quân Sơn ở ngay trước mặt." | — |
| q7_08 | Phục binh trên núi | Hoàng Trung | kill `phuc_binh_dinh_quan` ×30 | 169 | "Người ta bảo ta già. Ta bảy mươi tuổi còn kéo được cung hai thạch. Dọn phục binh trên sườn núi, ta chiếm đỉnh núi đối diện." | "Đỉnh núi là của ta. Từ đây nhìn rõ trại Hạ Hầu Uyên." | — |
| q7_09 | Lấy nhàn chờ mệt | Hoàng Trung | kill `ha_hau_uyen` ×1 | 172 | "Pháp Chính phất cờ hồng là lúc quân Ngụy mệt nhất. Ta xông xuống, ngươi chặn kỵ binh của Hạ Hầu Uyên!" | "Đầu Hạ Hầu Uyên đây! Ai bảo Hoàng Hán Thăng già?" | — |
| q7_10 | Hổ Vệ Quân | Gia Cát Lượng | kill `ho_ve_quan` ×30 | 175 | "Tào Tháo tự dẫn Hổ Vệ đến Hán Trung báo thù. Hổ Vệ là cận vệ của hắn, mỗi người địch mười." | "Cận vệ đã tan. Tào Tháo không còn chỗ dựa." | — |
| q7_11 | Gân gà | Gia Cát Lượng | kill `tao_thao_han_trung` ×1 | 178 | "Tào Mạnh Đức đã già, đánh mãi không thắng, ăn không ngon, bỏ thì tiếc. Hạ hắn ở Hán Trung, giang sơn ba nước sẽ định." | (Tào Tháo) "Gân gà… gân gà. Lui quân!" — (Gia Cát Lượng) "Hán Trung đã về tay ta." | Rương phẩm P6 (Huyền thoại) · Mảnh Thanh Long Yển Nguyệt Đao |
| q7_12 | Hán Trung Vương | Lưu Bị | talk `luu_bi` | 180 | "Mọi người đều về Hán Trung, ta có lời muốn nói." | (Lưu Bị) "Từ ngày ở Trác Quận đến nay đã ba mươi lăm năm. Hôm nay ta lên ngôi Hán Trung Vương, phong Quan, Trương, Triệu, Mã, Hoàng làm Ngũ Hổ Tướng. Còn ngươi, người vô danh ngày ấy trước bảng cáo thị… nay là **Anh Hùng Tam Quốc**." | Danh hiệu **Anh Hùng Tam Quốc** |

**Phụ / lặp lại:**

| Mã | Tên | NPC | Loại · mục tiêu | Cấp | Lời giao |
|---|---|---|---|---|---|
| sp7_1 | Mộ Phượng Sồ | Gia Cát Lượng | gather `thao_duoc` ×20 | 157 | "Hái hoa cỏ Lạc Phượng Pha đặt lên mộ Sĩ Nguyên." |
| sp7_2 | Huyền Thiết Thục Sơn | Thợ rèn | gather `huyen_thiet` ×10 | 165 | "Thục Sơn có sắt tốt nhất thiên hạ. Đào về, ta rèn binh khí Thiên Tướng." |
| qd7_1 | Giữ Định Quân Sơn | Hoàng Trung | kill `nguy_binh_han_trung` ×30 | 167 | "Quân Ngụy còn muốn lấy lại núi. Theo lão phu đi giữ!" |
| qd7_2 | Tàn quân Hổ Vệ | Trương Phi | kill `ho_ve_quan` ×30 | 176 | "Hổ Vệ của Tào còn sót mấy toán. Đi săn thôi!" |

---

## 8. Tổng hợp

| Vùng | Chính | Phụ | Lặp lại | NPC mới (có tên) | Vật phẩm nhiệm vụ mới |
|---|---|---|---|---|---|
| 1 (bổ sung) | 1 (`q9`) | 3 | 0 | — | — |
| 2 | 11 | 2 | 2 | Lư Thực, xe tù Lư Thực, Đổng Trác, quân y | 2 |
| 3 | 12 | 2 | 2 | Tào Tháo, Viên Thiệu, Công Tôn Toản, Tôn Kiên | 1 |
| 4 | 12 | 2 | 2 | Đào Khiêm, Mi Trúc, Trần Đăng | 2 |
| 5 | 12 | 2 | 2 | Trương Liêu, Hứa Du, Tuân Du | 2 |
| 6 | 13 | 2 | 2 | Gia Cát Lượng, đồng tử, Triệu Vân, Từ Thứ, Thất Tinh Đàn | 1 |
| 7 | 12 | 2 | 2 | Bàng Thống, Hoàng Trung, Pháp Chính, sứ giả Lưu Chương | 1 |
| **Tổng** | **73** | **15** | **12** | | **9** |

- **Quái:** 10 (vùng 1) + 50 (vùng 2–6) + 10 (vùng 7) = **70 loại**, trong đó **65 loại mới**. Cấp quái đã giãn lại theo bảng từng vùng ở trên (thay cột Cấp trong `KE_HOACH_GD2.md`).
- **Rương phẩm X** là vật phẩm mới (6 loại, mỗi loại kèm biến thể Sử thi / Huyền thoại).
- **Mảnh thần binh** dùng cho mục 3.4 của `KE_HOACH_GD2.md`.
- **Danh hiệu** là hệ thống mới, nhỏ: một chuỗi hiện dưới tên nhân vật.
- **Gắn với luyện cấp:** mỗi vùng ~30 cấp mà chỉ ~15 nhiệm vụ, nên phần lớn EXP vẫn đến từ đánh quái và nhiệm vụ lặp lại. Tỉ lệ cuối cùng chốt ở bước L8 (cân bằng).
