# Giáp P3 Thiết Giáp (chien_nu) + P4 Tinh Cương (chien_nam, chien_nu) — nhánh P34-chien

Ngày 2026-11-06. Theo `art/gear/BRIEF_DOT1.md`, quy trình M0 (`art/gear/notes.md`); nam copy từ `B/chien`, nữ từ `D/chien_nu` (`tools/mkjob.py`).
P3 chien_nam là M0 (đã giao từ trước), không làm lại.

**Credit theo sổ (key 2, `K2:P34-chien`): 84 / 100.** Lượt hoàn thiện này: 0 credit, không ảnh nào phải tạo lại.
- Phác nano-banana nam P4 down: 3.
- Pro: nữ P3 ×3, nam P4 ×3, nữ P4 ×3 = 81 (ref1 = ảnh rig gốc đúng hướng; ref2 = bản phác / ảnh pro nam cùng phẩm).

## Giao (bản 1x đã chép vào `client/assets/sprites/`, 27 file)

| Bộ | File |
|---|---|
| nữ P3 | `hero_chien_nu_p3_{down,side,up}`, `helm_chien_p3_nu_*`, `hero_chien_nu_p3_fg_*` |
| nam P4 | `hero_chien_nam_p4_*`, `helm_chien_p4_*`, `hero_chien_nam_p4_fg_*` |
| nữ P4 | `hero_chien_nu_p4_*`, `helm_chien_p4_nu_*`, `hero_chien_nu_p4_fg_*` |

- Lớp tóc khi không đội mũ: dùng CHUNG `hair_chien_nam_*` / `hair_chien_nu_*` đã có. Không xuất lại (bản `hair_*` riêng lượt trước đã xoá khỏi `nu_p3/sprites`).
- Mục `sprites.json` (27 mục): `sprites_entries.json` (sinh bằng `tools/entries.py`).
- @2x nằm trong `<bộ>/sprites/`.

**Ảnh duyệt:** `nu_p3/preview_p3_chien_nu.png`, `nam_p4/preview_p4_chien_nam.png`, `nu_p4/preview_p4_chien_nu.png`;
`*/preview_overlay_p{3,4}.png` (viền sheet cũ chồng lên); `*/preview/*.gif` (27 + 3 nohelm mỗi bộ).

