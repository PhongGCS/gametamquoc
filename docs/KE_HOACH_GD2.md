# Anh Hùng Tam Quốc — Kế hoạch Giai đoạn 2

**Phạm vi:** 35 map (7 vùng) · 70 loại quái · hệ thống vũ khí · cấp tối đa 180 · **kỹ năng giữ nguyên** (mỗi hệ 1 đòn thường + 4 tuyệt kỹ như hiện tại, không thêm kỹ năng mới).

> **Đã chốt (2026-11-06)** — các chỗ khác trong file này viết theo bản cũ (6 vùng, cấp 60); khi lệch, **`KICH_BAN_NHIEM_VU.md` là chuẩn** (vùng, cấp, quái, nhiệm vụ):
> 1. **Thêm 30 map mới**, không tính 5 map Trác Quận → 35 map, 7 vùng. Thêm **vùng 7: Ích Châu – Hán Trung** (cấp 150–180, 10 quái mới).
> 2. **Cấp tối đa 180.** Mỗi vùng mới ~30 cấp, khớp phẩm trang bị P1–P6: vùng 2 cấp 12–30, vùng 3 30–60, vùng 4 60–90, vùng 5 90–120, vùng 6 120–150, vùng 7 150–180.
> 3. Vũ khí: mỗi hệ 2 loại, làm 4 kỹ năng hoạt động khác đi. Hình vũ khí và trang bị P1–P6 đã xong (`KE_HOACH_TRANG_BI.md`).
> 4. Chưa làm phó bản riêng (instance). PvP đã có (cờ PK).
> 5. Thứ tự làm: **M1 trước** (dữ liệu tách khỏi code, khung vùng, AI quái), rồi vùng 2 làm mẫu, rồi vùng 3–7.

---

## 1. Cấu trúc thế giới: 6 vùng × 5 map = 30 map

Mỗi vùng có **1 map trung tâm** (thành hoặc doanh trại: khu an toàn, NPC, cửa hàng) và **4 map dã ngoại** nối bằng cổng, giống hệt Trác Quận hiện nay.
Map dã ngoại thứ tư của mỗi vùng là **map boss**, có cổng sang map trung tâm của vùng kế tiếp.
Ngoài ra, mỗi thành có NPC **Trạm dịch** để đi nhanh về các thành đã mở.

Cốt truyện đi theo hành trình của Lưu Bị, Quan Vũ, Trương Phi từ năm 184 đến năm 208:

| # | Vùng (năm) | Cấp | Map trung tâm | 4 map dã ngoại (map cuối có boss) | Nền / biome mới |
|---|---|---|---|---|---|
| 1 | **Trác Quận** (184) ✅ đã làm | 1–12 | Thành Trác Quận | Rừng Đông · Đồi Bắc · Mỏ Đá Nam · Trại Khăn Vàng | cỏ, rừng, đồi, mỏ, trại |
| 2 | **Quảng Tông, Ký Châu** (184) | 12–22 | Doanh trại Lư Thực | Đồng lúa hoang · Đầm lầy Cự Lộc · Rừng Phù Chú · **Thành Quảng Tông** | đầm lầy, ruộng lúa, rừng ma mị |
| 3 | **Lạc Dương, Hổ Lao** (190) | 22–32 | Doanh trại Liên quân Toan Táo | Đường Tị Thủy · Ngoại thành Lạc Dương cháy · Hoàng cung đổ nát · **Hổ Lao Quan** | thành cháy, cung điện, đèo |
| 4 | **Từ Châu, Hạ Phì** (196–198) | 32–42 | Thành Từ Châu | Bến sông Hoài · Núi Mang Đãng · Đồng Hạ Bi · **Thọ Xuân** (đất Viên Thuật) | sông, núi đá, thành ngập nước |
| 5 | **Quan Độ, Hà Bắc** (200) | 42–52 | Doanh trại Quan Độ | Bạch Mã · Bến Diên Tân · Ô Sào kho lương · **Thành Nghiệp** | tuyết Hà Bắc, kho lương cháy |
| 6 | **Kinh Châu, Xích Bích** (208) | 52–60 | Thành Tân Dã | Dốc Trường Bản · Bác Vọng Pha · Giang Lăng · **Xích Bích** | sông lớn, chiến thuyền, lửa |

