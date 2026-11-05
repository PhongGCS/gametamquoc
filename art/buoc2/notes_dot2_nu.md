# Bước 2 — Đợt 2: 3 hero nữ — CHỜ DUYỆT

Ngày: 2026-11-05 · Cùng quy trình đợt 1 (Meshy pro → cắt bộ phận → Godot Skeleton2D → assemble).
Ảnh nam cùng hệ làm tham chiếu cho ảnh nữ hướng xuống; hướng lên / ngang lấy ảnh nữ hướng xuống làm tham chiếu.

## Bàn giao

- `sprites/hero_{chien,muu,cung}_nu_{down,up,side}.png` (+ `@2x`): 768×1152, 6 cột × 9 hàng, ô 128.
  **Số frame = bảng §1, không khác.** Đã copy bản 1x vào `client/assets/sprites/` (cùng 9 sheet nam bản mới).
- Source: `art/rig/godot/hero_*_nu_*.tscn`, `art/rig/specs/hero_*_nu.py`, prompt + task id ở `source/prompts`, `source/raw`.
- Xem thử: `preview_nam_nu_1x.png`, `preview_nam_nu_50pct.png` (idle và frame trúng đòn, 3 hướng, nam cạnh nữ).
  GIF: `review_nu/` (walk, attack, ride_walk × 3 hướng × 3 hero).

## Cùng hệ với bản nam

| | Màu hệ | Vũ khí | attack / cast | Khác biệt nhận ra ở 50% |
|---|---|---|---|---|
| chien_nu | đỏ son, đồng | đại đao (bản nhỏ: 0.85 chiều cao người, nam 0.95) | dùng chung bản nam | tóc đuôi ngựa cao buộc dải đỏ |
| muu_nu | trắng ngà, lam | quạt lông (chung file) | dùng chung | búi tóc cài trâm ngọc (nam: mũ nho sinh), váy dài |
| cung_nu | xanh lục, da | cung (chung file) | dùng chung | tóc tết dài vắt vai / sau lưng |

Điểm hông khi cưỡi vẫn ở **(64, 106)**; chân ngồi dùng chung hình dáng, màu theo bản nam cùng hệ.

## Đo bằng máy

- 792 frame (6 hero) Godot khớp bản Python: IoU hình bao ≥ 0.9996.
- 0 frame chạm mép ô, 0 mảnh rời, 0 màu ngoài bảng §6 (18/18 sheet).
- Idle frame 0: cao 96 px, đáy y = 119 (pivot cách đáy 8 px) — 18/18 sheet.

**Không đo bằng máy (soát mắt):** độ mượt khi chạy lặp; nhận ra nam / nữ ở 50%.

## Thay đổi chung trong lúc làm (ảnh hưởng cả 3 hero nam — đã render lại)

- **Vẽ bù kiểu lan màu** (`"inpaint": True`): vùng thân bị tay che ở hướng ngang lấy màu điểm gần nhất
  của thân (bỏ nét viền) thay vì 1 màu phẳng — trước đó Mãnh Tướng hướng ngang lộ 1 ô vuông tối ở thắt lưng khi vung tay.

## Checklist §10

| | chien_nu | muu_nu | cung_nu |
|---|---|---|---|
| Đặt cạnh ảnh chuẩn: viền, bóng, độ đậm giống | ✅ | ✅ | ✅ |
| Màu trong bảng §6 | ✅ 0 ngoài bảng | ✅ | ✅ |
| Nguồn sáng trên-trái | ✅ | ✅ | ✅ |
| Cao 96 px; pivot giữa chân, cách đáy 8 px | ✅ | ✅ | ✅ |
| Nền trong suốt sạch | ✅ | ✅ | ✅ |
| Không bóng dưới chân | ✅ | ✅ | ✅ |
| Đủ 9 hàng, đúng frame; 3 hướng khớp | ✅ | ✅ | ✅ |
| Tên file đúng | ✅ | ✅ | ✅ |
| Nhận ra ở 50% (cả khác biệt nam / nữ) | ✅ | ✅ (tinh tế nhất trong 3 cặp) | ✅ |

## Ghi chú

- Mãnh Tướng nữ hướng lên: lần tạo đầu bị xoay chéo, đã tạo lại với ảnh lưng của bản nam làm tham chiếu tư thế
  (tóc đuôi ngựa buông dọc lưng).
- Credit Meshy đợt này: 840 → 750 (tốn 90 = 9 ảnh pro + 1 ảnh tạo lại).

## Sửa thêm: chân hướng ngang dạng quá xa (cả 6 hero)

Ảnh gốc hướng ngang vẽ sẵn 1 bước sải, cộng thêm góc vung khi walk nên 2 chân trông lệch xa thân.
- Hướng ngang: 2 chân kéo lại gần nhau 45% quanh điểm giữa hông (`leg_squeeze` trong `rig_build.py`), điểm xoay giữ nguyên.
- Walk hướng ngang: góc sải ±28° → ±20°.
Đã render lại bằng Godot và copy lại 18 sheet vào client (792 frame, IoU ≥ 0.9993, 0 chạm mép / mảnh rời).

## Sửa die hướng down/up cho cả 6 hero (2026-11-05, theo duyệt Đợt 1)
- Trước: tay cầm giơ ra 50° khi ngã, nên đao/giáo/quạt/cung giơ ngang phía trên người, như vẫn còn cầm.
- Sau: tay cầm buông dần xuôi dọc thân, vũ khí song song thân, nằm dọc theo người (`rig/anims_common.py`, hàm `die`).
- Đã render lại 18 sheet bằng Godot: 0 màu ngoài bảng, assemble OK, IoU Godot/Python ≥ 0.9998, copy đè vào client.
