# Anh Hùng Tam Quốc — Kế hoạch "Sử Ký": ~2000 nhiệm vụ theo từng năm (184–280)

> Bản nháp 2026-11-09, chờ chủ dự án duyệt. Khi duyệt xong, tài liệu này thay mục "Tổng hợp" của `KICH_BAN_NHIEM_VU.md`.
> `KICH_BAN_NHIEM_VU.md` vẫn là chuẩn về vùng, cấp và quái của 7 vùng GĐ2. 100 nhiệm vụ hiện có được giữ, chỉ gắn thêm năm.

## 1. Ý tưởng

Người chơi không đứng về một phe. Mỗi năm là một **chương Sử Ký**. Đến sự kiện lớn, người chơi làm **thân binh** dưới trướng nhân vật lịch sử làm nên sự kiện đó, đi giúp sức: năm 190 theo Quan Vũ dọn hộ vệ của Hoa Hùng, năm 208 theo Gia Cát Lượng chèo thuyền cỏ mượn tên, năm 215 theo Trương Liêu xông trận Tiêu Dao Tân, năm 263 theo Đặng Ngải mở đường Âm Bình.

Người chơi **vẫn là nhân vật của mình** (giữ hệ, ngoại hình, chiêu) và **tự đi làm nhiệm vụ một mình**. Tướng lịch sử chỉ là **NPC đứng giao việc, nói chuyện** (không chiến đấu, không đi cùng). Khoảnh khắc lớn (chém Hoa Hùng, ôm A Đẩu phá vây) được kể bằng hội thoại khi trả nhiệm vụ và tranh Sử Ký; người chơi làm phần việc hỗ trợ: dọn hộ vệ, giữ chốt, mang tin, hộ tống dân và xe lương.

Mục tiêu: người chơi xong một năm là hiểu năm đó xảy ra chuyện gì, ai đứng sau, vì sao, và muốn biết năm sau ra sao.

Mỗi năm có ba loại nhiệm vụ:

| Loại | Tỉ lệ | Người chơi là ai | Ví dụ |
|---|---|---|---|
| **Chính sử** | ~50% | Nhân vật của chính mình, đi theo các anh hùng | Đi đưa hịch, dọn đường, đánh quái, mang tin |
| **Thân binh** | ~25% | Nhân vật của mình, làm lính dưới trướng tướng của sự kiện; tướng chỉ giao việc | Theo Quan Vũ trảm Hoa Hùng, theo Triệu Vân phá vây Trường Bản |
| **Dã sử** | ~25% | Nhân vật của mình, gặp dân thường, binh lính | Dân chạy loạn, lính già kể chuyện, thương nhân, chợ |

Nhiệm vụ thân binh chạy trong **bản sao riêng** (map dựng lại cảnh, quái theo cấp người chơi). Người chơi khoác áo lính theo phe của tướng mình theo (1 lớp áo đổi màu).
Mỗi chương xong mở một trang **Sử Ký** (vài câu kể chuyện thật, kèm ghi chú "Diễn nghĩa kể khác thế nào" nếu có).

## 2. Có cần NPC rất lớn không?

Cần nhiều nhân vật có tên, nhưng **không cần làm 2000 NPC riêng**. Cách làm:

| Nhóm | Số lượng | Cách làm ảnh |
|---|---|---|
| **Tướng địch người chơi đánh trực tiếp** (boss, tinh anh) | ~50 | Làm như quái (lô L4). Tướng phe mình không chiến đấu: chỉ cần chân dung + NPC đứng |
| **Nhân vật có tên đứng ở map** (giao nhiệm vụ, nói chuyện) | ~200 | Ghép: thân chuẩn (nam, nữ, già, hoạn quan, trẻ con) × áo theo phe và chức × đầu (mặt, tóc, râu, mũ). Chỉ cần idle + talk |
| **Chân dung hội thoại** (mọi nhân vật có tên) | ~350 | 1 ảnh bán thân mỗi người, GPT Image 2 low. Rẻ nhất, hiệu quả nhất để người chơi nhận ra ai là ai |
| **Lính và dân không tên** | ~40 mẫu | Lính theo phe đổi màu: Hán/Khăn Vàng vàng, Ngụy lam, Thục lục, Ngô đỏ, Tấn đen. Dân, thương nhân, nông dân, đạo sĩ |
| **Quái và tướng địch** | dùng lại ~70 quái GĐ2 + ~60 mới | Tướng địch = NPC có tên bật AI chiến đấu |

Một nhân vật xuất hiện ở nhiều năm (Tào Tháo có mặt 184–220) thì đổi **tuổi và áo** theo giai đoạn (3 bản: trẻ, trung niên, già), không làm lại cả người.

## 3. Thay đổi hệ thống nhiệm vụ

