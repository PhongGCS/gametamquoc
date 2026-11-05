# Giáp P1 Bố Y — Quân Sư nữ (`muu_nu`), nhánh D-muu_nu (quỹ D)

Ngày 2026-11-06. Theo `KE_HOACH_TRANG_BI.md` §2.1, quy trình như nhánh B-muu (`art/gear/B/muu/notes.md`).
**Credit theo sổ** (`art/gear/credit_ledger.md`): **27/27**, gồm 3 ảnh nano-banana-pro.
- Không phác nano: tham chiếu thiết kế lấy ảnh pro giáp nam P1 của B-muu.
- Không làm lại ảnh nào.

## Giao (bản 1x đã chép vào `client/assets/sprites/`)

| File | Nội dung |
|---|---|
| `hero_muu_nu_p1_{down,side,up}.png` | Sheet giáp, cùng lưới hero cũ: 768×1152, pivot (64,119). Đầu chỉ có mặt, không vũ khí. |
| `helm_muu_p1_nu_{dir}.png` | Lớp khăn lam P1 **bản nữ**, gồm cả tóc + búi lộ dưới khăn. |
| `hair_muu_nu_{dir}.png` | Lớp đầu gốc không mũ: búi cao + trâm ngọc. |
| `hero_muu_nu_p1_fg_{dir}.png` | Lớp fg: bộ phận đè lên vũ khí, dùng chung cho quạt và trượng. |

**Thứ tự vẽ** giống M0. Mục cho `sprites.json` nằm trong `sprites_entries.json`, để luồng chính gộp.

**Tên lớp khăn nữ:** `helm_<hệ>_p<n>_nu`, vì khăn ôm búi / tóc nữ, không dùng chung với bản nam được. Đề nghị client:
1. ưu tiên `helm_<hệ>_p<n>_nu` khi nhân vật là nữ;
2. không có thì dùng `helm_<hệ>_p<n>`.

## Cách làm
- **Ảnh pro**, prompt trong `source/prompts/muu_nu_p1_*.txt`:
  - ref1 = ảnh rig gốc nữ đúng hướng;
  - ref2 = `gear/B/muu/source/raw/muu_nam_p1_down_v1.png`.
  - Giữ mặt, tóc quanh mặt, búi cao; bỏ trâm ngọc; khăn lam quấn quanh búi.
- **Công cụ / spec** copy từ B-muu, đổi sang `hero_muu_nu`:
  - `tools/prep.py`: căn khung. Tỉ lệ 1,00, dời ≤ 1 px; IoU thân 0,951 / 0,927 / 0,989 (vạt / tay áo khác dáng áo cũ).
  - `tools/split.py`: thêm vùng đuôi khăn hướng down (`TAILS["down"]`, 2 đuôi bên má).
    - Hướng up chỉ nhận nét tối sát gáy (≤ 10 px) để không ăn mất dải viền lam cổ áo.
- **Biến thể xem trước `fan`** cầm `weapon_quat_p1` của nhánh A (height_frac 0,30, grip_frac 0,88).
- **Render:** `face` / `full` / `hair` / `fan` bằng Godot 4.7.2 (IoU Godot/Python ≥ 0,998).
  - **Lượt Godot của `maska` bị treo.** Nguyên nhân: thiếu ảnh `work/rgba/weapon_mask_{a,b}.png`, sau đó copy từ B-muu.
  - Ba biến thể **`maska`, `maskb`, `maskhi` dùng render Python** (`godot/frames_py`). `tools/fg.py` tự lấy `frames_py` khi không có frame Godot.
  - Các biến thể khác cho thấy render Python khớp Godot (IoU ≥ 0,998), nên lớp fg tin được.

## Kiểm tra (đo bằng máy)
- 0 màu ngoài bảng §6 cho mọi file giao, cả 1x và @2x. Không file giao nào chạm mép ô.
  - Chỉ bản mask / xem trước chạm mép ở side/die#5.
- Đáy idle y = 119 ở 3 hướng, cao 96 px.
- Ghép lại lệch ở 1x (mép khử răng cưa, khăn / tóc): down 166 / 154 px, side 206 / 454 px, up 135 / 160 px.
- **So với sheet cũ** (phần thân y ≥ 70):
  - IoU 0,80–0,99, lệch tâm ≤ 2,2 px; riêng side/attack#4 0,80 / 5,4 px.
  - Phần lệch là **quạt**: sheet cũ cầm quạt lông lớn, bản mới cầm quạt P1 nhỏ; sheet cũ còn có bùa vàng ở hông.
  - Ảnh chồng `preview_overlay_p1.png` cho thấy thân, đầu, chân bám đúng viền cũ.

Ảnh duyệt: `preview_p1_muu_nu.png`, `preview_overlay_p1.png`, `preview/*.gif` (30 file).

## Cần AD xem
- **Hướng down:** khăn quấn thành dải ngang trán, búi đen lộ phía trên (AI vẽ vậy), vẫn đọc ra khăn lam.
- **Áo P1 nâu be kém nổi** trên cỏ hơn áo trắng cũ, như bản nam.
- **Lớp tóc gốc còn trâm ngọc xanh:** trạng thái không mũ giữ nguyên hero gốc.