- Kích thước giữ **4800×3600** cho mọi map dã ngoại. Map trung tâm từ 3600×2700 đến 4800×3600.
- Mở vùng mới khi người chơi đạt cấp tối thiểu của vùng **và** xong nhiệm vụ chính của vùng trước.
- Mỗi vùng có **8–10 nhiệm vụ chính** và **2 nhiệm vụ lặp lại**, cùng khuôn với q1–q8 hiện tại.

---

## 2. 60 loại quái

Mỗi vùng có **7 quái thường + 2 tinh anh + 1 boss = 10 loại**.
Vùng 1 đã có 4 quái và 1 boss, cần thêm 5 loại.

**Họ rig** (dùng lại khung xương để giảm công vẽ):
- **H** — người: rig của hero
- **HR** — người cưỡi ngựa: rig H cộng rig ngựa
- **Q** — thú 4 chân nhỏ: rig thỏ
- **Q2** — thú 4 chân lớn: rig sói phóng to
- **S** — rắn, giao long: **rig mới**
- **B** — boss: ô 256, có hàng skill

**Kiểu đánh (AI):**
- *cận chiến*
- *xung phong* (lao tới)
- *tầm xa*
- *phép vùng* (có báo trước vùng sắp trúng)
- *triệu hồi*
- *tự nổ*
- *tinh anh* (máu ×4, có 1 chiêu riêng)
- *boss* (2–3 chiêu, có giai đoạn khi máu dưới 50%)