Hiện tại: 100 nhiệm vụ viết tay trong Rust (`server/src/data/gd2.rs`, hàm `q()`), 5 loại `talk/kill/collect/gather/craft`, thưởng theo công thức, có `done`, `prereq`, `repeat`.

Với 2000 nhiệm vụ cần đổi như sau (việc lập trình, chi tiết ở `art/su_ky/GODOT_TASKS.md`):

1. **Dữ liệu ra file.** Mỗi năm một file `server/data/quests/<năm>.tsv` (nhà văn sửa được, không phải build lại Rust). Server đọc lúc khởi động. 100 nhiệm vụ cũ chuyển sang file `184.tsv`–`219.tsv`, giữ mã `q1`, `q2_01`…
2. **Trường mới:** `year` (năm), `chapter` (chương), `faction` (áo lính người chơi khoác, tùy chọn), `scene` (bản sao), `lines` (hội thoại nhiều người, mỗi câu có người nói), `codex` (trang Sử Ký mở khi xong), `next` (nối thẳng nhiệm vụ sau, tự nhận).
3. **Loại nhiệm vụ thêm 5 loại** (ngoài 5 loại cũ):

   | Loại | Nghĩa | Ví dụ |
   |---|---|---|
   | `reach` | Đi đến một điểm trên map | Mang hịch đến Toan Táo |
   | `escort` | Hộ tống NPC đến đích, NPC không được chết | Hộ tống hai chị dâu qua năm cửa ải |
   | `defend` | Giữ một điểm N giây | Điển Vi giữ cổng trại Uyển Thành |
   | `duel` | Đấu tay đôi với tướng địch trong bản sao | Thái Sử Từ đấu Tôn Sách |
   | `choose` | Chọn câu trả lời trong hội thoại (có câu đúng sử) | Long Trung đối: chọn kế chia ba thiên hạ |

4. **Thân binh:** không có NPC chiến đấu. Vào `scene`, người chơi tự làm việc (kill/defend/escort dân, xe/reach…); tướng đứng ở điểm giao/trả. Người chơi chết = thua, làm lại ngay, không mất đồ. Khoảnh khắc lớn kể bằng `lines` khi trả nhiệm vụ.
5. **Sách Sử Ký (UI):** dòng thời gian 184–280, mỗi năm một trang, có tranh minh họa, chân dung nhân vật đã gặp, ô "Sử thật / Diễn nghĩa".
6. **Thưởng:** giữ công thức `E(lv)` nhưng chia nhỏ theo số nhiệm vụ trong vùng, để 2000 nhiệm vụ không làm người chơi lên cấp quá nhanh. Nhiệm vụ thân binh thưởng thêm danh hiệu ("Thân binh của Quan Vũ"…) và đồ kỷ niệm của tướng đó.
7. **Cấp:** 184–219 nằm trong 7 vùng hiện có (cấp 1–180). 220–280 cần vùng mới (GĐ3) — xem quyết định ở mục 7.

## 4. Danh sách theo từng năm

> **Đã chốt 2026-11-09:** tổng **2000 nhiệm vụ** = **1000 cho 184–219** + **1000 cho 220–280**, chỉ giữ sự kiện quan trọng. Cột NV dưới đây là bản đầy đủ ban đầu (~4295); số chính thức từng năm ở `su_ky/00_DANH_MUC.md` mục 1, chi tiết từng sự kiện (map, quái, tướng theo) ở `su_ky/A_184-192.md` … `su_ky/E_235-280.md`.

Cột **Hóa thân** (nay là **Theo tướng**) là tướng người chơi làm thân binh trong sự kiện đó. **NV** là số nhiệm vụ của bản đầy đủ ban đầu.

### Giai đoạn A — Khăn Vàng và Thập Thường Thị (184–189) · vùng 1–2 · cấp 1–30

