# Kế hoạch hệ thống trang bị (cấp 1–180) và asset cho agent Meshy

Mục tiêu:
- Mỗi hệ (Mãnh Tướng `chien`, Quân Sư `muu`, Thần Xạ `cung`) có bộ đồ theo cấp, trải từ cấp 1 tới cấp 180.
- **Mặc đồ nào thì nhân vật ngoài map đổi hình theo đồ đó**: vũ khí, giáp, mũ.
- Đồ hiện tại quá đơn sơ, nên tài liệu này thay hẳn bảng đồ cũ trong `data.rs`.

Tài liệu nguồn: `STYLE_GUIDE.md` (bảng màu §6, kiểm tra §10), `PROMPT_MESHY.md` (G3: chọn model), `KE_HOACH_GD2.md` (vũ khí 2 loại mỗi hệ, `hand_anchor.json`).

> **ĐỢT 1 (làm trước, theo yêu cầu): đồ cấp 10, 20, 30, …, 100.** Phạm vi:
> - Đợt này chỉ cần **4 phẩm P1–P4**: P1 gồm cấp 10, 20; P2 gồm 30, 40, 50; P3 gồm 60, 70, 80; P4 gồm 90, 100.
> - Đồ cấp 1 hiện có giữ làm đồ tân thủ.
> - Bậc 110 cùng P5, P6 để **đợt 2**.
> - Ước tính credit đợt 1: **≈ 1.230** (xem §3).
> - Có **10 ô trang bị**: vũ khí, mũ, giáp, giày, nhẫn, dây chuyền, cùng 4 ô mới là **áo choàng** (hiện trên nhân vật), **bao tay**, **đai lưng**, **ngọc bội**.

---

## 1. Cấu trúc đồ

### 1.1 Bậc theo cấp: 18 bậc, mỗi bậc cách nhau 10 cấp
Cấp mặc được: 1, 10, 20, 30, …, 170. Bậc cuối (cấp 170) dùng tới cấp 180.

### 1.2 Hình dáng: 6 "phẩm", mỗi phẩm gồm 3 bậc
Agent Meshy **chỉ vẽ 6 phẩm**. Ba bậc trong cùng một phẩm dùng chung hình; game tự phân biệt bằng màu viền phát sáng theo độ hiếm (§1.3), không tốn credit.

| Phẩm | Cấp | Chủ đề hình (Hán mạt, không fantasy quá đà) | Bảng màu chủ đạo |
|---|---|---|---|
| P1 Bố Y | 1–29 | vải thô, dây buộc, khăn vấn | nâu đất, be |
| P2 Bì Giáp | 30–59 | giáp da thuộc, đinh đồng | nâu đỏ, đồng |
| P3 Thiết Giáp | 60–89 | giáp vảy sắt, mũ trụ sắt | xám thép, đỏ sẫm |
| P4 Tinh Cương | 90–119 | giáp lá thép bóng, viền đồng | thép sáng, đồng |
| P5 Long Văn | 120–149 | giáp chạm rồng, khoá ngọc | đen tuyền, vàng kim |
| P6 Thiên Tướng | 150–180 | giáp thần tướng, áo choàng, hào quang nhẹ | trắng ngà, vàng, đỏ son |

### 1.3 Độ hiếm trong một phẩm: game tự vẽ, không cần agent Meshy
Ba bậc của phẩm lần lượt là **Thường**, **Hiếm**, **Sử thi**. Màu dùng lại hằng số trong `data.rs`:

| Độ hiếm | Mã màu | Hiển thị |
|---|---|---|
| Thường | `#E8E4D8` | không viền |
| Hiếm | `#4AA3FF` | viền phát sáng xanh |
| Sử thi | `#B36BFF` | viền tím, có hạt sáng |

Riêng **đồ cấp 170 (cuối P6)** là **Huyền thoại**: màu `#FF9A2E`, viền cam, có hiệu ứng lửa nhẹ.

### 1.4 Ô trang bị

| Ô | Hiện trên nhân vật | Ghi chú |
|---|---|---|
| Vũ khí | **Có** | 2 loại mỗi hệ (§1.5) |
| Giáp (áo + tay + quần) | **Có** | khác nhau theo hệ và giới tính |
| Mũ | **Có** | chung nam và nữ (nữ thêm tóc lộ ra, do rig xử lý) |
| Giày | Không, chỉ có icon | hình giày nằm sẵn trong bộ giáp |
| Nhẫn, Dây chuyền | Không, chỉ có icon | thêm ô Dây chuyền mới |
| **Áo choàng** (mới) | **Có** | lớp sau lưng, gắn xương `body`, z thấp nhất; dùng chung 3 hệ và 2 giới, màu theo phẩm; game tự làm tà áo đung đưa khi đi |
| **Bao tay** (mới) | Không, chỉ có icon | hộ uyển; tăng công và chí mạng |
| **Đai lưng** (mới) | Không, chỉ có icon | tăng máu và phòng thủ |
| **Ngọc bội** (mới) | Không, chỉ có icon | ngọc đeo hông kiểu Hán; tăng nội lực và kháng; dùng chung 3 hệ |
| Thú cưỡi | đã có | giữ nguyên |

