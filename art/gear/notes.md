# Trang bị — M0: thử pipeline (P3 Thiết Giáp, Mãnh Tướng nam)

Ngày: 2026-11-05 · Theo `docs/KE_HOACH_TRANG_BI.md` §2, §4 · STYLE_GUIDE §6/§10 · PROMPT_MESHY G3.
**Credit Meshy: tốn 33 (258 → 225)**. Chỉnh sau duyệt (màu, cỡ mũ) và dựng lại ảnh gốc 5 hero: 0 credit, số dư vẫn 225:
- 1 bản phác nano-banana (3);
- 3 bản pro (27);
- 1 ảnh 4 đao nano-banana (3).

## Giao (client/assets/sprites, bản 1x; sprites.json đã thêm mục)

| File | Nội dung |
|---|---|
| `hero_chien_nam_p3_{down,side,up}.png` | Sheet giáp P3, đúng lưới hero cũ (768×1152, 9 hàng × 6, ô 128, pivot giữa chân cách đáy 8 px). **Đầu chỉ còn mặt** (cắt phẳng phía trên), không có vũ khí. |
| `helm_chien_p3_{dir}.png` | Lớp mũ P3, cùng lưới. Vẽ trên sheet giáp. |
| `hair_chien_nam_{dir}.png` | Lớp đầu/tóc không đội mũ (búi tóc + khăn đỏ gốc), cùng lưới. Dùng thay mũ khi không mặc mũ. |
| `hero_chien_nam_p3_fg_{dir}.png` | Lớp "đè vũ khí": tay cầm, vai, đầu ở chỗ chúng nằm TRÊN vũ khí trong rig. Dùng chung cho mọi vũ khí loại dao/thuong. |
| `weapon_dao_p3.png` | Đao P3, dọc, mũi lên, ô 32×112, điểm cầm `grip_px` (15.88, 76.68). |
| `hand_anchor.json` | Hệ `chien`: mỗi hướng / hàng / frame có `x`, `y` (điểm tay trong ô 1x), `m` (ma trận 2×2 đầy đủ, ưu tiên dùng), `rot`/`sx`/`sy` (gần đúng), `visible`, `flip_h` (hướng up), `helm_over_weapon`; `types.dao` = height_frac 0.95, grip_frac 0.74. |

**Thứ tự vẽ mỗi frame (client):**
1. sheet giáp;
2. mũ HOẶC tóc, nếu `helm_over_weapon` là false;
3. vũ khí, đặt theo `m` quanh `grip_px`;
4. lớp fg;
5. mũ HOẶC tóc, nếu `helm_over_weapon` là true.

Khi chưa có ảnh phẩm nào thì dùng sheet hero cũ (đã có vũ khí vẽ sẵn).

Ảnh duyệt:
- `preview_p3_chien_nam.png`: 3 hướng × 6 tư thế, có cột hero cũ, có hàng minh hoạ các lớp.
- `preview_overlay_p3.png`: viền sheet cũ (đỏ) chồng lên sheet mới, kèm vạch y=119 và pivot.
- `work/anchor_check.png`: từng cặp gồm bản chuẩn Godot và bản ghép theo JSON.
- `preview/*.gif`: 27 GIF chạy lặp, cộng 3 GIF `nohelm_*_walk`.

## Quy tắc màu giáp (mọi phẩm, mọi hệ) — AD duyệt 2026-11-05
Ảnh nguồn được chỉnh tông (`tools/tone.py`) TRƯỚC khi tách lớp / rig, để sau khi ép màu §6 ở 1x giáp vẫn nổi
trên nền cỏ ngang giáp đỏ cũ:
- **Chất liệu chính của phẩm:** xếp lại theo độ sáng lên một dải màu §6, nâng tông một nấc (mũ 0,8).
  - P3 thép lạnh: #465054 → #5E6670 → #949BA5 → #9AA3AD → #BDC3CA → #DCE3EA, không ngả nâu.
  - Các phẩm khác đặt dải riêng: P1 vải nâu / be, P2 da nâu đỏ / đồng, P4 thép sáng + đồng.