| Vùng | Mã | Tên | Cấp | Rig | Kiểu |
|---|---|---|---|---|---|
| 1 | tho_rung ✅ | Thỏ Rừng | 1 | Q | hiền |
| 1 | lon_rung | Lợn Rừng | 2 | Q | xung phong |
| 1 | soi_xam ✅ | Sói Xám | 3 | Q2 | cận chiến, theo bầy |
| 1 | son_tac ✅ | Sơn Tặc | 5 | H | cận chiến |
| 1 | gau_nau | Gấu Nâu | 6 | Q2 | cận chiến, máu trâu |
| 1 | son_tac_dau_muc | Thủ Lĩnh Sơn Trại | 7 | H | **tinh anh** |
| 1 | khan_vang ✅ | Lính Khăn Vàng | 8 | H | cận chiến |
| 1 | khan_vang_phu_thuy | Phù Thủy Khăn Vàng | 9 | H | phép vùng |
| 1 | khan_vang_ky_binh | Kỵ Binh Khăn Vàng | 10 | HR | **tinh anh**, xung phong |
| 1 | trinh_vien_chi ✅ | Trình Viễn Chí | 12 | B | **boss** |
| 2 | tin_do_thai_binh | Tín Đồ Thái Bình | 12 | H | phép yếu |
| 2 | ran_dam_lay | Rắn Đầm Lầy | 13 | S | cận chiến, độc |
| 2 | luc_si_khan_vang | Lực Sĩ Khăn Vàng | 14 | H | cận chiến nặng |
| 2 | cung_thu_khan_vang | Cung Thủ Khăn Vàng | 15 | H | tầm xa |
| 2 | hac_ho | Hắc Hổ | 16 | Q2 | xung phong |
| 2 | dao_si_hoang_can | Đạo Sĩ Hoàng Cân | 17 | H | triệu hồi (quỷ binh) |
| 2 | quy_binh_phu_chu | Quỷ Binh Phù Chú | 19 | H | cận chiến (giấy bùa) |
| 2 | truong_bao | Trương Bảo — Địa Công Tướng Quân | 20 | H | **tinh anh** phép |
| 2 | truong_luong | Trương Lương — Nhân Công Tướng Quân | 21 | H | **tinh anh** cận chiến |
| 2 | truong_giac | Trương Giác — Thiên Công Tướng Quân | 22 | B | **boss** (gọi sấm, triệu hồi) |
| 3 | cho_san | Chó Săn Tây Lương | 22 | Q2 | theo bầy |
| 3 | tay_luong_binh | Tây Lương Binh | 23 | H | cận chiến |
| 3 | no_thu_ho_lao | Nỏ Thủ Hổ Lao | 24 | H | tầm xa |
| 3 | tay_luong_ky | Tây Lương Kỵ | 25 | HR | xung phong |
| 3 | thich_khach | Thích Khách | 26 | H | ẩn thân, đánh lén |
| 3 | thiet_ve_dong_gia | Thiết Vệ Đổng Gia | 27 | H | cận chiến nặng |
| 3 | hoan_quan | Hoạn Quan Áo Tím | 28 | H | phép vùng (độc) |
| 3 | ly_giac | Lý Giác | 29 | H | **tinh anh** |
| 3 | hoa_hung | Hoa Hùng | 30 | H | **tinh anh** |
| 3 | lu_bo | Lữ Bố (Hổ Lao Quan) | 32 | B | **boss** (cưỡi Xích Thố) |
| 4 | quan_vien_thuat | Quân Viên Thuật | 33 | H | cận chiến |
| 4 | dao_tac_mang_dang | Đạo Tặc Mang Đãng | 33 | H | cận chiến nhanh |
| 4 | thuy_tac_hoai_ha | Thủy Tặc Hoài Hà | 34 | H | tầm xa (lao móc) |
| 4 | tinh_chau_lang_ky | Tịnh Châu Lang Kỵ | 35 | HR | xung phong |
| 4 | ca_sau_song_hoai | Cá Sấu Sông Hoài | 36 | Q2 | phục kích dưới nước |
| 4 | ham_tran_doanh | Hãm Trận Doanh | 37 | H | cận chiến nặng, đội hình |
| 4 | phuong_si_vien_thuat | Phương Sĩ Viên Thuật | 38 | H | phép vùng |
| 4 | tran_cung | Trần Cung | 39 | H | **tinh anh** phép |
| 4 | cao_thuan | Cao Thuận | 40 | H | **tinh anh** |
| 4 | vien_thuat | Ngụy Đế Viên Thuật | 42 | B | **boss** (gọi cấm vệ) |
| 5 | ha_bac_kich_binh | Hà Bắc Kích Binh | 43 | H | cận chiến |
| 5 | gau_tuyet | Gấu Tuyết Bắc Địa | 44 | Q2 | cận chiến nặng |
| 5 | tien_dang_no_thu | Tiên Đăng Nỏ Thủ | 45 | H | tầm xa, bắn loạt |
| 5 | dai_kich_si | Đại Kích Sĩ | 46 | H | cận chiến nặng |
| 5 | o_hoan_ky | Ô Hoàn Kỵ | 47 | HR | cung trên ngựa |
| 5 | hoa_cong_o_sao | Lính Hỏa Công Ô Sào | 48 | H | ném lửa (vùng) |
| 5 | muu_si_vien_gia | Mưu Sĩ Viên Gia | 49 | H | triệu hồi, hồi máu đồng đội |
| 5 | nhan_luong | Nhan Lương | 50 | H | **tinh anh** |
| 5 | van_su | Văn Sửu | 51 | H | **tinh anh** |
| 5 | vien_thieu | Viên Thiệu | 52 | B | **boss** (gọi tên bắn, ngựa) |
| 6 | thuy_quan_kinh_chau | Thủy Quân Kinh Châu | 53 | H | cận chiến |
| 6 | thanh_chau_binh | Thanh Châu Binh | 54 | H | cận chiến |
| 6 | ho_bao_ky | Hổ Báo Kỵ | 55 | HR | xung phong |
| 6 | cung_thu_chien_thuyen | Cung Thủ Chiến Thuyền | 56 | H | tầm xa |
| 6 | giao_long | Giao Long Trường Giang | 56 | S | phép nước (vùng) |
| 6 | hoa_thuyen_cam_tu | Hỏa Thuyền Cảm Tử | 57 | H | **tự nổ** |
| 6 | thiet_lien_binh | Thiết Liên Binh | 58 | H | cận chiến nặng |
| 6 | hua_chu | Hứa Chử | 59 | H | **tinh anh** |
| 6 | ha_hau_don | Hạ Hầu Đôn | 59 | H | **tinh anh** |
| 6 | tao_thao | Tào Tháo (Xích Bích) | 60 | B | **boss** (hạm đội, lửa) |

