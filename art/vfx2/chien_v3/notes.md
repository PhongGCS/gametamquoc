# VFX v3: chien, c_2 Hỏa Long Xuất Hải (đánh xa)

## Ảnh gốc Meshy (`source/`): 4 pro + 1 nano = 39 credit
- **v3b (đang dùng):** `dragon_long.png` (nano, nền đen). `prep.py long_dragon()` tách alpha theo độ sáng, lấp lỗ tối nhỏ, ra `cut_dragon_long.png` (1246×489). Mặt nạ lửa của `effects.py` tách vây lưng, bờm, chùm đuôi bằng phép opening (bán kính 14).
- v3a (bị chê mập, thay rồi): `dragon_fly2.png` → `cut_dragon_fat.png`.
| file | dùng? | ghi chú |
|---|---|---|
| `dragon_fly2.png` | **có** | rồng mập bay ngang, hai chân trước vươn tới, chân sau duỗi ra sau, đuôi lửa. Nền trắng. `prep.py` flood-fill bỏ nền, bỏ cả khe trắng giữa hàm và vuốt, rồi ra `cut_dragon_fat.png` (1336×524) |
| `dragon_fat.png` | không | rồng mập nhưng đứng trên đất, như sư tử (nền đen) |
| `dragon_fat_b.png` | không | giống bản trên, nền trắng |
| `dragon_fly.png` | không | dùng `dragon_fat` làm ref nên tư thế gần như không đổi |
| `cut_burst.png` | có | chớp nổ hình sao, chép từ `chien/source` (0 credit) |

## Cách dựng (`tools/effects.py`)
- `FatDragon`:
  - thu ảnh nguồn về đúng cỡ (LANCZOS) rồi uốn từng cột;
  - sóng chạy từ cổ về đuôi, `dy = A(d)·sin(2πd/λ − θ)`, với A 1,4 px (đầu) → 9 px (đuôi) và λ = 180 px;
  - thêm nghiêng nhẹ theo đạo hàm, để thân không bị xén mỏng;
  - lửa lưng/bờm/đuôi lay động bằng nhiễu lặp (cos θ, sin θ), có mặt nạ "lửa", nên mặt, sừng và vảy không méo.
- `fx_hoa_long_bay`:
  - k = 0,26 px/px nguồn; chóp mõm ở x≈348, cổ ở x≈270;
  - rồng dài khoảng 340 px, đầu cao khoảng 80 px, thân dày khoảng 55 px;
  - quầng cam mềm, lửa phụt trong miệng, vệt lửa đuôi trôi về sau, tàn lửa rơi; mọi thứ tuần hoàn 8 frame.
- `fx_hoa_long_no`:
  - f0–2: rồng (k = 0,24) bổ xuống góc 58° và tan thành lửa từ đầu;
  - f1–4: chớp sao + quả cầu sáng;
  - f1–9: cột lửa cao tới khoảng 170 px; vòng lửa elip lan tới r≈96;
  - vết cháy + 8 khe nứt đỏ nguội dần; 18 đá vụn có mặt nóng; tàn lửa; khói nâu từ f5;
  - f8–11 mờ hết.
- `fx_hoa_long_tu`: vòng lửa elip co từ r66 xuống r40 và xoay, lưỡi lửa liếm, 12 vệt sao chổi xoắn hút vào; ấn lửa ở ngực gồm vòng nhỏ + 3 nhánh tam ba + lõi nhỏ (không che mặt).

## Dựng lại
```
cd art/vfx2/chien_v3
uv run -q --python 3.12 --with pillow --with numpy --with scipy python tools/prep.py
uv run -q --python 3.12 --with pillow --with numpy --with scipy python tools/build.py      # cả 3 + preview/chain.gif
cp sprites/fx_hoa_long_{bay,no,tu}.png ../../../client/assets/sprites/
```
- `preview/chain.gif` mô phỏng: tụ lực, chờ 0,2 s, bay vòng cung (arc 60, 620 px/s, quái cách 260 px, phóng 0,6→1 trong 15% đầu, 2 bóng mờ, xoay theo hướng), rồi nổ tại chân quái.
- Tốc độ bay và độ cao arc là số giả định, vì `FX_CHAIN` chưa có trong `fx.gd` ở bản hiện tại.
