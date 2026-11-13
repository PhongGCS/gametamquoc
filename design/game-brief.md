# Game Brief: Anh Hùng Tam Quốc

**One-sentence pitch:** MMO 2D góc nhìn 3/4, nhập vai một võ tướng thời Tam Quốc (184–280). Người chơi đánh quái, làm nhiệm vụ Sử Ký theo Diễn nghĩa, lên tới cấp 300 và tự phối trang bị hiện rõ trên người.

## Core loop
- Nhận nhiệm vụ Sử Ký → đánh quái hoặc boss → nhận đồ và kinh nghiệm.
- Mặc đồ mới thì nhân vật đổi hình ngay, chỉ số mạnh lên → mở map hoặc chương mới.

## Player goal & fail state — what "working" looks like
- Mục tiêu: đi hết Sử Ký 184–280 với một nhân vật mang dáng riêng (giới tính, kiểu tóc, bộ đồ tự phối).
- Thua: chết thì về thành; một buổi chơi trọn vẹn khi lên cấp hoặc có món đồ mới hiện lên người.

## MVP — what must exist to be the game
- 3 hệ (Mãnh Tướng `chien`, Quân Sư `muu`, Thần Xạ `cung`) × 2 giới.
- Trang bị v2 (`design/gdd/gear-v2.md`): mỗi món một lớp hình, 30 bậc hình, 8 kiểu tóc mỗi giới.
- Map, quest Sử Ký, auto battle (đã có).

## Out of scope — not building this
- Trang phục thời trang trả phí (skin) tách khỏi đồ chỉ số.
- Nhuộm màu từng món đồ.
- Thêm hướng nhìn ngoài 3 hướng hiện có (`down`, `side`, `up`).

## Build order
1. Thân gốc v2 (đầu trọc, mặc đồ lót mộc) + 16 kiểu tóc.
2. Vertical slice: `chien` × 2 giới × bậc 1, 50, 100, đủ mọi ô.
3. Ghép lớp ở client và giao thức `ent.gear`.
4. Sinh hình 30 bậc cho cả 3 hệ.

---
**Who it's for / what they feel:** người chơi MMO Việt mê Tam Quốc, muốn thấy tướng của mình "lột xác" qua từng chặng 10 cấp.

**Art & audio direction:** 2D chibi vẽ tay, cel-shade 2 tông, viền nâu đậm, màu ấm như tranh cổ, nhìn 3/4 từ trên xuống, sáng từ trên-trái. Toàn bộ quy định nằm ở `docs/STYLE_GUIDE.md`. Ảnh sinh bằng ChatGPT Image 2, gộp lưới.

**Reference game:** Võ Lâm Truyền Kỳ — giữ phần đồ hiện trên người theo từng món và cảm giác lên đồ; bỏ qua hệ phái và bang hội.
