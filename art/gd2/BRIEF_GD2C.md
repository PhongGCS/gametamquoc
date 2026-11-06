# GĐ2 — Hình ảnh đợt C (vùng 6 + vùng 7) — luật chung cho agent, 2026-11-06

**Mọi luật của `art/gd2/BRIEF_GD2A.md` và `art/gd2/BRIEF_GD2B.md` vẫn giữ.** Đọc cả hai trước. Ba thay đổi:
- **Nguồn:** `docs/KICH_BAN_NHIEM_VU.md`, mục "Vùng 6 — Kinh Châu, Xích Bích" (cấp 120–150) và "Vùng 7 — Ích Châu, Hán Trung" (cấp 150–180).
- **Thứ tự vùng:**
  - Nhánh được giao vùng 6 chỉ làm vùng 6, xong ghi `V6 XONG` rồi dừng.
  - Vùng 7 giao sau, ghi `V7 XONG`.
- **Kiểm màu tím Độc (BẮT BUỘC):**
  - STYLE_GUIDE §6 nay có tím #5A2E8F (hàng "Độc"). Bước ép bảng màu có thể đẩy đỏ sẫm / nâu đỏ (áo choàng, cờ, giáp sơn đỏ) sang tím này. Đợt B, áo choàng Viên Thiệu đã dính 894 px.
  - Sau khi ép, đếm px #5A2E8F trên mọi sprite KHÔNG phải fx độc / phép.
  - Có thì đổi về đỏ/nâu sẫm gần nhất (vd #6B3A22 hoặc #8E3B32), hoặc loại tím khỏi bảng ép cho sprite đó.
  - Ghi số px trước/sau vào STATUS.
  - Ngoại lệ: áo choàng tím Ngụy của boss Hán Trung là tím CÓ CHỦ ĐÍCH.

## Học từ đợt B (dùng lại tool, đọc notes.md trước khi làm)
- **Quái người H:** `art/gd2/quai_v5/`, có `specs/h_auto.py`, `tools/build.sh`, `tools/deliver.sh`. Năng suất của nhánh này: 9 nano + 10 pro cho 6 quái, không vẽ lại lần nào.
- **Thú:**
  - Q2: `art/gd2/quai_v4/` (cá sấu), `art/gd2/quai_v5/` (`tools/recolor_bear.py`).
  - Rắn S: `art/gd2/ran_S/` (rig S).
- **Tinh anh + kỵ binh HR:** `art/gd2/quai_v5b/`, `art/gd2/quai_v4b/` (`tools/hr_compose.py` làm ngựa lộ rõ ở down/up).
- **Boss:** `art/gd2/boss_b/` (Viên Thiệu: 3 pro, lấy ảnh NPC làm ref để khớp thiết kế; `tools/fix_purple.py`).
- **NPC:** `art/gd2/npc_b/` (3 nano/vùng, cầm đồ ở tay bên trái màn hình, không lật ảnh).
- **Map:** `art/gd2/map_v4/`, `art/gd2/map_v5/`, `art/gd2/map_v5b/` (bộ tường skin = tường GĐ1 đổi màu, ghép như `guangzong`; lửa/khói `_anim` có viền tối).
- **Icon/fx:** `art/gd2/icon_vfx_b/` (script, 0 credit).
- **AD hay chê:** prop bị isometric / góc chéo (vẽ lại cho nhìn thẳng top-down 3/4), lửa thiếu viền tối, NPC bị lật gương, ngựa bị người che ở down/up.