| Năm | Sự kiện chính | Theo tướng | NV |
|---|---|---|---|
| 184 | Trương Giác khởi nghĩa Khăn Vàng · Đào viên kết nghĩa · Trác Quận phá Trình Viễn Chí · Lư Thực vây Quảng Tông, bị bắt xe tù · Hoàng Phủ Tung, Tào Tháo hỏa công Trường Xã · Tôn Kiên leo thành Uyển · Trương Giác chết, anh em Trương Bảo, Trương Lương bị diệt | Lưu Bị, Quan Vũ, Trương Phi, Tào Tháo, Tôn Kiên | 130 |
| 185 | Trương Phi đánh roi Đốc Bưu ở An Hỷ, ba anh em bỏ quan · Hắc Sơn tặc Trương Yên · Biên Chương, Hàn Toại nổi loạn Lương Châu, Đổng Trác và Tôn Kiên theo Trương Ôn đi dẹp | Trương Phi, Tôn Kiên | 30 |
| 186 | Tào Tháo làm Tế Nam tướng, phá dâm từ, trị quan tham · Lưu Bị lưu lạc | Tào Tháo | 15 |
| 187 | Khu Tinh nổi loạn, Tôn Kiên làm thái thú Trường Sa dẹp yên · Trương Thuần, Trương Cử làm phản ở U Châu | Tôn Kiên | 25 |
| 188 | Lập Tây Viên bát hiệu úy (Tào Tháo, Viên Thiệu) · Đặt chức Châu mục · Bạch Ba tặc, Khăn Vàng Thanh Châu nổi lại · Lưu Ngu, Công Tôn Toản dẹp Trương Thuần | Công Tôn Toản | 25 |
| 189 | Linh Đế băng · Hà Tiến bị Thập Thường Thị giết · Viên Thiệu đánh vào cung giết hoạn quan · Thiếu Đế chạy ra Bắc Mang gặp Đổng Trác · Lữ Bố giết Đinh Nguyên theo Đổng · Đổng Trác phế Thiếu Đế lập Hiến Đế · Tào Tháo dâng đao hành thích không thành, Trần Cung tha, giết nhà Lã Bá Xa | Viên Thiệu, Tào Tháo, Trần Cung | 60 |

### Giai đoạn B — Đổng Trác loạn kinh (190–192) · vùng 3 · cấp 30–60

| Năm | Sự kiện chính | Theo tướng | NV |
|---|---|---|---|
| 190 | Tào Tháo phát hịch, 18 lộ chư hầu hội Toan Táo, Viên Thiệu minh chủ · Hoa Hùng chém Du Thiệp, Phan Phượng · Quan Vũ ôn tửu trảm Hoa Hùng · Tam anh chiến Lữ Bố ở Hổ Lao · Đổng Trác đốt Lạc Dương dời đô Trường An · Tào Tháo truy kích thua ở Huỳnh Dương, Tào Hồng nhường ngựa · Tôn Kiên vớt Ngọc tỷ dưới giếng | Quan Vũ, Trương Phi, Tào Hồng, Tôn Kiên | 110 |
| 191 | Viên Thiệu lấy Ký Châu của Hàn Phức · Tôn Kiên đánh Lưu Biểu, trúng phục chết ở Hiện Sơn · Triệu Vân theo Công Tôn Toản, cứu Toản trước Văn Xú | Triệu Vân, Tôn Sách (trẻ) | 55 |
| 192 | Giới Kiều: Khúc Nghĩa phá Bạch Mã Nghĩa Tòng · Vương Doãn, Điêu Thuyền dùng liên hoàn kế · Lữ Bố giết Đổng Trác · Lý Thôi, Quách Dĩ đánh Trường An, Vương Doãn chết · Tào Tháo thu hàng 30 vạn Khăn Vàng Thanh Châu · Tuân Úc theo Tào | Điêu Thuyền, Lữ Bố, Vương Doãn | 70 |

### Giai đoạn C — Quần hùng tranh đất (193–199) · vùng 4 · cấp 60–90

| Năm | Sự kiện chính | Theo tướng | NV |
|---|---|---|---|
| 193 | Tào Tung bị giết ở Từ Châu, Tào Tháo báo thù · Thái Sử Từ phá vây Bắc Hải, Lưu Bị cứu Khổng Dung · Viên Thuật thua ở Khuông Đình | Thái Sử Từ | 45 |
| 194 | Lữ Bố, Trần Cung chiếm Duyện Châu · Lửa Bộc Dương, Tào Tháo suýt chết, Điển Vi cứu · Đào Khiêm ba lần nhường Từ Châu, Lưu Bị nhận | Điển Vi, Lưu Bị | 60 |
| 195 | Hiến Đế chạy về đông giữa lúc Lý Thôi, Quách Dĩ đánh nhau · Tôn Sách mượn quân Viên Thuật vượt sông, đấu Thái Sử Từ ở Thần Đình · Chu Du theo Tôn Sách · Tào Tháo phá Lữ Bố ở Cự Dã | Tôn Sách, Chu Du | 60 |
| 196 | Tào Tháo rước Hiến Đế về Hứa Xương, lập đồn điền · Trương Phi say rượu mất Từ Châu vào tay Lữ Bố · Lữ Bố bắn kích viên môn · Tôn Sách lấy Cối Kê, diệt Nghiêm Bạch Hổ | Lữ Bố, Tôn Sách | 55 |
| 197 | Uyển Thành: Trương Tú hàng rồi phản theo kế Giả Hủ, Điển Vi chết giữ cổng, Tào Ngang nhường ngựa cho cha · Viên Thuật xưng đế ở Thọ Xuân · Tôn Sách tuyệt giao Viên Thuật | Điển Vi, Giả Hủ | 55 |
| 198 | Tào đánh Trương Tú, Giả Hủ đoán trúng hai lần · Vây Hạ Bì, xả nước sông Nghi, Tứ · Cao Thuận và Hãm Trận doanh · Bạch Môn Lâu: Lữ Bố, Trần Cung chết, Trương Liêu hàng | Cao Thuận, Trần Cung, Trương Liêu | 70 |
| 199 | Thanh mai chử tửu luận anh hùng · Viên Thuật chết đòi bát nước mật · Lưu Bị giết Xa Trụ giữ Từ Châu · Dịch Kinh: Công Tôn Toản tự thiêu · Tôn Sách lấy Lư Giang, cưới Đại Kiều; Chu Du cưới Tiểu Kiều · Đổng Thừa nhận Y đới chiếu | Lưu Bị, Tôn Sách | 65 |

