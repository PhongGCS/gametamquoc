# Giáp P3 Thiết Giáp + P4 Tinh Cương — Cung Thủ nam / nữ (nhánh P34-cung)

Ngày 2026-11-06. Theo `KE_HOACH_TRANG_BI.md` §2.1, `art/gear/BRIEF_DOT1.md`, quy trình M0 (`art/gear/notes.md`) + B-cung / D-cung_nu.
**Credit theo sổ (key 2, `K2:P34-cung`): 123 / 135.** Lượt hoàn thiện (sửa đường cắt, kiểm, giao) tốn 0 credit.
- Phác nano-banana hướng down cho bản nam: P3 3 + P4 3 = 6.
- Pro bản nam: P3 ×3 + P4 ×3 = 54. ref1 = ảnh rig gốc đúng hướng, ref2 = bản phác.
- Pro bản nữ: P3 ×3 + P4 ×3 = 54, không phác; ref2 = ảnh pro down bản nam cùng phẩm.
- Làm lại 1 ảnh: nữ P4 side (bản đầu hỏng, `source/raw/cung_nu_p4_side_v1_hong.png`) = 9.

## Giao (bản 1x đã chép vào `client/assets/sprites/`, 36 file)

| File | Nội dung |
|---|---|
| `hero_cung_{nam,nu}_p{3,4}_{down,side,up}.png` | Sheet giáp, lưới 768×1152 như hero cũ, pivot (64,120), đáy idle y = 119. Không vũ khí. Đầu = mặt + tóc gáy / tai / mép tóc gốc, cắt **giống sheet P1** (xem dưới). Ống tên thuộc sheet giáp. |
| `helm_cung_p{3,4}_{dir}.png` | Lớp mũ bản nam. |
| `helm_cung_p{3,4}_nu_{dir}.png` | Lớp mũ bản nữ. |
| `hero_cung_{nam,nu}_p{3,4}_fg_{dir}.png` | Lớp fg: bộ phận đè lên vũ khí (cung / nỏ). |

- **Không mũ:** dùng lớp tóc chung `hair_cung_nam_*` / `hair_cung_nu_*` đã có. Không xuất lớp tóc riêng theo giáp.
  - Lượt trước có sinh `hair_cung_<giới>_p<n>_*`, sai quy ước. Đã chuyển ra `work/hair_own_unused/` và không giao.
- Mục `sprites.json` (36 mục) nằm trong `sprites_entries.json`, để luồng chính gộp.
- Thứ tự vẽ như M0: giáp → mũ HOẶC tóc → vũ khí → fg → mũ/tóc nếu `helm_over_weapon`.

