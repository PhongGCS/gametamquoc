# Giáp P3 Thiết Giáp + P4 Tinh Cương — Quân Sư nam / nữ (nhánh P34-muu)

Ngày 2026-11-06. Theo `KE_HOACH_TRANG_BI.md` §2.1, `art/gear/BRIEF_DOT1.md`, quy trình M0 (`art/gear/notes.md`) + B-muu / D-muu_nu.
**Credit theo sổ (key 2, `K2:P34-muu`): 114 / 135.** Không ảnh nào phải làm lại.
- Phác nano-banana hướng down cho bản nam: P3 3 + P4 3 = 6.
- Pro bản nam: P3 ×3 + P4 ×3 = 54. Tham chiếu: ref1 = ảnh rig gốc đúng hướng, ref2 = bản phác.
- Pro bản nữ: P3 ×3 + P4 ×3 = 54. Không phác; ref1 = ảnh rig gốc nữ đúng hướng, ref2 = ảnh pro down của bản nam cùng phẩm.

## Giao (bản 1x đã chép vào `client/assets/sprites/`, 36 file)

| File | Nội dung |
|---|---|
| `hero_muu_{nam,nu}_p{3,4}_{down,side,up}.png` | Sheet giáp, lưới 768×1152 như hero cũ, pivot (64,119). Đầu chỉ còn mặt, không vũ khí. |
| `helm_muu_p{3,4}_{dir}.png` | Lớp mũ bản nam. |
| `helm_muu_p{3,4}_nu_{dir}.png` | Lớp mũ bản nữ, gồm cả búi tóc lộ ra. |
| `hero_muu_{nam,nu}_p{3,4}_fg_{dir}.png` | Lớp fg: bộ phận đè lên vũ khí. Dùng chung cho quạt và trượng. |

- Lớp tóc khi không đội mũ dùng lại `hair_muu_nam_*` / `hair_muu_nu_*` đã có, không xuất lại.
- Mục `sprites.json` (36 mục) nằm trong `sprites_entries.json`, để luồng chính gộp.

**Ảnh duyệt:**
- `nam/preview_p{3,4}_muu_nam.png`, `nu/preview_p{3,4}_muu_nu.png`: cầm quạt cùng phẩm của nhánh A.
- `*/preview_overlay_p{3,4}.png`: chồng viền sheet cũ lên sheet mới.
- `*/preview/*.gif`.

## Thiết kế
- **P3 Thiết Giáp nhẹ:**
  - áo giáp vảy thép ngắn (ngực + lưng) mặc ngoài áo dài nho sinh trắng, có miếng vai sắt tròn;
  - viền lam (#3A6EA5) rộng ở cổ, tay áo, gấu áo và mép giáp; đai lam khoá đồng;
  - mũ trụ sắt thấp, vành đồng, tua lam.
- **P4 Tinh Cương:**
  - giáp lá thép bóng viền đồng, đinh đồng, vai thép viền đồng;
  - đai lụa lam khoá đồng; giày mũi đồng;
  - mũ thép bóng có vành đồng và chóp đồng phía trước.
- Bản nữ giữ mặt, tóc và búi tóc của rig gốc. Búi tóc lộ ra trên hoặc sau mũ ở hướng side / up.
- Prompt: `source/prompts/`. Raw và task id: `source/raw/`.

## Cách làm (`nam/` copy từ `B/muu`, `nu/` copy từ `D/muu_nu`; phẩm truyền qua biến môi trường `TIER`)
1. **`prep.py`:** căn khung. IoU thân nam 0,98–0,99, nữ 0,93–0,96.
2. **`nu/tools/fixfeet.py` (mới):** ảnh pro nữ vẽ chân dài hơn rig gốc, đáy giày thấp hơn 11–56 px ở ảnh 896×1200. Bước này nén dọc đoạn chân 160 px cuối cho đáy giày trùng gốc chân cũ. Thân và đầu không đổi. Hướng side không cần.
3. **`split.py`:**
   - Chỉnh tông dải thép lạnh (`tone.py` thêm tham số `gamma`): P3 0,45, P4 0,40. Chỉ áp cho điểm có độ sáng dưới 190, để áo dài trắng không bị kéo sang xám.
   - Tăng màu viền lam.
   - Mũ = đa giác `head` trên đường cổ, trừ mặt.
   - Thu mũ quanh giữa đáy mũ: side 92%, up 85%. Phần mũ cũ lộ ra để trống.
   - Hướng up không nhận mặt, vì mái mũ thép sáng từng bị nhận nhầm là lòng trắng mắt.
4. **Spec:** `specs/gear_muu.py` + 7 biến thể mỗi phẩm (face / full / hair / fan / maska / maskb / maskhi).
   - `crop_full: True`; `fig_h` / `feet_y` theo ảnh rig gốc.
   - Biến thể `fan` cầm `weapon_quat_p3` / `weapon_quat_p4` của nhánh A.
5. **`build.sh`:** dựng, render Godot (có giám sát: quá 300 s thì dùng render Python), rồi ghép sheet.
   - 28/28 biến thể render bằng Godot, không lượt nào treo.
6. **`layers.py`, `fg.py`, `preview.py`:** như B-muu / D-muu_nu.

## Kiểm tra (đo bằng máy)
- 0 màu ngoài bảng §6 ở mọi file giao, cả 1x và @2x. Không file giao nào chạm mép ô, không có mảnh rời.
- Đáy idle y = 119 ở mọi bộ và mọi hướng.
- Chiều cao khi đội mũ: down 96 px; side 91–93 px; up 87–91 px (mũ đã thu). Khi để tóc: 96 px.
- IoU Godot/Python thấp nhất 0,9984 – 0,9993.
- Ghép mũ / tóc lại so với bản đầy đủ, ở 1x lệch 114 – 342 px, chỉ ở mép khử răng cưa.
  - Lớn nhất: nữ P4 hướng up @2x lệch 365 / 191 px, cũng ở mép mũ.

## Cần AD xem
- **Chân bản nữ** ở down P3 bị nén 26% (từ 217 xuống 161 px) để giữ pivot. Ở 1x trông vẫn tự nhiên; xem `nu/preview_p3_muu_nu.png`.
- **Hướng side nữ P4:** chóp đồng của mũ và búi tóc nhô lên thành 2 khối phía sau đầu.
- **Hướng up nam P4 và các bản nữ:** tóc đen lộ dưới mũ sau gáy, đúng theo ảnh pro.
- **Quạt ở 1x vẫn nhỏ** (khoảng 29 px), giữ đúng như nhánh A đã ghi.
