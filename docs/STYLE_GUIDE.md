# Anh Hùng Tam Quốc — Hướng dẫn style hình ảnh

Mọi hình trong game (nhân vật, quái, NPC, ngựa, hiệu ứng, icon, tileset, UI) đều phải theo tài liệu này.
Hình đúng style mà sai kích thước hoặc pivot vẫn phải làm lại. Thông số kỹ thuật xem `YEU_CAU_SPRITE.md`.

**Tóm tắt style:** 2D vẽ tay kiểu hoạt hình chibi, tô màu cel-shade 2 tông có highlight, viền nâu đậm,
màu tươi nhưng hơi ấm như tranh cổ, góc nhìn 3/4 từ trên xuống. **Không làm pixel art, không vẽ 3D, không vẽ tả thực.**

## 1. Bước 0 — Duyệt ảnh chuẩn (style anchor) trước khi vẽ hàng loạt

Trước khi vẽ cả loạt, người vẽ nộp 3 hình mẫu:

1. **Mãnh Tướng**, hướng xuống, 1 frame idle
2. **Sói Xám**, hướng sang phải, 1 frame idle
3. **Một mảnh nền** gồm cỏ, đường đất và 1 cây đào

Ba hình này được duyệt xong sẽ thành **ảnh chuẩn**, lưu vào `docs/style/anchor_*.png`.
Mọi hình sau phải đặt cạnh ảnh chuẩn để so: cùng độ dày viền, cùng cách đổ bóng, cùng độ đậm màu.

## 2. Góc nhìn và ánh sáng

| Mục | Quy định |
|---|---|
| Góc nhìn | Nhìn chéo từ trên xuống khoảng 35–40°. Thấy mặt trước nhân vật và một phần đỉnh đầu, thấy mặt trên của mái nhà và tảng đá. |
| Nguồn sáng | **Luôn từ trên-trái.** Vùng sáng ở phía trên-trái, vùng tối ở dưới-phải. |
| Bóng đổ dưới chân | **Không vẽ.** Game tự vẽ một hình elip mờ dưới chân. |
| Nền | Trong suốt hoàn toàn. Không để viền trắng, viền hồng hay lem màu nền quanh nhân vật. |

## 3. Tỉ lệ (theo ô sprite 128×128 px)

| Đối tượng | Chiều cao trong ô | Tỉ lệ |
|---|---|---|
| Nhân vật người chơi và NPC | **96 px** (từ chân đến đỉnh đầu, không tính vũ khí giơ cao) | Đầu ≈ 38 px, tổng cao ≈ **2.5 đầu** (chibi) |
| Thỏ Rừng | ~44 px | Mập, tròn |
| Sói Xám | cao ~60 px, dài ~90 px | |
| Sơn Tặc, Lính Khăn Vàng | 92–96 px | Cùng tỉ lệ chibi với người chơi |
| Boss Trình Viễn Chí | ~200 px (trong ô 256) | Đầu to bằng 2.8 đầu người chơi, vai rất rộng |
| Ngựa | dài ~140 px, cao ~100 px (ô 160×128) | Chibi nhẹ: chân ngắn, đầu hơi to |
| Vũ khí | Được vượt ra ngoài thân nhưng không ra khỏi ô | |

Mắt to, đơn giản: tròng đen và 1 chấm sáng. Mặt biểu cảm rõ dù chỉ nhìn ở 96 px.

## 4. Nét viền

- **Viền ngoài 3 px** ở ô 128 (vẽ ở bản 2x thì dùng 6 px), màu **#2A1A12** (nâu đen). **Không dùng đen tuyền #000.**
- Nét bên trong (nếp áo, giáp) 1.5 px, có thể dùng màu tối của chính mảng màu đó thay cho viền nâu.
- Hiệu ứng (VFX) **không có viền**, chỉ dùng phát sáng và phép cộng sáng (additive).
- Tileset: viền mỏng 2 px, màu tối hơn của chính vật liệu, để nền không nổi bật hơn nhân vật.

## 5. Tô màu

- **Cel-shade:** 1 tông nền, 1 tông tối (bóng), 1 tông sáng (highlight nhỏ). Không dùng gradient mềm trên nhân vật.
- Bóng: lấy màu nền, **xoay hue khoảng 15° về phía tím hoặc đỏ** rồi giảm sáng khoảng 25%. Không chỉ pha thêm đen.
- Highlight: chỉ đặt ở kim loại, tóc và mắt.
- **Không có texture vải hay giấy** trên nhân vật. Texture giấy cổ chỉ dùng cho UI.

## 6. Bảng màu chính (bắt buộc dùng)

Bóng và highlight được phép lấy từ các màu này theo quy tắc ở mục 5.
Hạn chế thêm màu mới. Nếu cần thì ghi lại để cập nhật bảng.