- **Màu nhận diện hệ ở viền:** dây buộc, viền vạt, cổ tay áo, chỏm tua mũ. Tăng bão hoà ×1,35 và sáng ×1,18 để không chìm:
  - `chien` = **đỏ** (#8E3B32 / #B8322A);
  - `muu` = **lam / trắng**;
  - `cung` = **xanh lá / nâu**.
  - Phẩm nào cũng phải giữ màu này ở viền, kể cả khi chất liệu chính là thép / da.
- **Giữ nguyên:** da, mắt, đồng (khoá, vành mũ), da thuộc (dây lưng). Dải màu đỏ giới hạn 345°–12° để không kéo dây lưng nâu sang đỏ.

## Cỡ mũ (AD duyệt 2026-11-05)
- Thu lớp mũ quanh **giữa đáy mũ**, để đáy vẫn khớp đầu / vai (`tools/split_helm.py`, `HELM_SCALE`): down 100%, side 92%, up 85%.
- **Hướng up:** mũ không rộng hơn vai.
- **Phần mũ cũ lộ ra khi thu:** xoá sạch, không lấp tóc gốc. Sau gáy hướng side chỉ có dải khăn đỏ gốc; tai hướng up chỉ lộ một bên. Lấp vào thì thành mảnh vụn.

## Cách làm
1. **Ảnh gốc rig cũ đã mất trên máy** (`buoc2/work`, `source/raw` bị xoá). Đã tải lại toàn bộ 228 ảnh Meshy (link hết hạn ~08/11):
   - kho: `work/meshy_archive/` (+ `tasks.json`: id → prompt);
   - dựng lại `buoc2/work/rgba/chien_nam_*_rig_v1.png`, guandao, cuốc bằng `tools/cutout_src.py`.
   - **5 hero còn lại chưa dựng lại**; lấy từ kho theo prompt trong `*/source/prompts`.
2. **Ảnh gốc P3:** image-to-image.
   - Tham chiếu 1 = ảnh rig cũ đúng hướng (giữ tư thế, khung).
   - Tham chiếu 2 = bản phác nano hướng down (giữ thiết kế giáp).
   - Prompt: `source/prompts/chien_nam_p3_*.txt`. Raw + task id: `source/raw/`.
3. **`tools/prep_p3.py`:** tách nền, rồi dò tỉ lệ + dịch chuyển để phần thân (dưới cổ) trùng ảnh cũ.
   - IoU thân: down 0,975 (dời −1, 3 px; tỉ lệ 1,01); side 0,996; up 0,998.
   - Đa giác / xương trong `rig/specs/hero_chien_nam.py` dùng NGUYÊN, không sửa.
4. **`tools/split_helm.py`:** tách mũ khỏi mặt. Mặt = vùng da liền khối, đã lấp lỗ mắt / lông mày. Mũ = phần còn lại của đa giác `head` trên đường cổ; nét viền chia theo vùng gần nhất. Ra 3 ảnh nguồn:
   - `_face` = giáp, đầu bỏ mũ;
   - `_full` = có mũ;
   - `_hair` = `_face` + đầu gốc trong đa giác KEEP (bỏ cổ áo đỏ cũ).
5. **Rig** (`specs/gear_common.py` + `hero_chien_nam_p3{,full,hair,dao,maska,maskb}.py`):
   - `RIG_GODOT=art/gear/godot`, `RIG_SPECS=gear/specs`;
   - `rig_build.py` thêm khoá tuỳ chọn `fig_h` / `feet_y` để giữ đúng cỡ người và pivot của sheet cũ dù mũ cao hơn tóc;
   - `run_py.sh` thêm `RIG_SPECS`.
6. **`tools/layers.py`:** lớp mũ / tóc lấy bằng **hiệu ảnh** giữa các bản render Godot, nên tự bị tay che đúng từng frame.
   - Ghép lại lệch vài trăm px ở mép khử răng cưa. Phóng to không thấy khác.
7. **Vũ khí:** 4 đao P1–P4 trên 1 ảnh nano-banana (`source/raw/weapon_dao_p1-p4_v1.png`).
   - `tools/weapon.py` cắt cả 4 vào `work/rgba` (P1, P2, P4 để dành cho M1), xuất sprite P3.
   - `tools/hand_anchor.py` (FK giống `preview_py.py`) → JSON. `--check` để kiểm chứng.
   - `tools/fg_layer.py` → lớp fg: render rig với "vũ khí" là khối chữ nhật 2 màu, chỗ khối bị che = bộ phận đè lên vũ khí.

## Kiểm tra (đo bằng máy)
- 0 màu ngoài bảng §6: mọi file 1x và @2x (giáp, mũ, tóc, fg, đao).
- Không frame nào chạm mép hay có mảnh rời. Đáy idle y = 119 ở cả 3 hướng.
- Người cao 96 px khi tóc; 98–100 px khi có mũ (chóp mũ + tua).
- IoU Godot/Python ≥ 0,998 mọi frame.
- **Cũ/mới:** đáy 119/119. Lệch tâm thân trung bình 0,1–0,5 px, tối đa 1,14 px. IoU thân trung bình 0,97–0,99 (phần khác do giáp mới đổi hình).
- **Vũ khí theo JSON:**
  - điểm cầm lệch ≤ 0,006 px;
  - IoU hình vũ khí 0,969;
  - ghép cả frame lệch tâm vũ khí trung bình 1,3 px (do lấy mẫu lại nét đao rộng 3–5 px).

## Cần AD để ý
- **Giáp xám ở 1x hơi tối, ngả nâu** (vảy thép ép về #5E6670 / #7F8287); kém nổi bật hơn giáp đỏ cũ.
- **Hướng up:** mũ to, che gần hết đầu.
- Bản xem trước có đao: side/die#5 chạm mép dưới. Sheet giao không có vũ khí nên không bị; khi game vẽ vũ khí ngoài ô thì không cắt.
- Sheet giáp không dùng một mình được (đầu cụt): game luôn phải chồng mũ hoặc tóc.

## Dựng lại ảnh gốc rig 5 hero (sẵn cho M2) — 2026-11-05, 0 credit
- 17 file đã lấy lại từ `work/meshy_archive`, mọi file khớp đúng nguyên văn prompt; chép vào `buoc2/source/raw`, tách nền ra `buoc2/work/rgba`:
  - chien_nu, muu_nam, muu_nu, cung_nam, cung_nu, mỗi hero 3 hướng;
  - `feather_fan_v1`, `bow_v1`.
- **Prompt trùng chữ:** chien_nu_side và muu_nu_side giống hệt nhau, phân biệt bằng mắt.
- **Kiểm chứng:** render Python lại cả 6 hero rồi so với sheet trong client: IoU alpha ≥ 0,999 mọi frame, lệch màu TB ≤ 1,1/255.