### Giai đoạn D — Quan Độ, thống nhất Hà Bắc (200–207) · vùng 5 · cấp 90–120

| Năm | Sự kiện chính | Theo tướng | NV |
|---|---|---|---|
| 200 | Y đới chiếu lộ, Đổng Thừa bị giết · Tào đánh Từ Châu, Quan Vũ hàng Tào với ba điều ước · Bạch Mã trảm Nhan Lương · Diên Tân trừ Văn Xú · Quá ngũ quan trảm lục tướng · Cổ Thành hội, Trương Phi nghi rồi tin · Tôn Sách bị môn khách Hứa Cống đâm, Tôn Quyền nối nghiệp · Quan Độ: Hứa Du bỏ Viên theo Tào, đốt kho lương Ô Sào, Trương Cáp hàng | Quan Vũ, Tào Tháo, Tôn Quyền | 140 |
| 201 | Thương Đình, Viên Thiệu thua lần nữa · Lưu Bị thua ở Nhữ Nam, chạy về nương Lưu Biểu | Lưu Bị | 35 |
| 202 | Viên Thiệu chết, Viên Đàm và Viên Thượng tranh ngôi · Lưu Bị phục binh đốt Bác Vọng, phá Hạ Hầu Đôn | Lưu Bị, Triệu Vân | 40 |
| 203 | Tào chia rẽ anh em họ Viên rồi đánh Lê Dương · Tôn Quyền đánh Hoàng Tổ, Lăng Tháo tử trận | Lăng Thống | 30 |
| 204 | Tào xả nước sông Chương lấy Nghiệp thành, Thẩm Phối chết không hàng · Tào Phi lấy Chân thị | Thẩm Phối, Tào Phi | 40 |
| 205 | Viên Đàm chết ở Nam Bì · Trương Yên đem Hắc Sơn quân hàng Tào | Tào Thuần (Hổ Báo kỵ) | 30 |
| 206 | Cao Cán giữ Hồ Quan thất bại · Tào dẹp hải tặc Quản Thừa | Nhạc Tiến | 20 |
| 207 | Bạch Lang Sơn: Trương Liêu phá Ô Hoàn, chém Đạp Đốn · Quách Gia chết · Công Tôn Khang dâng đầu anh em Viên · Đích Lư nhảy suối Đàn Khê · Từ Thứ phá trận Bát Môn Kim Tỏa · Tam cố thảo lư, Long Trung đối | Trương Liêu, Từ Thứ, Lưu Bị | 75 |

### Giai đoạn E — Xích Bích và chia Kinh Châu (208–214) · vùng 6 · cấp 120–150

| Năm | Sự kiện chính | Theo tướng | NV |
|---|---|---|---|
| 208 | Tôn Quyền diệt Hoàng Tổ, Cam Ninh về Ngô · Lưu Biểu chết, Lưu Tông hàng · Lửa Tân Dã · Trường Bản: Triệu Vân cứu A Đẩu, Trương Phi hét gãy cầu · Gia Cát Lượng thiệt chiến quần nho, khích Chu Du · Thuyền cỏ mượn tên · Tưởng Cán trộm thư, Sái Mạo bị chém · Khổ nhục kế Hoàng Cái · Bàng Thống liên hoàn kế · Mượn gió đông · Hỏa thiêu Xích Bích · Hoa Dung đạo, Quan Vũ tha Tào | Triệu Vân, Trương Phi, Gia Cát Lượng, Hoàng Cái, Chu Du, Quan Vũ | 180 |
| 209 | Chu Du đánh Nam Quận, trúng tên · Lưu Bị lấy bốn quận Kinh Nam: Triệu Vân Quế Dương, Trương Phi Vũ Lăng, Quan Vũ Trường Sa gặp Hoàng Trung, Ngụy Diên · Tôn Quyền đánh Hợp Phì · Cam Lộ tự, Lưu Bị cưới Tôn Thượng Hương, ba túi gấm | Hoàng Trung, Triệu Vân, Tôn Thượng Hương | 80 |
| 210 | Chu Du chết ở Ba Khâu, Gia Cát Lượng viếng · Đồng Tước Đài · Bàng Thống làm huyện lệnh Lỗi Dương, một ngày xử xong trăm việc · Lỗ Túc cho mượn Kinh Châu | Bàng Thống, Lỗ Túc | 40 |
| 211 | Đồng Quan: Mã Siêu báo thù cha, Tào Tháo cắt râu bỏ áo bào · Hứa Chử cởi trần đấu Mã Siêu · Giả Hủ ly gián Mã Siêu, Hàn Toại · Trương Tùng dâng bản đồ Tây Xuyên · Lưu Bị vào Thục | Mã Siêu, Hứa Chử | 70 |
| 212 | Nhu Tu khẩu · Tuân Úc chết · Lưu Bị trở mặt Lưu Chương, chém Dương Hoài, Cao Bái · Tôn Thượng Hương về Ngô, Triệu Vân, Trương Phi chặn thuyền giữ A Đẩu | Triệu Vân | 45 |
| 213 | Tào Tháo làm Ngụy Công · Mã Siêu lấy Ký thành, Dương Phụ, Khương Tự báo thù · Lưu Bị vây Lạc Thành | Dương Phụ | 40 |
| 214 | Lạc Phượng Pha, Bàng Thống chết · Trương Phi nghĩa thích Nghiêm Nhan · Mã Siêu đấu Trương Phi đêm Gia Manh quan rồi về Lưu Bị · Lưu Chương hàng, Lưu Bị lĩnh Ích Châu | Trương Phi, Mã Siêu | 70 |

