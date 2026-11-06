# Skill v4: Mãnh Tướng bỏ rồng, đổi sang chém lửa (2026-11-06)

Người dùng: rồng khó chuyển động mượt, nên bỏ toàn bộ rồng của hệ Mãnh Tướng và đổi theo ảnh mẫu `art/vfx2/ref_chem.png`. Mọi luật của `art/vfx2/BRIEF.md` + `BRIEF_V3.md` vẫn giữ: blend thường, lớp trên nhân vật, alpha thật, soát tím, sao lưu file ghi đè vào `old/`, không sửa code/docs/sprites.json, không commit.

**Phong cách:** vệt chém lửa lưỡi liềm nhiều lớp như ảnh mẫu:
- lõi trắng-vàng `#FFF1B0`, thân cam `#FF7A2A`, mép đỏ `#B8321A`;
- tia lửa và tàn lửa văng ra, đuôi vệt tan thành tia.

**Chuyển động:** ƯU TIÊN MƯỢT. Vệt chém nên dựng bằng script, có thể dùng ảnh Meshy làm texture lửa rồi uốn theo cung. 16 fps, nhiều frame.

| Mã | Tên mới | File | Client vẽ | Nội dung |
|---|---|---|---|---|
| c_1 | Cuồng Phong Trảm | `fx_hoanh_tao` (GHI ĐÈ) | chân người dùng, không xoay, bán kính trúng 120 | 2 vòng chém lửa xoáy quanh người (như ô "Cuồng Phong Trảm"): vệt lưỡi liềm quét tròn 2 vòng nhanh dần, mép vòng ~120, dưới chân vòng lửa mờ, tia lửa văng ra ngoài. Ô 384×384, ~12 frame. |
| c_2 | Trảm Kích | `fx_tram_kich_bay` (đạn) | bay thẳng (arc 0) từ ngực người dùng tới mục tiêu, xoay theo hướng, vẽ hướng PHẢI | Đao khí lửa hình lưỡi liềm dựng đứng, lồi về phía trước (phải), cao ~150 px. Lửa chảy về sau, tia lửa rơi. Lặp 6 frame. Ô 256×192, mép trước của lưỡi liềm ở x≈170 (client lùi `lead`, ghi rõ trong notes). |
| c_2 | | `fx_tram_kich_no` (nổ) | tâm ô = chân mục tiêu | Vệt chém chéo chữ X lửa lóe lên ngang thân quái (y≈−48 so với chân), tia lửa và tàn lửa bắn, vòng sóng nhỏ dưới chân. Ô 256×256, ~10 frame. |
| c_2 | | `fx_tram_kich_tu` (vung đao, tùy chọn) | thân người dùng, không xoay | Chớp lửa vung đao ngắn ~0,12 s (client chờ 0,12 s rồi mới phóng). Ô 192×192, 4 frame. |
| c_3 | Chiến Thần Giáng Lâm | `fx_thiet_bich` (GHI ĐÈ) | thân người dùng, bám người, LẶP (game giữ 1,2 s, mờ dần cuối) | Hào quang vàng-lửa bùng quanh người như ô "Chiến Thần Giáng Lâm": cột sáng và tia lửa vàng phóng lên từ chân, vòng sáng dưới chân, mảnh sáng bay lên. Không có rồng. Ô 256×256, ~12 frame lặp liền. |

Icon:
- vẽ lại `skill_c_1` (đao xoáy lửa), `skill_c_2` (vệt chém lưỡi liềm lửa), `skill_c_3` (người/đao trong hào quang vàng);
- đĩa lửa như bộ icon v2 (`art/vfx2/icon/make_v2.py`, xem `art/vfx2/icon/preview.png`), 96×96;
- sao lưu cũ vào `art/vfx2/chien_v4/old/`.

Ngân sách 25 (`skill_v4-chien`), ưu tiên script, 0 credit nếu được.

Giao:
- Thư mục `art/vfx2/chien_v4/`, có `sprites_entries.json` (mọi fx).
- Preview GIF mô phỏng đúng client: c_2 bay 260 px tới quái rồi nổ.
- `STATUS.md` dòng cuối `XONG`.
