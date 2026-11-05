# D-chien_nu — Giáp P1 Bố Y, Mãnh Tướng nữ (3 hướng)

Ngày: 2026-11-05/06.

**Credit theo sổ `art/gear/credit_ledger.md`: 27/27**
- 3 ảnh nano-banana-pro.
- Không phác nano: tham chiếu 2 là ảnh pro giáp nam P1 (`gear/B/chien/source/raw/chien_nam_p1_down_v1.png`), dùng làm thiết kế áo.
- Không làm lại ảnh nào.

## Giao (`client/assets/sprites`, bản 1x)

| File | Nội dung |
|---|---|
| `hero_chien_nu_p1_{down,side,up}.png` | Sheet giáp P1 nữ: áo vải thô nâu, viền / dây buộc / thắt lưng ĐỎ, xà cạp. Lưới, pivot, animation như `hero_chien_nu_*`. Đầu chỉ còn mặt; hướng up không có đầu. |
| `helm_chien_p1_nu_{dir}.png` | Lớp "mũ" P1 nữ = **khăn vấn đỏ + TOÀN BỘ tóc**: đuôi ngựa, mái, cả phần đuôi ngựa nằm ngoài đa giác head. Khăn nữ chỉ là dải quấn, tóc lộ gần hết. Đặt tên `_nu` vì khăn này không dùng chung được với nam. |
| `hair_chien_nu_{dir}.png` | Lớp đầu gốc nữ không khăn (tóc đuôi ngựa + nơ đỏ gốc). |
| `hero_chien_nu_p1_fg_{dir}.png` | Lớp đè vũ khí (tay, vai, đầu…), giống M0. |

**Thứ tự vẽ:** như M0 (xem `art/gear/notes.md`):
1. sheet giáp;
2. khăn hoặc tóc (nếu `helm_over_weapon=false`);
3. vũ khí;
4. lớp fg;
5. khăn hoặc tóc (nếu `helm_over_weapon=true`).

**`hand_anchor_chien_nu.json`** (để luồng chính gộp vào `hand_anchor.json`, khoá `classes.chien` → nên đặt `chien_nu`):
- Rig nữ dùng đao ngắn hơn (`height_frac` 0,85 thay 0,95) và cầm ở `grip_frac` 0,68 / 0,72 / 0,70 (down / side / up).
- Hệ số thu 0,85/0,95 đã gộp sẵn vào `m`; điểm cầm đã dời sẵn trong `(x, y)`.
- Game dùng **nguyên ảnh vũ khí chung** (`weapon_<loai>_p<n>.png`, `grip_px` 0,74), không cần xử lý riêng cho nữ.

## Cách làm (khác B-chien)
1. **Prompt** (`source/prompts/chien_nu_p1_*.txt`):
   - Tham chiếu 1 = ảnh rig nữ đúng hướng; hướng up là `chien_nu_up_rig_v2`.
   - Tham chiếu 2 = ảnh giáp nam P1, chỉ lấy thiết kế áo, may lại cho dáng nữ.
   - Khăn quấn đỉnh đầu, đuôi ngựa lòi ra sau.
2. **`tools/prep.py`:**
   - IoU thân: 0,954 / 0,974 / 0,961.
   - Thêm bước tự dời lên khi đáy chân mới thấp hơn đáy gốc: dép P1 dày hơn, nên hướng down dời 7 px, hướng side 1 px. Nhờ vậy đáy y = 119.
3. **`tools/split.py`:**
   - Đường cổ: down 548 / side 545 / up 520.
   - Vùng thêm (`HELM_EXTRA`) chỉ nhận "tóc" (sáng < 150 và bão hoà < 0,45, hoặc rất tối) và nhận **cả ngoài đa giác head**:
     - hướng down: đuôi tóc bên phải;
     - hướng side: tóc + đuôi khăn đỏ sau gáy;
     - hướng up: đuôi ngựa xuống lưng.
   - Lớp tóc gốc = đa giác head; dưới đường cổ chỉ giữ tóc, bỏ nét mảnh rời.
4. **Spec:**
   - `crop_full: True`: thiếu khoá này thì lớp khăn/tóc lấy bằng hiệu ảnh bị lấm tấm khắp thân áo.
   - Không dùng chỗ chỉnh vẽ bù thân ở hướng side của bản nam.
5. **Render, đóng gói:**
   - Render Godot riêng (`godot/`) 6 biến thể: face / full / hair / dao (xem trước, đao P1) / mask a, b.
   - `tools/layers.py` xuất lớp khăn **và** lớp tóc nữ.
   - `tools/hand_anchor.py`, `tools/fg_layer.py`, `tools/preview.py`.

## Kiểm tra
- 0 màu ngoài §6 ở mọi file 1x và @2x.
- Không chạm mép, không mảnh rời. Riêng các bản mask, side/die#5 chạm mép; các bản đó không giao.
- Đáy idle y = 119 ở cả 3 hướng; cao 97 / 96 / 96 px khi có khăn.
- IoU Godot/Python thấp nhất 0,9985.
- **Ghép lại so với bản full** (lệch chỉ ở pixel mép khử răng cưa):

  | | Hướng | 1x | @2x |
  |---|---|---|---|
  | giáp + khăn | down / side / up | 142 / 261 / 135 px | 0 / 90 / 10 px |
  | giáp + tóc | down / side / up | 125 / 550 / 134 px | 3 / 100 / 10 px |

- **So với sheet cũ:** đáy 119/119. Lệch tâm thân trung bình 0,11–0,22 px, tối đa 0,52 px. IoU thân trung bình 0,975–0,978.
- **hand_anchor phần hình học** (đao đặt riêng, so với rig): IoU 0,949 (thấp nhất 0,910), lệch điểm cầm tối đa 0,006 px, lệch tâm trung bình 0,37 px.
- **Ghép cả frame** (sheet + lớp + đao theo JSON) so với bản chuẩn: lệch tâm vùng đao trung bình 2,3 px.
  - Kém nhất là hướng side khi cưỡi ngựa / ngã: đao gần như bị đầu và tóc che hết, phần lộ chỉ vài chục pixel nên số đo nhạy.
  - Phóng to so bằng mắt (`work/anchor_check.png`) thấy khớp.

## Cần AD xem
- **Hướng up:** tay áo màu be, còn hướng down tay áo màu nâu (ảnh AI vẽ khác nhau giữa các hướng).
- **Đuôi ngựa ở hướng up:** đoạn nằm ngoài khe đa giác head thuộc thân (giống hero gốc), nên khi đầu nghiêng thì đoạn đó không nghiêng theo.
- **Lớp khăn nữ chứa toàn bộ tóc:** muốn ghép "mũ phẩm khác + tóc nữ" thì mũ phẩm khác phải tự vẽ tóc lộ theo kiểu này.