### Giai đoạn F — Hán Trung và Kinh Châu thất thủ (215–219) · vùng 7 · cấp 150–180

| Năm | Sự kiện chính | Theo tướng | NV |
|---|---|---|---|
| 215 | Tào phá Dương Bình quan, Trương Lỗ hàng · Quan Vũ đơn đao phó hội · Chia Kinh Châu theo sông Tương · Tiêu Dao Tân: Trương Liêu 800 quân phá 10 vạn, Tôn Quyền phi ngựa qua cầu gãy · Trương Phi phá Trương Cáp ở Ngõa Khẩu | Quan Vũ, Trương Liêu, Lăng Thống | 75 |
| 216 | Tào Tháo làm Ngụy Vương · Tả Từ trêu Tào Tháo | Tả Từ | 30 |
| 217 | Nhu Tu lần hai, Cam Ninh trăm kỵ cướp trại Tào · Lỗ Túc chết, Lã Mông thay · Tào Phi làm thế tử | Cam Ninh, Lã Mông | 40 |
| 218 | Cảnh Kỷ nổi loạn ở Hứa Đô · Lưu Bị đánh Dương Bình quan · Tào Chương đánh Ô Hoàn | Hoàng Trung, Tào Chương | 35 |
| 219 | Định Quân Sơn: Pháp Chính chỉ đường, Hoàng Trung chém Hạ Hầu Uyên · Hán Thủy: Triệu Vân mở cổng trại không thành · "Kê lặc", Dương Tu chết · Lưu Bị xưng Hán Trung Vương, phong Ngũ Hổ tướng · Tương Phàn: Quan Vũ dìm bảy quân, bắt Vu Cấm, chém Bàng Đức · Cạo xương chữa độc · Từ Hoảng giải vây Phàn Thành · Lã Mông áo trắng qua sông · Mạch Thành, Quan Vũ chết | Hoàng Trung, Triệu Vân, Quan Vũ, Lã Mông | 160 |

### Giai đoạn G — Tam quốc đỉnh lập, Gia Cát Lượng Bắc phạt (220–234) · GĐ3 vùng 8–10