**Tổng theo rig:** 37 H · 6 HR · 2 Q · 7 Q2 · 2 S · 6 B → **55 loại mới** (5 loại đã có).

> **Điều chỉnh vùng 1:** Xích Thố hiện rơi từ Trình Viễn Chí. Nên chuyển thành rơi từ **Lữ Bố** ở Hổ Lao Quan cho đúng truyện.
> Trình Viễn Chí đổi sang rơi Ngựa Ô.

**Mẹo giảm chi phí vẽ:** quái tinh anh dùng lại rig của quái thường cùng vùng (phóng to 1,2 lần, đổi màu, thêm phụ kiện như mũ, áo choàng, cờ sau lưng).
Quái cưỡi ngựa (HR) dùng lại 3 rig ngựa của thú cưỡi.

---

## 3. Hệ thống vũ khí

Kỹ năng cố định, nên **vũ khí là thứ làm cách đánh khác đi**.

### 3.1 Loại vũ khí: mỗi hệ 2 loại, mỗi loại biến đổi kỹ năng

| Hệ | Loại vũ khí | Đòn thường | Biến đổi 4 tuyệt kỹ |
|---|---|---|---|
| Mãnh Tướng | **Đại Đao** | chém vòng cung, trúng 2 mục tiêu | Hoành Tảo +20% bán kính · Bá Vương Nộ +1 nhịp chấn |
| Mãnh Tướng | **Trường Thương** | đâm thẳng, tầm 110, xuyên hàng | Đột Kích +40% tầm, xuyên qua địch · Hoành Tảo đổi thành quét theo hình nón phía trước |
| Quân Sư | **Quạt Lông** | phù chú bay, nổ vùng nhỏ | Hỏa Kế để lại lửa cháy 3 giây · Bát Trận Đồ +15% bán kính |
| Quân Sư | **Phù Trượng** | tia đơn, sát thương +20% | Lôi Kích nảy sang thêm 2 mục tiêu · Hồi Xuân hồi thêm 5% máu cho đồng đội gần |
| Thần Xạ | **Trường Cung** | tầm +15%, sát thương chí mạng +25% | Xuyên Vân Tiễn xuyên mọi mục tiêu trên đường bay · Ưng Nhãn kéo dài +3 giây |
| Thần Xạ | **Liên Nỏ** | tốc bắn +30%, mỗi phát yếu hơn | Liên Tiễn bắn 5 mũi thay vì 3 · Tiễn Vũ rơi 2 đợt |

- **Đổi vũ khí:** trang bị có 2 ô vũ khí (chính / phụ) và nút đổi trên HUD. Thời gian hồi khi đổi là 3 giây; đổi trong lúc đang đánh vẫn được.
- Người chơi tự tạo combo, ví dụ dùng Trường Thương để Đột Kích lao vào, rồi đổi sang Đại Đao để Hoành Tảo.

### 3.2 Bậc và độ hiếm
- **6 bậc** theo vùng: T1 cấp 1, T2 cấp 12, T3 cấp 22, T4 cấp 32, T5 cấp 42, T6 cấp 52.
- **5 độ hiếm:** Thường · Tốt · Hiếm · Sử thi · Huyền thoại (màu theo STYLE_GUIDE §6).
- **Dòng phụ ngẫu nhiên:** Tốt có 1 dòng, Hiếm 2, Sử thi 3, Huyền thoại 4. Lấy từ các nhóm:
  - công %, chí mạng, sát thương chí mạng, tốc đánh, hút máu;
  - giảm hồi chiêu một kỹ năng cụ thể;
  - tăng sát thương một kỹ năng cụ thể;
  - sát thương lên tinh anh/boss;
  - tốc chạy.

