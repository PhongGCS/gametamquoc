# Nhánh A — Vũ khí M1 (P1–P4) + hand_anchor muu / cung

Ngày: 2026-11-05 · Theo `docs/KE_HOACH_TRANG_BI.md` §1.5, §2.2 · STYLE_GUIDE §6/§10.
**Credit theo sổ `gear/credit_ledger.md`: 24 / 75.**
- 5 bản phác nano-banana (15).
- 1 bản pro cho nỏ (9).
- 5 dòng đầu ghi 0: lỗi đường dẫn của `gen.py`, chưa gọi API (số dư Meshy lúc đó vẫn 222).

## Giao (client/assets/sprites, bản 1x)
24 vũ khí `weapon_<loai>_p<1-4>.png`:
- **6 loại:** đao, thương (chien); quạt, trượng (muu); cung, nỏ (cung).
- **Đao P1, P2, P4** cắt từ ảnh 4 đao của M0. Đao P3 trong client giữ bản M0.
- **Ảnh:** mọi món dọc, đầu lên trên, ô 1x 32×112, điểm cầm `grip_px` ở giữa ô theo chiều ngang.
- **Kèm theo:** mỗi món có `.json` (grip, height_frac, grip_frac) trong `gear/A/sprites/`; bản @2x để trong art.

`hand_anchor_muu.json`, `hand_anchor_cung.json` (gear/A): cùng cấu trúc `classes.<hệ>` như chien, kèm `types` cho cả 6 loại. Luồng chính gộp vào `client/assets/sprites/hand_anchor.json`.

Mục cho `sprites.json`: `gear/A/sprites_entries.json` (23 mục; dao_p3 đã có sẵn).

| Loại | height_frac | grip_frac | Nguồn |
|---|---|---|---|
| dao | 0.95 | 0.74 | rig chien (guandao) |
| thuong | 0.98 | 0.72 | tự chọn: dài ngang đao, cầm 1/4 dưới cán |
| quat | 0.30 | 0.88 | rig muu (FAN_H, FAN_GRIP) |
| truong | 0.90 | 0.62 | tự chọn: cao gần ngang người. Cầm 0,62 để đầu dưới chạm đất khi tay buông; với 0,45 thì trượng thò quá chân. |
| cung | 0.55 | 0.50 | Cỡ theo rig cung (BOW_H). Tay cầm giữa thân ở bộ cung mới (bow_v1 cũ là 0,62). |
| no | 0.50 | 0.58 | Tự chọn: nỏ nửa người, cầm báng dưới lẫy. **`dir_rot` side = 90°**: rig cung cầm cung dựng đứng, nên nỏ phải xoay thêm để cánh nỏ chĩa ra trước. |

`dir_rot`: xoay thêm ảnh vũ khí quanh grip theo hướng, trước khi áp `m`: `m' = m · R(dir_rot)`.

## Cách làm
1. **Prompt:** `gear/A/prompts/weapon_<loai>_p1-p4.txt`, mẫu theo prompt đao M0; 4 món/ảnh, P1→P4 từ trái sang phải.
   - Chủ đề phẩm theo §1.2.
   - P3 dùng sắt + đỏ sẫm, P4 thép sáng / đồng.
   - Quạt giữ lông trắng + buộc lam (màu hệ muu).
   - Tham chiếu: ảnh 4 đao M0, cộng vũ khí gốc của hero cùng loại.
2. **Model:** thương, quạt, trượng, cung giữ bản **nano-banana**: sạch, đúng style, và đồng bộ với bộ đao (cũng là nano), nên không chạy pro. Nỏ bản nano có 4 phẩm quá giống nhau, nên chạy lại bằng **pro** (tham chiếu 2 = bản phác, giữ bố cục).
3. **Cắt ảnh:** `gear/A/tools/weapon_a.py` tách theo thành phần liền khối (nỏ đứng sát nhau vẫn tách được), rồi xuất như `gear/tools/weapon.py`.
4. **Neo tay:** `gear/A/tools/hand_anchor_a.py <hệ> [--check]`.
   - Rigdata dựng từ spec gốc `hero_<hệ>_nam` trong `gear/A/godot` (`RIG_SPECS=gear/A/specs`), không đụng `art/rig/godot`.
   - FK giống `preview_py`. `flip` / `bake_rot` đọc từ part weapon của spec.
5. **Ảnh duyệt:** `gear/A/tools/preview_a.py` → `preview_weapons.png` (hàng = loại, cột = phẩm), `preview_anchor.png` (mỗi hệ: vũ khí A P3 + vũ khí B P4, 3 hướng).