| Năm | Sự kiện chính | Theo tướng | NV |
|---|---|---|---|
| 220 | Tào Tháo chết · Tào Thực làm thơ bảy bước · Hán Hiến Đế nhường ngôi, nhà Ngụy lập · Mạnh Đạt hàng Ngụy | Tào Thực, Tào Phi | 60 |
| 221 | Lưu Bị xưng đế, lập Thục Hán · Trương Phi bị Phạm Cương, Trương Đạt giết · Đông chinh đánh Ngô · Tôn Quyền nhận phong Ngô Vương | Lưu Bị, Gia Cát Cẩn | 50 |
| 222 | Di Lăng: Lục Tốn đốt 700 dặm doanh trại · Quan Hưng, Trương Bào lập công · Cam Ninh chết · Lục Tốn lạc vào Bát Trận Đồ · Tào Phi chia ba đường đánh Ngô | Lục Tốn, Quan Hưng | 80 |
| 223 | Bạch Đế thành thác cô, Lưu Bị chết · Lưu Thiện lên ngôi · Gia Cát Lượng ngồi yên phá năm đường quân Ngụy · Đặng Chi sang Ngô giảng hòa | Gia Cát Lượng, Đặng Chi | 45 |
| 224 | Tào Phi đánh Ngô ở Quảng Lăng, Từ Thịnh dựng thành giả bằng cót | Từ Thịnh | 25 |
| 225 | Nam chinh: dẹp Ung Khải, Cao Định · Bảy lần bắt Mạnh Hoạch · Mã Tắc kế "công tâm" · Chúc Dung phu nhân · Mộc Lộc đại vương cưỡi voi · Đằng giáp binh Ngột Đột Cốt | Gia Cát Lượng, Chúc Dung, Mạnh Hoạch | 120 |
| 226 | Tào Phi chết, Tào Duệ lên · Văn Sính giữ Thạch Dương chống Tôn Quyền | Văn Sính | 25 |
| 227 | Xuất Sư Biểu · Tư Mã Ý bị bãi chức vì kế ly gián · Mạnh Đạt mưu về Thục | Gia Cát Lượng | 25 |
| 228 | Bắc phạt lần 1: lấy Thiên Thủy, thu Khương Duy · Triệu Vân già chém năm con Hàn Đức · Tư Mã Ý tám ngày bắt Mạnh Đạt · Nhai Đình mất · Không thành kế · Khóc chém Mã Tắc · Thạch Đình: Chu Phường giả hàng, Tào Hưu thua · Trần Thương: Hác Chiêu giữ thành | Khương Duy, Triệu Vân, Gia Cát Lượng, Hác Chiêu | 110 |
| 229 | Bắc phạt lần 3, lấy Vũ Đô, Âm Bình · Tôn Quyền xưng đế · Triệu Vân mất | Trần Thức, Tôn Quyền | 40 |
| 230 | Tào Chân chia ba đường đánh Thục, mưa ba mươi ngày phải lui · Ngô đi Di Châu (Đài Loan) | Vệ Ôn | 30 |
| 231 | Bắc phạt lần 4 ở Kỳ Sơn, gặt lúa Lũng Thượng, trâu gỗ chở lương · Trương Cáp chết ở Mộc Môn đạo · Lý Nghiêm giả chiếu | Gia Cát Lượng, Ngụy Diên | 60 |
| 232 | Tích lương, luyện binh ở Hoàng Sa · Tào Thực mất | Khương Duy | 20 |
| 233 | Công Tôn Uyên giết sứ Ngô · Mãn Sủng xây Hợp Phì tân thành | Mãn Sủng | 25 |
| 234 | Bắc phạt lần 5, Ngũ Trượng Nguyên · Gửi khăn yếm cho Tư Mã Ý · Lửa Thượng Phương cốc, mưa cứu Tư Mã Ý · Đèn thất tinh · Gia Cát Lượng mất · "Gia Cát chết đuổi Trọng Đạt sống" · Ngụy Diên phản, Mã Đại chém | Gia Cát Lượng, Tư Mã Ý, Mã Đại | 110 |

### Giai đoạn H — Tư Mã nắm quyền, Khương Duy Bắc phạt (235–262) · GĐ3 vùng 11