### Da, tóc, viền

| Tên | Hex | Dùng cho |
|---|---|---|
| Viền | `#2A1A12` | Viền ngoài mọi nhân vật |
| Da sáng | `#F2C9A0` | Da người |
| Da tối | `#D9A27A` | Bóng của da |
| Da đỏ (Quan Vũ) | `#C8553D` | |
| Da sạm (Trương Phi) | `#8C5A3C` | |
| Tóc đen | `#2B2321` | |
| Tóc, râu bạc | `#D8D2C4` | |

### Màu theo hệ, phe

| Phe / hệ | Màu chính | Màu phụ | Kim loại / điểm nhấn |
|---|---|---|---|
| **Mãnh Tướng** | Đỏ son `#B8322A` | Nâu giáp `#6B3A22` | Đồng `#C9873A` |
| **Quân Sư** | Trắng ngà `#EFE8D8` | Xanh lam `#3A6EA5` | Vàng phù `#E8C547` |
| **Thần Xạ** | Xanh lục `#3E8E4E` | Da thuộc `#8A5A34` | Gỗ cung `#A0703A` |
| Nhà Hán (Lưu Bị, NPC thành) | Ngọc bích `#2E8B57` | Xanh đậm `#1F4E5F` | Vàng `#D4A537` |
| **Khăn Vàng** | Vàng đất `#E0B23A` | Nâu đất `#7A5230` | Vải thô `#B9A27E` |
| Sơn Tặc | Xám tro `#6E6A62` | Nâu bẩn `#5A4632` | Khăn bịt đỏ đục `#8E3B32` |
| Boss Trình Viễn Chí | Vàng đất `#E0B23A` | Giáp đồng thau `#A87B2E` | Áo choàng `#C9962A`, mắt đỏ `#E5352B` |

### Thú

| Con | Hex |
|---|---|
| Thỏ | `#B98A5E` (bụng `#EAD7BD`) |
| Sói | `#7F8287` (bụng `#C7C3BA`), mắt `#F2C230` |
| Ngựa Nâu | `#8A5A34` |
| Ngựa Ô | `#2B2A30` (ánh xanh `#4A5A78`) |
| Xích Thố | `#C2321F`, bờm lửa `#FF8A2A` → `#FFD34D` |

### Môi trường

| Tên | Hex | Tên | Hex |
|---|---|---|---|
| Cỏ | `#7DB35A` / `#6AA04B` / `#8FC266` | Đường đất | `#C9A66B` |
| Lát đá trong thành | `#B7AFA0` | Nước | `#4FA3C7` (sóng `#8FD0E6`) |
| Rừng (nền tối) | `#5E8F45` | Hoa đào | `#F4A6B8` |
| Đồi đá | `#A89A7E` | Mỏ, vách núi | `#8C8579` |
| Trại Khăn Vàng | `#C8A866` (đất khô) | Mái ngói | `#4F6B7A` |
| Tường gỗ | `#8A5A34` | Tường đất | `#D8C3A0` |

### Kim loại vũ khí (thép)

| Tên | Hex |
|---|---|
| Thép — nền | `#9AA3AD` |
| Thép — tối | `#5E6670` |
| Thép — sáng | `#DCE3EA` |

### Hiệu ứng kỹ năng (theo nguyên tố)

| Nguyên tố | Lõi sáng | Màu chính | Viền tối dần |
|---|---|---|---|
| Lửa (Hỏa Kế) | `#FFF1B0` | `#FF7A2A` | `#B8321A` |
| Sét (Lôi Kích) | `#FFFFFF` | `#8FD3FF` | `#3A6EA5` |
| Hồi máu | `#F0FFE0` | `#7EE07E` | `#2E8B57` |
| Buff vàng (Thiết Bích, lên cấp) | `#FFF6C8` | `#FFD34D` | `#C9873A` |
| Tên, gió (Thần Xạ) | `#E8FFFF` | `#6FE3FF` | `#2A8FA8` |
| Trận pháp (Bát Trận Đồ) | `#F4E6FF` | `#B36BFF` | `#5A2E8F` |
| Chém, va chạm vật lý | `#FFFFFF` | `#FFE2B0` | `#C9873A` |
| Độc (đạn / đám độc / trúng độc của quái) | `#F0FFE0` | `#7EE07E` | `#5A2E8F` (tím) |
| Đất (boss đập đất) | `#F3DFA8` | `#C9A35A` | `#6B4A22` |

### Độ hiếm vật phẩm (viền icon và tên item)

Thường `#E8E4D8` · Tốt `#5FC95F` · Hiếm `#4AA3FF` · Sử thi `#B36BFF` · Huyền thoại `#FF9A2E`

### Giao diện (UI)