## Thiết kế
- **nữ P3:** giáp vảy sắt xám thép sáng, viền / dây / vạt đỏ; mũ trụ sắt vành đồng, chỏm tua đỏ; đuôi ngựa lộ sau mũ (thuộc lớp mũ).
- **P4 (nam, nữ):** giáp lá thép bóng viền đồng, đinh đồng, ngực mặt hổ đồng; **mũ trụ thép bóng viền đồng**, má mũ, chóp đồng + tua đỏ. Nữ: đuôi ngựa ra sau mũ.
- Dải thép (`tone.py`): P3 như M0; P4 sáng hơn (#5E6670 → #E8EDF1). Viền đỏ chien sat ×1,35, val ×1,18.
- Thu mũ: down 100%, side 92%, up 85%.

## Sửa trong lượt này
1. **Tóc chung thủng khi ghép** (lỗi chính). `hair_<hero>_<dir>` là hiệu ảnh so với sheet gốc của nó (nam: M0 P3; nữ: P1), sheet đó giữ mép tóc / tai / tóc gáy quanh mặt; sheet P3/P4 cắt theo mũ nên ghép tóc chung bị thủng (nữ P3: lỗ trán hướng down, lỗ tai hướng side).
   `tools/layers34.py` (thay `layers.py` của từng bộ):
   - **cấy** vào sheet điểm của bản render đầu gốc (`<code>hair`) ở chỗ tóc chung không phủ kín, CHỈ trong vùng bản có mũ đục và khác sheet (mũ phủ lại → tóc cấy không lòi khỏi mũ);
   - **nối điểm lẻ:** điểm của chính file tóc chung nằm rời (sheet gốc của nó có viền thân ở đó) → cấy 1 điểm viền từ sheet gốc (P1 / M0 P3) kề cả điểm lẻ lẫn thân;
   - lớp mũ tính lại = hiệu ảnh bản full so với sheet MỚI.
   - Lỗ khi ghép tóc chung (1x, cả sheet): nữ P3 864/1305/222 → 8/9/42 px; nam P4 223/283/379 → 4/125/54; nữ P4 897/1374/321 → 6/71/2.
   - Lớp fg (`fg_layer.py`) lấy điểm từ sheet render Godot GỐC (chưa cấy), để tóc cấy không lọt vào fg đè lên mũ.
2. **nam P4 side:** vùng thân sau tay (fill) lấy mẫu (540,860) rơi vào da tay → mảng da trên thân khi tay vung. Đổi tô phẳng thép trung (365,870). Nữ P4 side: inpaint loang đỏ / nâu → tô thép trung (520,880).
3. **Mảnh rời nam P4:** cung đỏ chóp tua mũ cũ còn sót sau khi thu mũ (side, 682 px nguồn → ~35 px ở 1x, mọi frame) và mảnh má mũ cạnh cổ (down, 1120 px nguồn). `tools/clean_src.py` bỏ mảnh rời < 1500 px trong ảnh nguồn rig.
4. Nam P4 không cần `hand_anchor.py` (rig nam không đổi, dùng `gear/sprites/hand_anchor.json` M0); nữ dùng `<bộ>/hand_anchor_chien_nu.json`, không đụng bản chung.

## Cách chạy
`tools/run_job.sh <bộ> <hero> <phẩm> [prep split rig anchor]` (render Godot TUẦN TỰ, quá 300 s thì dùng render Python), rồi
`tools/clean_src.py` (trước rig), `tools/layers34.py <bộ> <hero> <phẩm>`, `<bộ>/tools/fg_layer.py`, `<bộ>/tools/preview.py`.
Tất cả 18 biến thể × 3 bộ render bằng Godot (Docker), không lượt nào treo.

## Kiểm tra (đo bằng máy)
Số chi tiết: `work/layers_<bộ>.txt`, `work/preview_<bộ>.txt`.
- 0 màu ngoài bảng §6 ở mọi file giao (1x và @2x). Không file giao nào chạm mép ô.
- **Mảnh rời** (alpha > 40, 8-liên thông, như `rig/assemble.py`): ghép giáp+mũ và giáp+tóc chung = 0 ở mọi bộ, mọi hướng, 1x và @2x. Render Godot bản giao (giáp / full / hair / dao): "OK" cả 3 bộ.
- Đáy idle y = 119 ở mọi bộ, mọi hướng. Cao khi đội mũ: nữ P3 97/94/95 px; nam P4 102/97/93; nữ P4 100/97/95 (down/side/up).
- IoU Godot/Python thấp nhất: nữ P3 0,9982; nam P4 0,9982; nữ P4 0,9989.
- Ghép giáp+mũ so với bản full (1x, cả sheet 54 frame): nữ P3 147/238/174 px; nam P4 214/347/1.333; nữ P4 176/326/205 — mép khử răng cưa (+ điểm nối, xem dưới).
- Ghép giáp+tóc chung so với render đầu gốc: lỗ còn lại (1x) nữ P3 8/9/42, nam P4 4/125/54, nữ P4 6/71/2 px trên cả sheet; lệch màu > 40 khoảng 800–1.900 px/sheet (bóng mặt khác, như B/chien và P2 đã duyệt).
- **Cũ/mới** (thân y ≥ 70, có đao, so sheet hero cũ): đáy 119/119. Lệch tâm thân TB 0,11–0,50 px; tối đa ≤ 1,3 px trừ hàng die (nữ P3 up 2,2; nam P4 down 2,5 / up 3,5; nữ P4 up 3,8). IoU thân TB 0,95–0,99.

## Cần AD xem
- **Sheet giáp không dùng một mình:** sau khi cấy, sheet có các điểm tóc gốc lẻ trong vùng đầu (nằm dưới mũ / tóc). Game luôn chồng mũ hoặc tóc → không thấy. Ghép giáp+mũ và giáp+tóc chung đều 0 mảnh rời.
- **Nối điểm lẻ** làm bản đội mũ lệch thêm vài điểm viền tối so với render gốc (nữ P3 20 px, nữ P4 16 px trên cả sheet side; nam 3 px), sát thân sau gáy.
- **Hướng side P4 khi tay vung** (cast, die): vùng thân sau tay là mảng thép trung tô phẳng (không có vảy). Xem `nam_p4/preview_p4_chien_nam.png`, `nu_p4/preview_p4_chien_nu.png` cột cast#3 / die#5.
- **So cũ/mới hàng die:** lệch tâm thân tối đa 2,5–3,8 px (down die#4, up die#5) vì mũ rơi vào vùng đo (y ≥ 70); các hàng khác ≤ 1,3 px.
- **Nam P4 up:** ghép giáp+mũ lệch 1.333 px (1x), ở mép khử răng cưa quanh mũ (616 px lệch màu > 40); phóng to không thấy viền.