| Năm | Sự kiện chính | Theo tướng | NV |
|---|---|---|---|
| 235 | Tưởng Uyển giữ nước Thục · Tào Duệ xây cung điện lớn | Tưởng Uyển | 15 |
| 236 | Ngô đúc tiền lớn · Biên giới yên | — | 10 |
| 237 | Công Tôn Uyên xưng Yên Vương, Vô Khâu Kiệm đánh thua | Vô Khâu Kiệm | 15 |
| 238 | Tư Mã Ý đi nghìn dặm diệt Công Tôn Uyên ở Tương Bình | Tư Mã Ý | 35 |
| 239 | Tào Duệ chết, Tào Phương lên, Tào Sảng và Tư Mã Ý cùng phụ chính | Tư Mã Ý | 20 |
| 240 | Khương Duy đánh Lũng Tây | Khương Duy | 10 |
| 241 | Ngô bốn đường đánh Ngụy, Toàn Tông thua ở Thược Pha | Chu Nhiên | 25 |
| 242 | Tôn Quyền lập Tôn Hòa làm thái tử, mầm Nhị cung tranh | — | 10 |
| 243 | Gia Cát Khác đánh Lục An | Gia Cát Khác | 10 |
| 244 | Hưng Thế: Tào Sảng đánh Thục, Vương Bình, Phí Y giữ hiểm · Vô Khâu Kiệm phá Cao Câu Ly | Vương Bình | 35 |
| 245 | Lục Tốn mất vì Nhị cung tranh | Lục Tốn | 15 |
| 246 | Vô Khâu Kiệm phá kinh đô Cao Câu Ly | Vô Khâu Kiệm | 15 |
| 247 | Khương Duy đánh Lương Châu | Khương Duy | 15 |
| 248 | Tư Mã Ý giả bệnh lừa Lý Thắng | Tư Mã Ý | 20 |
| 249 | Chính biến Cao Bình Lăng, Tào Sảng bị giết · Hạ Hầu Bá chạy sang Thục · Khương Duy đánh Khúc Sơn | Tư Mã Ý, Hạ Hầu Bá | 50 |
| 250 | Tôn Hòa bị phế · Khương Duy đánh Tây Bình | Khương Duy | 20 |
| 251 | Vương Lăng mưu phản · Tư Mã Ý mất | Vương Lăng | 25 |
| 252 | Tôn Quyền mất, Tôn Lượng lên · Đông Hưng: Đinh Phụng cởi giáp đánh trong tuyết | Đinh Phụng, Gia Cát Khác | 50 |
| 253 | Gia Cát Khác vây Hợp Phì tân thành thất bại, bị Tôn Tuấn giết · Phí Y bị Quách Tuần đâm · Khương Duy vây Địch Đạo | Trương Đặc (giữ Hợp Phì) | 45 |
| 254 | Tư Mã Sư phế Tào Phương, lập Tào Mao · Khương Duy lấy ba huyện Lũng Tây | Khương Duy | 35 |
| 255 | Vô Khâu Kiệm, Văn Khâm khởi binh · Văn Ương một mình xông trận, Tư Mã Sư chết · Thao Tây: Khương Duy đại thắng Vương Kinh | Văn Ương, Khương Duy | 60 |
| 256 | Đoạn Cốc: Đặng Ngải phá Khương Duy · Tôn Lâm chuyên quyền | Đặng Ngải | 35 |
| 257 | Gia Cát Đản khởi binh ở Thọ Xuân · Khương Duy ra Mang Thủy | Gia Cát Đản | 40 |
| 258 | Thọ Xuân vỡ, Gia Cát Đản chết · Tôn Hưu cùng Đinh Phụng giết Tôn Lâm | Đinh Phụng | 45 |
| 259 | Khương Duy đổi phép giữ Hán Trung | — | 10 |
| 260 | Tào Mao: "Lòng Tư Mã Chiêu người qua đường đều biết", đem quân đánh rồi bị giết | Tào Mao | 40 |
| 261 | Hoàng Hạo lộng quyền ở Thục | — | 10 |
| 262 | Khương Duy thua ở Hầu Hòa, lui về Đạp Trung · Kê Khang bị giết | Khương Duy | 30 |

### Giai đoạn I — Ba nước về một (263–280) · GĐ3 vùng 12

| Năm | Sự kiện chính | Theo tướng | NV |
|---|---|---|---|
| 263 | Ngụy diệt Thục: Chung Hội đánh Kiếm Các, Khương Duy giữ · Đặng Ngải vượt Âm Bình, cuốn chăn lăn xuống núi · Miên Trúc: Gia Cát Chiêm, Gia Cát Thượng tử trận · Lưu Thiện hàng · Lưu Kham tự vẫn ở miếu Chiêu Liệt | Đặng Ngải, Khương Duy, Gia Cát Chiêm | 120 |
| 264 | Chung Hội cùng Khương Duy mưu phản ở Thành Đô, cả hai chết · Đặng Ngải bị giết · "Vui ở đây, không nhớ Thục" · Tôn Hạo lên ngôi | Khương Duy | 60 |
| 265 | Tư Mã Chiêu mất, Tư Mã Viêm nhận nhường ngôi, lập nhà Tấn | Tư Mã Viêm | 30 |
| 266 | Tôn Hạo dời đô Vũ Xương | — | 10 |
| 267 | Ngô xây cung Chiêu Minh | — | 10 |
| 268 | Đinh Phụng đánh Hợp Phì · Thi Tích ở Giang Hạ | Đinh Phụng | 15 |
| 269 | Dương Hỗ trấn Kinh Châu, khai hoang tích lương | Dương Hỗ | 15 |
| 270 | Lục Kháng giữ Tây Lăng | Lục Kháng | 10 |
| 271 | Tôn Hạo đi tuần bắc trong tuyết | — | 10 |
| 272 | Bộ Xiển đem Tây Lăng hàng Tấn · Lục Kháng vây lại, đánh lui Dương Hỗ | Lục Kháng | 45 |
| 273 | Dương Hỗ và Lục Kháng giữ lễ: gửi rượu, gửi thuốc cho nhau | Dương Hỗ | 10 |
| 274 | Lục Kháng mất, dâng biểu khuyên Tôn Hạo | Lục Kháng | 10 |
| 275 | Vương Tuấn đóng lâu thuyền ở Ích Châu | Vương Tuấn | 10 |
| 276 | Dương Hỗ dâng kế diệt Ngô | — | 10 |
| 277 | Tôn Hạo giết trung thần | — | 10 |
| 278 | Dương Hỗ mất, tiến cử Đỗ Dự | Dương Hỗ | 20 |
| 279 | Tấn sáu đường đánh Ngô | Đỗ Dự | 45 |
| 280 | Vương Tuấn đốt xích sắt chắn sông, xuống Thạch Đầu · Trương Đễ tử trận · Tôn Hạo hàng · Ba nước về Tấn | Vương Tuấn, Trương Đễ | 80 |