| Tên | Hex | Tên | Hex |
|---|---|---|---|
| Gỗ khung | `#5A3A22` | Gỗ sáng | `#8A5A34` |
| Giấy cổ | `#EAD9B5` | Mực chữ | `#2A1A12` |
| Viền vàng | `#D4A537` | Nền tối (bảng) | `#1E1612` (90% opacity) |
| Thanh máu | `#D9433A` | Thanh nội lực | `#3A7FD9` |
| Thanh kinh nghiệm | `#E8C547` | Nút khóa | `#6E6A62` |

## 7. Animation

- Chuyển động có đà, kiểu hoạt hình (squash & stretch nhẹ). Đòn đánh co về trước khi tung ra (anticipation).
- **Frame trúng đòn** (frame 4 của attack) phải là tư thế duỗi mạnh nhất.
- idle: chỉ nhấp nhô 2–3 px và tóc hoặc áo lay nhẹ, không đổi tư thế.
- walk: bước chân rõ, thân nhún 3–4 px.
- Giữa các frame không được thay đổi độ dày viền, màu hay kích thước nhân vật.
- Ba hướng (xuống / lên / sang phải) phải khớp số frame và thời điểm ra đòn.

## 8. Font chữ (UI, logo)

- Chữ trong game: **Be Vietnam Pro** (Google Fonts, hỗ trợ đủ tiếng Việt).
- Tiêu đề và tên bảng: **Noto Serif** Bold, màu `#2A1A12` trên nền giấy, hoặc `#FFD34D` viền `#2A1A12` trên nền tối.
- Logo "Anh Hùng Tam Quốc": thư pháp vẽ tay, chữ vàng `#FFD34D`, viền đỏ son `#B8322A`, viền ngoài `#2A1A12`.

## 9. Nếu dùng AI tạo ảnh

Luôn bắt đầu prompt bằng **đoạn style cố định** bên dưới. Luôn dùng **ảnh chuẩn (mục 1) làm ảnh tham chiếu**
(image reference / style reference). Giữ nguyên model, seed và mức style weight giữa các lần tạo ảnh.

**Đoạn style cố định (tiếng Anh, dán vào đầu prompt):**
```
2D hand-drawn chibi game sprite, Three Kingdoms ancient China (Han dynasty 184 AD),
2.5 heads tall proportions, thick dark brown outline (#2A1A12), cel shading with 2 tones and small highlights,
light from top-left, warm saturated colors, 3/4 top-down view, full body, centered,
transparent background, no ground shadow, no text, clean game asset, consistent with reference image
```

**Negative prompt:**
```
pixel art, 3D render, realistic, photo, anime screencap, gradient background, ground shadow, text, watermark,
blurry, extra limbs, cropped, multiple characters, Japanese armor, samurai, katana, modern clothes
```

**Mẫu prompt cho từng đối tượng:**
- *Mãnh Tướng:* `... warrior in dark red lamellar armor (#B8322A) with bronze trim (#C9873A), red headband, holding a long guandao glaive, sturdy build, facing down/front`
- *Lính Khăn Vàng:* `... peasant rebel soldier with yellow headscarf (#E0B23A), brown rough tunic (#7A5230), bamboo spear, thin, angry face`
- *Trình Viễn Chí:* `... huge Yellow Turban general boss, bronze-brass armor (#A87B2E), ochre cape, giant mace, red glowing eyes, very wide shoulders`

**Lưu ý khi làm animation bằng AI:**
- AI thường cho mỗi frame một kiểu khác nhau. Chỉ dùng AI để tạo **frame chính** (key pose).
- Các frame trung gian phải vẽ tay hoặc tách bộ phận rồi chuyển động bằng Spine hoặc DragonBones.
- Sau đó **tô lại màu theo đúng bảng màu ở mục 6** (dùng bảng màu cố định hoặc lệnh *index color*). Nếu không, màu sẽ lệch dần qua từng frame.

## 10. Checklist trước khi giao mỗi hình

- [ ] Đặt cạnh ảnh chuẩn: viền, bóng, độ đậm màu giống nhau
- [ ] Màu nằm trong bảng màu (kiểm tra bằng eyedropper ở 3 vị trí bất kỳ)
- [ ] Nguồn sáng từ trên-trái
- [ ] Chiều cao đúng mục 3; pivot ở giữa chân, cách đáy 8 px
- [ ] Nền trong suốt sạch, không có viền lem
- [ ] Không vẽ bóng dưới chân
- [ ] Đủ số hàng và số frame theo `YEU_CAU_SPRITE.md`; 3 hướng khớp nhau
- [ ] Tên file đúng quy ước
- [ ] Xem thử ở 50% kích thước (giống trên điện thoại): vẫn nhận ra nhân vật và đọc được hành động