## Kiểm tra
- **§10:** 24 vũ khí × (1x, @2x) có 0 màu ngoài bảng §6, không chạm mép ô.
- **Hình học hand_anchor** (vũ khí gốc của rig đặt theo JSON, so với texture rig đặt bằng FK):

  | Hệ | IoU TB | IoU min | Lệch grip max | Lệch tâm max |
  |---|---|---|---|---|
  | muu | 0,971 | 0,950 | 0,007 px | 0,33 px |
  | cung | 0,912 | 0,824 | 0,007 px | 0,96 px |

  Cung thấp hơn vì cung mảnh: lệch dưới 1 px đã làm IoU tụt.
- **Ghép cả frame** (sheet không vũ khí + vũ khí theo JSON, so với render có vũ khí): IoU vùng vũ khí muu 0,58, cung 0,40.
  - Lý do: chưa có lớp fg. Tay vẽ giữa thân và vũ khí nên chỉ "trước / sau cả sheet" là không đủ.
  - Vị trí khớp bằng mắt (`work/anchor_check_{muu,cung}.png`).
  - Khi có giáp phẩm của muu / cung (nhánh B), cần làm lớp fg như chien (`gear/tools/fg_layer.py`, dùng khung chữ nhật trùm loại vũ khí của hệ).

## Cần AD xem
- **Quạt ở 1x nhỏ** (cao ~29 px), đúng cỡ rig hiện tại (0,30 chiều cao người). Muốn to hơn thì nâng `height_frac`.
- **Nỏ hướng down / up** vẫn dựng đứng như cung, vì không vẽ được nỏ chĩa vào / ra camera. Chỉ hướng side xoay 90°.
- **Nỏ, thương, trượng dùng animation của vũ khí loại A** (rig cung / chien / muu), nên đòn đánh trông như đòn cung / đao / quạt. Muốn có động tác riêng thì cần thêm animation (lập trình / rig).

## Sửa theo AD (2026-11-05)

### Thương P1–P4 (ảnh Meshy mới)
- **Ảnh nguồn:** `raw/weapon_thuong_p1-p4_v2.png`, bản pro do luồng chính tạo bằng key 2, 12 credit. Mỗi mũi là lưỡi lá đối xứng, nhọn thẳng, có tua ở cổ mũi; cán và chuôi giữ như cũ.
- **Cách cắt:** `tools/cut_thuong_v2.py` gọi `split4` / `export` của `weapon_a.py`, cùng height_frac 0,98, grip_frac 0,72, ô 32×112.
- **Đổi màu tua:** tua AI vẽ nâu cam, nay đổi sang dải đỏ §6 (#6A2530 / #8E3B32 / #B8322A / #D9433A) theo độ sáng. Tua là các điểm ấm nằm ngoài dải cán; dải cán đo ở đoạn 70–85% chiều cao. Số điểm đổi màu: P1 3119, P2 7155, P3 6392, P4 7570.
- **grip_px:**
  - chiều dọc không đổi (75,92);
  - chiều ngang lệch dưới 0,2 px: p1 16,01→15,86; p2 15,94→16,02; p3 16,02→16,03; p4 16,14→16,23;
  - đã cập nhật `sprites/weapon_thuong_p*.json` và `sprites_entries.json`. `hand_anchor` không đổi, vì nó chỉ dùng grip_px theo từng ảnh.
- **Bản vẽ thuật toán** (`tools/fix_thuong_quat.py` phần thương) chỉ giữ để so trong `work/algo_thuong/`, không giao.

### Quạt P2–P4 (0 credit)
- **Công cụ:** `tools/fix_thuong_quat.py` phần `fix_fan`, đổi màu theo vùng trên ảnh rgba gốc. Ô và grip không đổi.
  - **P2:** cán và khung gỗ đổi sang đỏ (#5C3024 → #8E3B32 → #B8322A → #D9433A), dây lam giữ nguyên.
  - **P3:** cán đen (#2B2A30 / #4A5A78); thêm viền sắt dải 20 px quanh mép khối lông (#5E6670 → #9AA3AD → #BDC3CA) và nét trong #465054.
  - **P4:** cán đồng (#7E4523 → #A87B2E → #C9873A → #E0B23A), ngọc lam ở chuôi (#2A8FA8 / #4FA3C7 / #8FD3FF), lông ánh lam (#8FD0E6 → #B6E0EF → #E8FFFF).
- Phóng ×4 bản 1x vẫn đọc được: P2 cán đỏ, P3 cán đen viền xám, P4 cán đồng lông lam.

### Ảnh duyệt và kiểm tra
- **Ảnh duyệt:**
  - `preview_fix_thuong_quat.png`: trước / sau, ×4;
  - `preview_weapons.png`: dựng lại.
  - Bản cũ lưu ở `work/before_fix/`.
- **§10:** 0 màu ngoài bảng, không chạm mép ô, cả 1x và @2x.
- **Client:** đã chép đè `weapon_thuong_p1..p4.png` và `weapon_quat_p2..p4.png`.
