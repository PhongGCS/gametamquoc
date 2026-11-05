# Giáp P1 Bố Y — Quân Sư nam (`muu_nam`), nhánh B-muu

Ngày 2026-11-05. Theo `KE_HOACH_TRANG_BI.md` §2.1. Quy trình giống M0 (`art/gear/notes.md`).
**Credit theo sổ** (`art/gear/credit_ledger.md`): **30/30**.
- 1 bản phác nano-banana hướng down: 3 credit.
- 3 ảnh nano-banana-pro (down / side / up): 27 credit.
- Lần gọi đầu hỏng vì sai đường dẫn prompt, chưa gọi API, đã ghi 0 credit trong sổ.

## Giao (bản 1x đã chép vào `client/assets/sprites/`)

| File | Nội dung |
|---|---|
| `hero_muu_nam_p1_{down,side,up}.png` | Sheet giáp, cùng lưới với hero cũ: 768×1152, 9 hàng × 6 ô 128, pivot (64,119). Đầu chỉ có mặt, không vũ khí. |
| `helm_muu_p1_{dir}.png` | Lớp **khăn vấn lam** (thay mũ), gồm phần tóc lộ dưới khăn; hướng side có đuôi khăn. |
| `hair_muu_nam_{dir}.png` | Lớp đầu gốc không mũ P1: búi tóc + **mũ nho sinh đen** của hero gốc. |
| `hero_muu_nam_p1_fg_{dir}.png` | Lớp fg: bộ phận đè lên vũ khí. Khối mask dài 1,0 × chiều cao người, điểm cầm 70 %, trùm cả quạt và trượng. |

- Thứ tự vẽ giống M0: sheet → (mũ/tóc nếu `helm_over_weapon` = false) → vũ khí → fg → (mũ/tóc nếu true).
- Hệ muu cần `hand_anchor.json` riêng (nhánh A làm). Lớp fg không phụ thuộc file đó.
- Mục cho `sprites.json`: `sprites_entries.json`, để luồng chính gộp.

Ảnh duyệt:
- `preview_p1_muu_nam.png`: 3 hướng × idle / walk / attack / cast / die / ride_walk, cầm quạt gốc, có cột hero cũ và hàng minh hoạ các lớp.
- `preview_overlay_p1.png`: viền sheet cũ (đỏ) chồng lên sheet mới, có vạch y=119 và pivot.
- `preview/*.gif`: 27 GIF + 3 GIF `nohelm_*_walk`.

## Thiết kế P1
- Áo vải thô nâu đất / be, ống tay rộng, dây thừng be buộc trước bụng.
- **Viền lam bản rộng** (#3A6EA5) có chỉ trắng trong, ở cổ áo, cổ tay và gấu áo. Đây là màu nhận diện hệ muu.
- Khăn vấn lam trùm búi tóc, có nút và 2 đuôi khăn sau gáy. Giày vải nâu sẫm.
- Prompt: `source/prompts/muu_nam_p1_*.txt`. Raw + task id: `source/raw/`.

## Cách làm (công cụ trong `tools/`, spec trong `specs/`)
1. `prep.py`: tách nền và căn theo ảnh rig gốc. Kết quả: tỉ lệ 1,00, không phải dời; IoU thân 0,994 / 0,995 / 0,990.
2. `split.py`: chỉnh tông, rồi tách khăn khỏi mặt.
   - Chỉnh tông dùng `tone.py`, thêm `CLASS_TRIM["muu"]`: lam hue 195–235°, bão hoà ×1,25, sáng ×1,12; trắng được bảo vệ. Không dùng dải thép.
   - Lớp khăn = vùng đa giác `head` trên đường cổ (down 548 / side 542 / up 548), trừ vùng mặt (da liền khối, lấp lỗ).
   - Đuôi khăn ra ngoài đa giác `head` (hướng side, x 150–380) được gom theo màu lam nối liền.
   - Không thu nhỏ khăn.
   - Lớp tóc = đầu gốc trong đa giác `head` trên đường cổ (bỏ cổ áo lam cũ).
3. `specs/gear_muu.py`: 7 biến thể `face`, `full`, `hair`, `fan`, `maska`, `maskb`, `maskhi`, với `RIG_GODOT=gear/B/muu/godot`.
   - `fig_h` / `feet_y` đo trên ảnh rig gốc.
   - **`crop_full: True`** là khoá tuỳ chọn mới mình thêm vào `art/rig/rig_build.py` (`crop_scale(..., full=)`). Mặc định tắt, spec cũ không đổi.
     - Lý do: đuôi khăn nằm ngoài đa giác `head` làm bbox phần thân khác nhau giữa các biến thể, nên pha lấy mẫu lệch. Kết quả là lớp hiệu ảnh dính lấm tấm khắp thân áo.
     - Khi bật, mọi bộ phận lấy mẫu trên cùng một lưới, nên thân giống hệt nhau giữa các biến thể.
   - `tools/build_all.sh` dựng, render Godot và ghép sheet cho cả 7 biến thể.
4. `layers.py`: lấy lớp khăn và lớp tóc bằng hiệu ảnh (từ `gear/tools/layers.py`).
5. `fg.py`: lớp fg lấy bằng 3 bản render mask (`maska`, `maskb`, `maskhi`; `maskhi` = khối mask luôn ở z 50), không cần anchor.
6. `preview.py`: ảnh duyệt, GIF và kiểm tra §10.

## Kiểm tra (đo bằng máy)
- 0 màu ngoài bảng §6 cho mọi file 1x và @2x. Không file giao nào chạm mép ô.
  - Chỉ các biến thể mask (không giao) chạm mép ở side/die#1.
- Đáy idle y = 119 ở 3 hướng. Chiều cao 96 px; hướng side đội khăn 92 px (khăn thấp hơn búi tóc + mũ cũ).
- IoU Godot/Python ≥ 0,9991 mọi frame.
- Ghép lại lệch ở 1x, chỉ ở mép khử răng cưa (mũ / tóc): down 170 / 159 px, side 318 / 345 px, up 143 / 140 px.
- So với sheet cũ, cả hai cùng cầm quạt gốc (phần thân y ≥ 70):

| Hướng | IoU TB | IoU min | Lệch tâm TB | Lệch tâm max |
|---|---|---|---|---|
| down | 0,989 | 0,962 | 0,10 px | 0,47 px |
| side | 0,985 | 0,923 | 0,22 px | 2,11 px |
| up | 0,991 | 0,977 | 0,12 px | 0,39 px |

## Cần AD xem
- **Lớp tóc gốc của muu có cả mũ nho sinh đen** (vì hero gốc đội sẵn). Nghĩa là trạng thái "không đội mũ" vẫn hiện mũ nho sinh. Muốn đầu trần hẳn thì phải vẽ lại đầu (tốn credit).
- **Áo P1 nâu be trên nền cỏ** kém nổi hơn áo trắng cũ, nhưng viền lam và khăn lam vẫn giữ nhận diện.