### 3.3 Nâng cấp
| Hệ thống | Mô tả |
|---|---|
| **Cường hóa** | Nâng từ +10 lên **+15**. Từ +6 dùng đá cường hóa cao cấp như hiện tại. Từ +11 cần **Đá Hộ Mệnh** để không bị tụt cấp khi thất bại |
| **Tinh luyện** | Đổi ngẫu nhiên lại 1 dòng phụ, có khoá dòng muốn giữ. Tốn Tinh Luyện Thạch (rơi ở vùng 3 trở đi) |
| **Khảm ngọc** | Số lỗ: Hiếm 1 · Sử thi 2 · Huyền thoại 3. 6 loại ngọc: công, thủ, máu, chí mạng, tốc, hút máu. Mỗi loại 5 cấp, ghép 3 viên thành 1 viên cấp cao hơn ở thợ rèn |
| **Thức tỉnh** | Chỉ cho vũ khí Sử thi trở lên. Mở 1 **Ấn kỹ năng**: thay đổi mạnh 1 trong 4 tuyệt kỹ, ví dụ Bá Vương Nộ hút quái vào giữa |

### 3.4 Thần binh (vũ khí huyền thoại có tên)
Mỗi thần binh có **nội tại riêng** gắn với 1 kỹ năng. Lấy bằng cách đúc từ mảnh rơi ở boss và nguyên liệu quý.

| Thần binh | Hệ / loại | Nguồn mảnh | Nội tại |
|---|---|---|---|
| Thanh Long Yển Nguyệt Đao | Chiến / Đại Đao | Trình Viễn Chí, Hoa Hùng | Hoành Tảo tạo lốc xoáy theo sau 2 giây |
| Phương Thiên Họa Kích | Chiến / Trường Thương | Lữ Bố | Đột Kích không tốn hồi chiêu nếu hạ được mục tiêu |
| Bát Xà Mâu | Chiến / Trường Thương | Cao Thuận, Văn Sửu | Đòn thường thứ 3 đâm xuyên gấp đôi |
| Thái Bình Yếu Thuật | Mưu / Phù Trượng | Trương Giác | Lôi Kích gọi thêm 3 tia sét ngẫu nhiên |
| Vũ Phiến Ngọa Long | Mưu / Quạt Lông | Tào Tháo (Xích Bích) | Hỏa Kế lan sang vùng cháy kế bên |
| Bá Vương Cung | Cung / Trường Cung | Nhan Lương, Viên Thiệu | Xuyên Vân Tiễn chắc chắn chí mạng lên boss |
| Gia Cát Liên Nỏ | Cung / Liên Nỏ | Trần Cung, Viên Thuật | Liên Tiễn hồi lại 1 giây cho Tiễn Vũ |

### 3.5 Hình ảnh vũ khí (quan trọng cho người vẽ)
- Rig hero đã tách vũ khí thành **bộ phận riêng**. Đề xuất: **xuất vũ khí thành lớp sprite riêng** (`weapon_<loại>_<bậc>.png`), kèm **toạ độ và góc của bàn tay theo từng frame** (`hand_anchor.json`).
- Sheet thân hero thì **không có vũ khí**, client ghép lớp vũ khí lúc chạy.
- **Lý do:** 6 hero × 6 loại vũ khí × 6 bậc mà vẽ sheet riêng thì ra hàng trăm sheet. Tách lớp chỉ cần thân 18 sheet + vũ khí 6 loại × 6 bậc × 3 hướng.
- **Cách tiết kiệm hơn:** mỗi loại vẽ 2 kiểu dáng (bậc thấp / bậc cao), các bậc còn lại đổi màu, thêm phát sáng cho Sử thi trở lên.
- Thần binh: mỗi cây 1 bộ ảnh riêng.

---

## 4. Việc lập trình (theo thứ tự)

