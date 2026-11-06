# Bộ skill v3: làm lại 2 chiêu theo góp ý người dùng (2026-11-06)

Mọi luật của `art/vfx2/BRIEF.md` vẫn giữ: credit qua gen.py, sao lưu bản cũ, preview, soát tím, không sửa code/docs/sprites.json, không commit. Ba điểm khác:
- **Blend:** client đã đổi, mọi fx hero vẽ **blend thường** ở lớp TRÊN nhân vật. Ảnh cần alpha thật và có hình khối rõ, không cần nền đen.
- **Cách client chạy chuỗi chiêu (đã code sẵn trong `fx.gd` → `FX_CHAIN`):**
  1. Ảnh tụ lực (nếu có) phát tại thân người dùng.
  2. Sau `charge_t` giây, ảnh đạn bay từ ngực người dùng tới mục tiêu.
     - Đường bay vòng cung lên cao `arc` px rồi bổ xuống.
     - Ảnh tự xoay theo hướng bay; vẽ hướng PHẢI (+x).
     - Lặp frame liên tục. Có 2 bóng mờ phía sau, nên không cần tự vẽ vệt mờ dài.
     - Lúc mới bay ra, ảnh phóng từ 0,6 → 1 trong 15% đầu.
  3. Chạm đích thì phát ảnh nổ, tâm ô = CHÂN mục tiêu.
- **Kích thước tham chiếu:** hero cao ~100 px. Khoảng cách bay 150–320 px.

## Nhánh chien — c_2 Hỏa Long Xuất Hải
Đổi từ lướt tới thành chiêu ĐÁNH XA.

Người dùng chê bản cũ: "rồng ốm ốm không uy lực". Rồng mới phải TO, MẬP, dữ:
- đầu lớn há miệng, bờm lửa dày;
- thân dày bằng khoảng nửa chiều cao đầu, vảy rõ;
- móng vuốt;
- đuôi lửa.
Xem `art/vfx2/ref_hoa_long.png` (ô "Hỏa Long Xuất Hải").

| File | Ô | Frame / fps | Nội dung |
|---|---|---|---|
| `fx_hoa_long_bay` (đạn) | 512×224 | 8 / 16, lặp | Rồng lửa bay sang phải. **Mõm rồng chạm khoảng x≈330–360** (tâm ô 256 nằm ở cổ), thân/đuôi về bên trái. Thân uốn sóng mượt qua 8 frame: sóng chạy từ đầu về đuôi, bờm và lửa lay động, tàn lửa rơi ra. Lặp liền. |
| `fx_hoa_long_no` (nổ) | 448×448 | 12 / 16 | Rồng bổ xuống: chớp sáng → cột lửa + nổ tròn → đất nứt đỏ, đá vụn bắn → lửa tàn, khói. Vòng ảnh hưởng ~90 px. Rồng có thể tan thành lửa ở frame 0–2. |
| `fx_hoa_long_tu` (tụ lực, tùy chọn) | 192×192 | 6 / 16 | Vòng lửa và ấn lửa xoáy ở tay/ngực người dùng (thân, neo chân+(0,−48)). Client chờ 0,2 s rồi mới phóng rồng. |

Ngân sách 40 (`skill_v3-chien`). Bản cũ `fx_dot_kich` giữ nguyên, không dùng nữa.

## Nhánh cung — k_4 Thiên Tiễn Giáng Thế
Người dùng chê: "nhìn ít có animation quá chán". Cần nhiều chuyển động, nhiều pha:

| File | Ô | Frame / fps | Nội dung |
|---|---|---|---|
| `fx_thien_tien_tu` (tụ lực) | 256×256 | 8 / 16 (0,5 s) | Tại thân người dùng (neo chân+(0,−48)): ánh lục-vàng hút vào tâm, vòng phù văn xoay dưới chân, tia sáng tỏa, lá xoáy. Client phóng tên ở 0,35 s. |
| `fx_xuyen_van` (đạn, LÀM LẠI) | 384×176 | 8 / 16, lặp | Mũi tên lớn vàng-lục. Mũi tên ở khoảng x≈250–300. Năng lượng xoắn quanh thân tên chuyển động thật, vệt sao chổi lóe, tia sáng nhấp nháy. Lặp liền. Đạn bay thẳng (arc 0). |
| `fx_thien_tien_no` (nổ) | 448×640 | 16 / 16 (1,0 s) | Tâm ô = chân mục tiêu (y=320), nửa trên dành cho tên từ trời rơi. Diễn biến: (1) mũi tên lớn cắm xuống, chớp sáng + sóng xung kích tròn trên đất; (2) cột sáng lục-vàng từ trời, vòng phù văn bừng; (3) MƯA 15–25 mũi tên ánh sáng từ trên trời giáng xuống quanh bán kính ~100, mỗi mũi chạm đất lóe vàng; (4) tên tan thành hạt sáng bay lên, mờ dần. |

Ngân sách 30 (`skill_v3-cung`).

## Giao (chung)
- Thư mục: `art/vfx2/<chien|cung>_v3/`.
- `sprites_entries.json` mỗi file `{"cell":[w,h],"frames":n,"fps":f}`.
- Chép 1x vào `client/assets/sprites/`. Bản cũ (nếu ghi đè) sao lưu vào `old/`.
- Preview GIF mô phỏng đúng chuỗi trên: tụ lực → bay vòng cung từ hero tới quái cách 260 px → nổ; blend thường trên `terrain_grass`. Tự xem rồi sửa 1 lượt.
- `STATUS.md` dòng cuối `XONG`.