### Tổng

| Giai đoạn | Năm | Vùng | NV |
|---|---|---|---|
| A | 184–189 | 1–2 | 285 |
| B | 190–192 | 3 | 235 |
| C | 193–199 | 4 | 410 |
| D | 200–207 | 5 | 410 |
| E | 208–214 | 6 | 525 |
| F | 215–219 | 7 | 340 |
| **184–219 (GĐ2 hiện có, cấp 1–180)** | | | **2205** |
| G | 220–234 | 8–10 | 825 |
| H | 235–262 | 11 | 745 |
| I | 263–280 | 12 | 520 |
| **Toàn bộ 184–280** | | | **4295** |

> Đã rút gọn còn 1000 + 1000 (xem `su_ky/00_DANH_MUC.md`).

## 5. Ảnh: chuyển sang GPT Image 2 (low)

Từ 2026-11-09 sinh ảnh bằng `tools/gpt-image.mjs` (GPT Image 2, `quality: low`, gọi Beeknoee như imservice). Meshy chỉ còn dùng khi cần ảnh tham chiếu (image-to-image) để khớp nhân vật đã duyệt.

```
node tools/gpt-image.mjs art/su_ky/portrait/quan_vu.png "Guan Yu, long black beard, green robe over armor, green headscarf" --style portrait
node tools/gpt-image.mjs art/su_ky/npc/hoan_quan.png "Han dynasty eunuch, pale face, black court hat" --style npc
```

Khối STYLE tự gắn sau mô tả (chibi 2,5 đầu, cel-shade 2 tông, viền nâu đậm `#3B2416`, sáng trên-trái, nền magenta `#FF00FF`). Các `--style`: `chibi`, `npc`, `monster`, `prop`, `icon`, `portrait`, `ground`, `none`.
Sau khi sinh: xoá nền bằng `art/tools/process_sprite`, ép bảng màu `STYLE_GUIDE.md §6`, chỉ chép bản 1x vào client.

Ảnh cần cho Sử Ký (ước tính):

| Loại | Số ảnh |
|---|---|
| Chân dung hội thoại | ~350 |
| NPC đứng map (ghép thân, áo, đầu) | ~60 đầu + ~30 áo |
| Tướng địch đánh trực tiếp (boss, tinh anh) | ~50 |
| Lính và dân theo phe | ~40 |
| Tranh minh họa Sử Ký (1–3 mỗi năm) | ~150 |
| Icon vật phẩm nhiệm vụ | ~200 |

## 6. Thứ tự làm

| Bước | Việc | Kết quả |
|---|---|---|
| S0 | Hệ thống: dữ liệu ra file TSV, 5 loại mới, hóa thân, sách Sử Ký | Lập trình (agent khác) |
| S1 | **Năm mẫu 184** đầy đủ: 59 NV, 5 cảnh thân binh, chân dung và NPC bằng GPT Image 2 | Chủ dự án chơi thử và duyệt |
| S2 | 185–199 (vùng 1–4 dày thêm) | |
| S3 | 200–219 (vùng 5–7 dày thêm) | Xong GĐ2 |
| S4 | 220–234 | Cần vùng 8–10 |
| S5 | 235–280 | Cần vùng 11–12 |

Viết nhiệm vụ: mỗi năm một file TSV, lời thoại viết bằng tiếng Việt dễ đọc, đúng sử; chỗ Diễn nghĩa khác sử thì ghi rõ trong trang Sử Ký.

## 7. Cần chủ dự án quyết

1. ~~2000 hay ~4295?~~ **Đã chốt:** 1000 (184–219) + 1000 (220–280).
2. **Đã chốt: nâng cấp tối đa (300, P7–P10, xem `su_ky/00_DANH_MUC.md` mục 2).** ~~Sau năm 219 người chơi lên cấp thế nào?~~ Nâng cấp tối đa (ví dụ 300, thêm phẩm P7–P10) hay giữ 180 và năm 220–280 chỉ thưởng danh hiệu, đồ hóa thân, Sử Ký?
3. ~~Hóa thân khác hệ?~~ **Đã chốt:** không hóa thân. Người chơi làm **thân binh** của tướng, giữ nguyên hệ và chiêu của mình.
4. **Đã chốt: cảnh hóa thân theo Diễn nghĩa, Sử Ký ghi sử thật.** ~~Theo sử hay theo Diễn nghĩa?~~ Đề xuất: theo Diễn nghĩa cho cảnh hóa thân (hấp dẫn hơn), trang Sử Ký ghi sử thật.