### 1.5 Vũ khí: 2 loại mỗi hệ (khớp `KE_HOACH_GD2.md`)

| Hệ | Loại A | Loại B |
|---|---|---|
| `chien` | Đao (đao lớn) | Thương (giáo dài) |
| `muu` | Quạt | Trượng |
| `cung` | Cung | Nỏ |

---

## 2. Danh sách asset cho agent Meshy

Mọi ảnh đều tuân `STYLE_GUIDE.md`:
- góc nhìn 3/4 từ trên xuống, nguồn sáng trên-trái;
- viền đậm, ép về bảng màu §6;
- tạo trên **nền magenta `#FF00FF`** rồi xoá nền.

### 2.1 Giáp và mũ trên nhân vật: dùng lại pipeline rig hiện có
Cách làm: **vẽ lại ảnh gốc của hero đang mặc bộ giáp**, giữ **đúng tư thế và khung** của ảnh gốc hiện tại. Dùng ảnh gốc làm tham chiếu, rồi **cắt bộ phận bằng đúng các polygon trong `art/rig/specs/hero_<hệ>_<giới>.py`**. Toàn bộ animation, khớp xương và pivot giữ nguyên, chỉ thay texture.

- Số bộ ảnh: 6 phẩm × 3 hệ × 2 giới × 3 hướng (down / side / up) = **108 ảnh gốc**.
- Mũ vẽ luôn trong ảnh gốc, thuộc phần `head`.
- Để game ghép được "mũ phẩm X với giáp phẩm Y", mỗi phẩm **xuất thêm lớp mũ riêng** (`helmet`, gắn xương `head`, z cao hơn `head`) và **lớp đầu trọc / tóc** không đội mũ.
- Kết quả:
  - Frame giáp: `client/assets/sprites/hero_<hệ>_<giới>_p<1-6>_<hướng>.png`, giữ đúng lưới frame và hàng animation như sheet hero hiện tại.
  - Lớp mũ: `helm_<hệ>_p<1-6>_<hướng>.png`.
- Kiểm tra trước khi giao:
  - Xếp chồng frame mới lên frame cũ: khớp xương, không lệch pivot (8px từ đáy).
  - Chạy lặp thử animation.
  - Đạt §10.

### 2.2 Vũ khí cầm tay: lớp riêng
- 6 phẩm × 6 loại = **36 vũ khí**.
- Vẽ dọc, chuôi xuống dưới, **4 vũ khí trên 1 ảnh** rồi cắt ra để tiết kiệm credit.
- File: `weapon_<loai>_p<1-6>.png`, với `loai` ∈ `dao, thuong, quat, truong, cung, no`.
- Kèm **`hand_anchor.json`**: vị trí và góc bàn tay của từng frame, từng hướng, từng hệ, lấy từ xương `weapon` trong rig, để game gắn đúng mọi vũ khí cùng loại.
- `grip_frac` và `height_frac` của mỗi loại ghi vào cùng file JSON.

### 2.2b Áo choàng: lớp riêng
- 6 phẩm × 3 hướng (down / side / up) = **18 lớp** (đợt 1 gồm P1–P4 nên chỉ cần **12**).
- Dùng chung cho mọi hệ và giới.
- Vẽ đúng khung người hero hiện tại để khớp vai; phần vai bị giáp che.
- File: `cape_p<1-6>_<hướng>.png`. Ghi vào `art/gear/cape_anchor.json` điểm neo ở vai và z (sau `torso`).
- Icon áo choàng cắt từ hướng `down`.

### 2.3 Icon: dùng trong túi đồ, cửa hàng, chợ (64×64)
Mỗi phẩm và mỗi hệ có 6 icon: vũ khí A, vũ khí B, giáp, mũ, giày, nhẫn.
- Chỉ dây chuyền dùng chung cho cả 3 hệ, mỗi phẩm 1 icon.
- Số lượng: 6 phẩm × 3 hệ × 6 + 6 = **114 icon**.
- **Thêm cho 4 ô mới:** bao tay và đai lưng theo hệ, ngọc bội dùng chung, áo choàng cắt từ 2.2b. Mỗi phẩm thêm 3 + 3 + 1 = 7 icon phải tạo, tổng **42 icon**.
  - File: `icon_gloves_<hệ>_p<n>.png`, `icon_belt_<hệ>_p<n>.png`, `icon_jade_p<n>.png`, `icon_cape_p<n>.png`.
- **Icon vũ khí, giáp và mũ cắt thẳng từ ảnh ở 2.1 và 2.2, không tạo ảnh mới.** Chỉ giày, nhẫn và dây chuyền phải tạo, theo **lưới 3×3 trên 1 ảnh** (9 icon/ảnh).
- File: `icon_<slot>_<hệ>_p<1-6>.png`; riêng dây chuyền là `icon_neck_p<1-6>.png`.
- Không vẽ khung độ hiếm vào icon, vì `item_slot.gd` tự vẽ khung.

---