| Bước | Việc | Ghi chú |
|---|---|---|
| L1 | **Dữ liệu tách khỏi code:** map, quái, vật phẩm, nhiệm vụ, công thức, bảng rơi đồ chuyển sang file dữ liệu (`server/content/*.ron` hoặc `.json`); `mapgen` đọc **mẫu biome + bản mô tả bố cục** | Bắt buộc trước khi làm 25 map. Không thể viết tay 25 map trong code Rust |
| L2 | **Khung vùng:** khoá vùng theo cấp và nhiệm vụ, Trạm dịch, cổng sang vùng sau; nâng cấp tối đa lên 60, đường cong kinh nghiệm mới | |
| L3 | **AI quái theo kiểu:** xung phong, tầm xa, phép vùng có báo trước, triệu hồi, tự nổ, đội hình, phục kích; tinh anh có 1 chiêu riêng; boss có nhiều giai đoạn | Mỗi kiểu là một module dùng lại cho nhiều quái |
| L4 | **Vũ khí:** 2 loại mỗi hệ biến đổi kỹ năng, 2 ô vũ khí và nút đổi, bậc và độ hiếm, dòng phụ ngẫu nhiên, cường hóa +15, tinh luyện, khảm ngọc, thức tỉnh, thần binh | Phần lớn nhất. Giao thức thêm `affixes`, `gems`, `awaken` cho item |
| L5 | **Client ghép lớp vũ khí** theo `hand_anchor.json`; giao diện tinh luyện, khảm ngọc, thức tỉnh, đổi vũ khí | Cần người vẽ giao ảnh theo mục 3.5 |
| L6 | **Nội dung vùng 2 làm mẫu:** 5 map, 10 quái, 10 nhiệm vụ, bảng rơi đồ | Chạy trọn vùng 2 trước, rồi nhân rộng |
| L7 | **Vùng 3–6:** nhân theo mẫu, 4 vùng chạy song song | |
| L8 | **Cân bằng:** công cụ mô phỏng cày cấp 1→60 (thời gian, sát thương mỗi giây, tốc độ rơi đồ) | |

---

## 5. Việc vẽ (Meshy)

| Hạng mục | Số lượng | Ghi chú |
|---|---|---|
| Quái mới | 55 (37 H, 6 HR, 2 Q, 7 Q2, 2 S, 6 B) | Tinh anh dùng lại rig, chỉ đổi màu và phụ kiện |
| Rig mới | 1 (rắn S) | |
| Biome mới (texture + decal) | khoảng 8: đầm lầy, ruộng lúa, thành cháy, cung điện, sông/bến, núi đá, tuyết, chiến thuyền/sông lớn | Mỗi biome khoảng 1–2 texture + 4 decal |
| Prop | khoảng 15–25 mỗi vùng | Dùng chung giữa các vùng nếu được |
| NPC | khoảng 6–8 mỗi thành × 5 thành | Nhiều NPC dùng chung kiểu (thủ kho, thương nhân...) chỉ đổi màu |
| Vũ khí | 6 loại × 2 kiểu dáng × 3 hướng + 7 thần binh | Theo mục 3.5, cần lớp tách riêng và toạ độ bàn tay |
| Icon | khoảng 150 (vũ khí, ngọc, đá, nguyên liệu mới) | Model rẻ hoặc render từ sprite |
| VFX | ấn kỹ năng, thức tỉnh, phép của quái và boss | Vẽ bằng script |

**Credit Meshy ước tính:** khoảng **2.500–3.500** nếu ưu tiên model rẻ và ghép từ mảnh có sẵn. Hiện còn khoảng 459, **cần nạp thêm**.
Âm thanh (ElevenLabs): khoảng 60 tiếng mới cho quái, boss và vũ khí, cộng 10 bản nhạc (2 mỗi vùng mới).

---

## 6. Lộ trình

| Mốc | Nội dung | Điều kiện xong |
|---|---|---|
| **M0** | Xong Giai đoạn 1 (checklist B, D, G) | Bản build đầy đủ ảnh thật của Trác Quận, deploy chạy được |
| **M1** | L1 + L2 + L3: khung dữ liệu, vùng, AI | Vùng 1 chạy bằng dữ liệu mới, không thay đổi gì với người chơi |
| **M2** | L4 + L5 + ảnh vũ khí | 2 loại vũ khí mỗi hệ chạy thật, đổi vũ khí, cường hóa +15, khảm ngọc |
| **M3** | L6: vùng 2 hoàn chỉnh (map, quái, nhiệm vụ, ảnh, âm thanh) | Chơi được từ cấp 1 tới 22 |
| **M4** | L7: vùng 3–6 song song | Chơi được từ cấp 1 tới 60 |
| **M5** | L8: cân bằng + test tải + đánh bóng | Sẵn sàng mở rộng người chơi |

**Thứ tự ưu tiên khi thiếu nguồn lực:** M1 → M2 → M3. Vùng 2 là **mẫu** cho toàn bộ quy trình, vùng 3–6 chỉ là nhân bản.