**Ảnh duyệt:**
- `preview_cung_{nam,nu}_p{3,4}.png`: 3 hướng × 6 tư thế, cầm `weapon_cung_p3/p4`, kèm hàng các lớp.
- `preview_overlay_cung_{nam,nu}_p{3,4}.png`: viền sheet cũ chồng lên giáp + mũ.
- `preview/*.gif`.
- `work/hair_helm_check.png`: 12 hàng (nam P3, nam P4, nữ P3, nữ P4 × down/side/up), mỗi hàng 2 frame (idle#0, walk#2). Mỗi frame có 6 cột:
  1. giáp + tóc chung;
  2. bản render hair;
  3. giáp + mũ;
  4. bản full;
  5. sheet giáp (đã sửa);
  6. sheet giáp trước khi sửa.
- `work/helm_expose_check.png`: chỗ tóc gốc lộ dưới mũ, tô hồng.

## Thiết kế
- **P3 Thiết Giáp:** giáp vảy thép sáng lạnh, viền xanh lá; dây / đai da nâu; mũ trụ sắt, vành đồng, tua xanh lá.
- **P4 Tinh Cương:** giáp lá thép bóng viền đồng, viền xanh lá; mũ thép bóng vành đồng, chùm lông xanh lá.
- Prompt: `source/prompts/`. Raw + task id: `source/raw/`.

## Cách làm
1. **`tools/prep.py`, `tools/split.py`** (copy từ D-cung_nu + M0):
   - căn khung, chỉnh tông (`tone.py`);
   - tách mũ khỏi mặt; thu mũ side 92%, up 85%.
2. **Spec:** `specs/p34_common.py` + 7 biến thể mỗi bộ (face / full / hair / bow / maska / maskb / maskonly), `crop_full: True`.
3. **`tools/build_all.sh`:** render tuần tự. Cả 28 biến thể render bằng Godot (`work/godot/*/SOURCE`), không lượt nào treo. Log: `work/build_all.log`.
4. **`tools/post.py`:** tách lớp mũ, fg, ảnh duyệt.
5. **`tools/fixcut.py` (mới, lượt này):** sửa đường cắt đầu để khớp tóc chung.
   - Vấn đề: lớp tóc chung là hiệu ảnh (bản hair P1 − sheet P1). Sheet P1 giữ tóc gáy, tai và mép tóc quanh mặt. Còn sheet P3/P4 cắt phẳng, chỉ còn mặt.
   - Hậu quả: ghép sheet P3/P4 với tóc chung thì tóc lốm đốm, thủng 25 – 11 538 px mỗi sheet, có 0 – 44 frame mảnh rời.
   - Cách sửa: cấy vào sheet P3/P4 các điểm mà tóc chung trong suốt và sheet P1 có, lấy màu từ bản render hair cùng phẩm (đầu gốc, cùng rig).
   - Nếu điểm cấy lòi ra ngoài mũ thành vụn (≤ 40 px ở 1x, ≤ 160 px ở @2x) thì bỏ, không cấy.
   - Lớp mũ tính lại bằng hiệu ảnh so với sheet mới. Sheet trước khi sửa giữ trong `work/orig_sheets/`.
6. **`tools/fixremnant.py` (mới):** vụn mũ nằm ngoài đa giác đầu (chùm lông, chóp) bị để lại ở sheet giáp, nên lộ trên tóc khi không đội mũ.
   - Đã chuyển sang lớp mũ: nữ P4 down 992 px, nữ P3 down 141 px, nam P3 down 4 px.
   - Ghép giáp + mũ không đổi điểm nào.
7. `post.py <hero> <p> --nolayers`: chạy lại fg và ảnh duyệt với tóc chung. **Không chạy `post.py` khi thiếu `--nolayers`**, vì sẽ ghi đè sheet đã sửa.
   - **fg lấy từ sheet render gốc (`work/orig_sheets`, trước khi cấy), không lấy từ sheet giao.** Lý do: fg vẽ sau sheet, nên tóc cấy lọt vào fg sẽ đè lên mũ.
   - Các điểm vụn mũ mà `fixremnant` đã chuyển đi cũng bị bỏ khỏi fg.
   - Bản fg trước đó đọc từ sheet đã cấy: 7 870 px (1x) nằm ở vị trí điểm cấy, rải ở 38–40 frame mỗi sheet.
   - Bản fg hiện tại: 0 px mang điểm cấy, ở mọi bộ, mọi hướng, cả 1x và @2x (`tools/fgcheck.py`).
8. **`tools/check.py`:** kiểm §10 toàn bộ file giao. **`tools/fgcheck.py`:** đo số điểm cấy lọt vào fg.

## Kiểm tra (đo bằng máy, `tools/check.py`)
- **Màu:** 0 màu ngoài bảng §6 ở 72 file giao (36 file 1x + 36 file @2x).
- **Mép ô:** không file nào chạm mép. Lỗi `side/cast#5 chạm mép phải` trong log chỉ có ở bản bow / maska / maskb (có cung); sheet giao không có vũ khí.
- **Mảnh rời:**
  - 0 frame có mảnh rời khi ghép giáp + mũ, và khi ghép giáp + tóc chung, ở mọi bộ, mọi hướng, cả 1x và @2x.
  - Sheet giáp đứng riêng thì có vụn đầu, như P1. Sheet này không bao giờ hiện một mình.
- **Đáy và chiều cao:**
  - Đáy idle y = 119 ở mọi bộ, mọi hướng, cả có mũ và để tóc.
  - Cao idle#0 khi có mũ: down 98 – 106 px, side 94 – 98 px, up 91 – 96 px.
  - Cao khi để tóc: 96 – 97 px.
- **Ghép giáp + tóc chung so với bản render hair:** lệch 455 – 1 965 px mỗi sheet 1x (54 frame, tức 8 – 36 px mỗi frame). Thủng ≤ 54 px.
  - Phần lệch nằm ở mép khử răng cưa và ở chỗ tóc chung (lấy từ P1) khác màu chút ít so với bản hair P3/P4.
  - Trước khi sửa lệch 3 678 – 16 926 px.
- **Ghép giáp + mũ so với bản full:** 0 px lệch ở chỗ mũ phủ. Phần khác là tóc gốc lộ thêm (xem "Cần AD để ý").
- **IoU Godot / Python:**
  - Các bản full / hair / bow: ≥ 0,9989 mọi frame.
  - Bản face (sheet giáp): thấp nhất 0,9959 (nam P3 side), 0,9972 (nam P3 down), 0,9976 (nữ P4 up). Mỗi frame chỉ lệch ≤ 11 px, nằm ở đường cắt đầu. Những điểm này bị mũ phủ, hoặc bị thay bằng tóc khi để tóc.
- **Cũ / mới:**
  - So sheet giáp (không vũ khí) với sheet P1, phần thân y ≥ 70: lệch tâm trung bình 0,14 – 0,46 px, tối đa 0,76 – 1,77 px; riêng nữ P4 down có 1 frame lệch 3,36 px. IoU trung bình 0,96 – 0,99.
  - So bản cầm cung với sheet cũ (`post.py`): lệch tâm trung bình 1,3 – 1,7 px, tối đa 2,4 – 2,6 px ở down / side và 3,6 – 4,2 px ở up. Số này cao vì cung P3/P4 khác hình cung cũ, không phải do căn khung.

## Cần AD để ý
- **Tóc gốc lộ dưới mũ** (AD / luồng chính đã duyệt PA-A):
  - Cần giữ tóc gáy / tai để tóc chung khớp, nên khi đội mũ:
    - hướng up lộ 2 tai và gáy;
    - hướng side bản nữ lộ tóc sau gáy, nhô ra sau mũ đã thu 92%.
  - Phần lộ liền khối, không vụn, đọc như tai / tóc (giống "búi tóc lộ sau mũ" của P34-muu nữ). Mỗi sheet lộ thêm: down 115 – 222 px, side nam 1 158 – 1 299 px, side nữ ~3 800 px, up 2 700 – 3 300 px.
  - Phương án bỏ cấy ở chỗ ngoài mũ đã thử và loại: tóc chung thủng 1 900 – 2 760 px, 21 – 37 frame có mảnh rời.
  - Xem `work/helm_expose_check.png`.
- **Nữ P4 down: mũ cao 106 px** (chùm lông xanh dựng đứng), cao hơn các bộ khác.
- **Lớp mũ đứng riêng lốm đốm ở vùng mặt.** Đó là các điểm mặt khác nhau giữa bản face và bản full. Ghép với giáp thì đúng bằng bản full.