## 3. Ước tính credit
Giá thật đo từ nhật ký: **nano-banana 3 credit/ảnh**, **nano-banana-pro 9 credit/ảnh**. Kích thước ảnh không ảnh hưởng giá.

| Hạng mục | Cách làm | Credit |
|---|---|---|
| Giáp + mũ, 108 ảnh gốc | phác bằng nano-banana (1 lần/bộ), bản cuối bằng pro, có ảnh tham chiếu; dự phòng làm lại 30% | 108 × 9 × 1,3 + 36 × 3 ≈ **1.370** |
| Vũ khí 36 cái (9 ảnh × 4 cái) | pro + phác | 9 × 9 × 1,5 + 9 × 3 ≈ **150** |
| Icon giày / nhẫn / dây chuyền: 42 icon, 5 ảnh lưới 3×3 | nano-banana | 5 × 3 × 2 ≈ **30** |
| **Tổng** | | **≈ 1.550 credit** |

**Đợt 1 (P1–P4, cấp 10–100):**

| Hạng mục | Credit |
|---|---|
| Giáp + mũ: 72 ảnh gốc | 72 × 9 × 1,3 + 24 × 3 ≈ **910** |
| Vũ khí: 24 cái (6 ảnh) | ≈ **100** |
| Icon giày / nhẫn / dây chuyền: 28 icon | ≈ **20** |
| Áo choàng: 12 lớp (P1–P4 × 3 hướng) | 12 × 9 × 1,3 + 12 × 3 ≈ **175** |
| Icon bao tay / đai lưng / ngọc bội: 28 icon | ≈ **25** |
| **Cộng** | **≈ 1.230** |

Hiện còn khoảng **258 credit** (giữ 200 làm dự phòng), nên **phải nạp thêm**. Một tháng gói Studio (4.000–5.500 credit) đủ cho cả hệ đồ và còn dư cho giai đoạn 2.

**Phương án tiết kiệm (~800 credit), nếu cần:** giáp nam và nữ dùng chung, vẽ lớp phủ (mũ, giáp ngực, vai, váy giáp) gắn lên rig thay vì vẽ lại cả người. Đổi lại, khả năng không khớp hình cao hơn và chất lượng thấp hơn.

---

## 4. Thứ tự làm (agent Meshy)

1. **M0 – Thử pipeline (≈ 40 credit, làm được với số dư hiện tại).**
   - Làm P3 Thiết Giáp cho `chien_nam`: 3 hướng, mũ tách lớp, 1 vũ khí `dao_p3`, `hand_anchor.json` cho `chien`.
   - Gửi ảnh xem trước, GIF, và ảnh chồng frame cũ/mới để duyệt khớp xương.
   - **Dừng chờ AD duyệt** rồi mới làm tiếp.
2. **M1 – Vũ khí P1–P4:** 24 vũ khí và `hand_anchor.json` cho cả 3 hệ. Phần này rẻ, và nhìn thấy ngay trên nhân vật.
3. **M2 – Giáp P1, P2:** đủ 3 hệ × 2 giới. Đây là đồ người chơi mới thấy nhiều nhất.
4. **M3 – Giáp P3, P4.**
5. **M4 – Áo choàng P1–P4:** 12 lớp, kèm `cape_anchor.json`.
6. **M5 – Icon còn lại của P1–P4:** giày, nhẫn, dây chuyền, bao tay, đai lưng, ngọc bội.
7. *(Đợt 2, sau này)* P5, P6, bao gồm vũ khí, giáp, mũ, áo choàng và icon.

Sau mỗi mốc:
- chỉ chép **ảnh 1x** vào `client/assets/sprites/` và cập nhật `sprites.json`;
- ghi `art/gear/notes.md`;
- đánh dấu `docs/CHECKLIST.md` mục **M. Trang bị** (`[x]` khi đã chép vào client và đạt §10).

Không commit ảnh nặng (`work/`, `raw/`, `@2x`).

## 5. Phần lập trình (không thuộc agent Meshy)
- **Server:**
  - Sinh bảng đồ 18 bậc × 3 hệ × 12 loại (vũ khí A/B, mũ, giáp, giày, nhẫn, dây chuyền, áo choàng, bao tay, đai lưng, ngọc bội) bằng công thức chỉ số theo cấp.
  - `EQUIP_SLOTS` thêm `neck, cape, gloves, belt, jade`.
  - Giữ ID đồ cũ (đổi tên hiển thị nếu cần).
  - Rơi đồ theo map/cấp quái; thợ rèn ghép lên bậc.
- **Snapshot entity:** thêm `gear: {w: "<loai>_p<n>", a: <p>, h: <p>, c: <p áo choàng>, r: <độ hiếm>}` để mọi người chơi nhìn thấy đồ của nhau.
- **Client:**
  - Chọn sheet `hero_<hệ>_<giới>_p<a>` theo phẩm giáp, chồng lớp mũ `helm_*`.
  - Gắn vũ khí theo `hand_anchor.json`.
  - Vẽ viền phát sáng theo độ hiếm.
  - Khi chưa có ảnh của một phẩm thì dùng tạm ảnh hero hiện tại, để code làm song song với art.
