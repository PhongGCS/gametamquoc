# Bộ skill hero v2 — làm lại VFX cho đẹp (2026-11-06)

Người đọc: agent làm ảnh. Có 3 nhánh song song: `chien` (Hỏa Long), `muu` (Băng Long), `cung` (Cung Thủ).

## Mục tiêu
- Thay 12 hiệu ứng kỹ năng hero (`fx_*` vẽ bằng script năm GĐ1, nhìn đơn giản) bằng bản đẹp, gần các ảnh tham khảo:
  - `art/vfx2/ref_hoa_long.png`: rồng lửa. Người dùng chốt hệ lửa là của **Mãnh Tướng (chien)**, dù ảnh ghi "Mưu".
  - `art/vfx2/ref_bang_long.png`: rồng băng. Hệ băng là của **Quân Sư (muu)**, dù ảnh ghi "Mạnh".
  - `art/vfx2/ref_cung.png`: tên xanh lục, ánh vàng.
- Chỉ lấy tinh thần ảnh tham khảo: rồng uốn lượn có vảy, sừng, râu; lửa/băng nhiều lớp; mảnh vỡ, tia sáng. Không chép, không vẽ nhân vật trong ảnh tham khảo.
- **GIỮ NGUYÊN TÊN FILE cũ** để client tự dùng, không cần sửa code.
  - `client/scripts/fx.gd` (chỉ ĐỌC) chọn ảnh theo `FX_BY_SKILL`. Cách neo, xoay, blend do tên file quyết định (`FX_PROJ`, `FX_BODY`, `FX_LOOP`, `FX_NORMAL`).
  - Ô/số frame/fps lấy từ `sprites.json` (`cell`, `frames`, `fps`), nên ĐƯỢC đổi cỡ ô.
  - `fx_info` (sprite_sheet.gd) đọc `cell` trong meta trước, sau mới tới `FX_CELL_W`. Bắt buộc ghi `cell`/`frames`/`fps` cho mọi file.

## Bảng việc (chiêu → file → cách client vẽ)
Neo: client vẽ TÂM Ô tại điểm neo, 1:1 pixel. "chân" = chân người/điểm đích. "thân" = chân + (0,−48).

**Hero cao khoảng 100 px** (ô 128). Rồng trong ảnh tham khảo dài gấp 2–3 lần người, nên ô nên 384–512.
- Bề rộng sheet ≤ 8192 px.
- Bản `@2x` lưu ở nhánh, chỉ chép 1x vào client.

### chien — Hỏa Long (lửa: lõi `#FFF1B0`, chính `#FF7A2A`, viền `#B8321A`; được thêm vàng kim/đỏ sẫm cùng dải)

| Mã | Tên mới | File | Client vẽ | Blend | Gợi ý |
|---|---|---|---|---|---|
| c_1 | Tam Long Phá Thiên | `fx_hoanh_tao` | chân người dùng, không xoay, bán kính trúng 120 | thường (alpha) | 3 rồng lửa xoáy từ người dùng bung ra quanh vòng 120, vòng lửa trên đất |
| c_2 | Hỏa Long Xuất Hải | `fx_dot_kich` | tâm ô = thân MỤC TIÊU; vẽ hướng PHẢI (+x), client xoay theo hướng lướt | cộng sáng (ADD) | rồng lửa lao từ trái sang, đầu rồng ngoạm tại tâm ô, nổ lửa phía trước; thân/đuôi ở nửa trái |
| c_3 | Long Viêm Hộ Thể | `fx_thiet_bich` | thân, bám người, LẶP (game giữ 1,2 s) | ADD | vòng lửa dưới chân + 2 rồng lửa nhỏ lượn quanh, lặp liền mạch |
| c_4 | Vẫn Thạch Hỏa Vũ | `fx_ba_vuong` | chân người dùng, bán kính trúng 180 | thường | thiên thạch lửa rơi chéo xuống quanh vòng 180, nổ, đất nứt, đá vụn |
| c_basic | (Chém) | `fx_slash` | thân, xoay theo hướng | ADD | tùy chọn: vệt chém có lửa, 0 credit |

### muu — Băng Long (Sét/Băng: lõi `#FFFFFF`, chính `#8FD3FF`, viền `#3A6EA5`; được thêm xanh băng đậm cùng dải)

| Mã | Tên mới | File | Client vẽ | Blend | Gợi ý |
|---|---|---|---|---|---|
| m_1 | Tam Long Băng Phá | `fx_hoa_ke` | chân điểm đích, bán kính 110 | thường | 3 rồng băng lao xuống điểm đích, gai băng trồi lên, vỡ vụn |
| m_2 | Băng Long Xuất Hải | `fx_loi_kich` | chân mục tiêu = tâm ô, KHÔNG xoay | ADD | rồng băng bổ từ trên cao xuống (nửa trên ô), nổ băng tại tâm. Ô dọc kiểu 256×384 hoặc 384×512 |
| m_3 | Băng Long Hộ Thể | `fx_hoi_xuan` | thân, bám người, không lặp (~0,7–1 s) | ADD | cầu băng trong suốt bọc người + bông tuyết + 1 rồng băng nhỏ vòng quanh. Chiêu vẫn HỒI MÁU |
| m_4 | Băng Tinh Vẫn Lạc | `fx_bat_tran` | chân điểm đích, bán kính 200, có làm chậm | thường | mưa tinh thể băng nhọn rơi chéo, cắm đất vỡ tung, sương lạnh |
| m_basic | (Phù Chú → Băng Châm) | `fx_phu_chu` | đạn hướng phải, lặp | ADD | tùy chọn: mũi băng nhỏ có vệt sáng, 0 credit |

### cung — Cung Thủ (xanh lục `#3E8E4E` + sáng `#7EE07E` / `#F0FFE0`, ánh vàng `#E8C547`)

| Mã | Tên mới | File | Client vẽ | Blend | Gợi ý |
|---|---|---|---|---|---|
| k_1 | Xuyên Tâm Tiễn | `fx_lien_tien` | đạn hướng phải, lặp, đã vẽ sẵn 3 mũi (1 viên) | ADD | 3 mũi tên ánh lục, vệt năng lượng dài phía sau |
| k_2 | Vạn Tiễn Tề Phát | `fx_tien_vu` | chân điểm đích, bán kính 130 | thường | mưa tên lục-vàng cắm xuống, chớp sáng vàng ở đất |
| k_3 | Ảnh Bộ | `fx_ung_nhan` | thân, bám người, LẶP | ADD | gió lục xoáy + bóng mờ tàn ảnh, lá bay; lặp liền mạch |
| k_4 | Thiên Tiễn Giáng Thế | `fx_xuyen_van` | đạn hướng phải, lặp | ADD | mũi tên lớn bọc năng lượng lục-vàng, vệt dài, tia sáng |
| k_basic | (Bắn Tên) | `fx_arrow` | đạn 64×16 | ADD | tùy chọn: đổi màu lục, 0 credit |

Hiệu ứng mặt đất blend THƯỜNG được phép có phần đặc (đá, rồng có vảy). Hiệu ứng ADD thì nền đen = trong suốt: rồng/lửa phải tự phát sáng, không viền tối đặc (ADD làm viền tối biến mất).

## Cách làm (gợi ý, nhánh tự quyết)
1. **Ảnh gốc đẹp bằng Meshy, hoạt hình bằng script.**
   - Mỗi chiêu 1–2 ảnh gốc, ví dụ:
     - rồng nằm ngang trên nền đen thuần (dễ tách alpha theo độ sáng cho ADD);
     - thiên thạch, tinh thể băng, gai băng, mũi tên năng lượng.
   - Dùng `nano-banana` (3) để thử, `nano-banana-pro` (9) cho ảnh chính.
   - Prompt: "game VFX sprite, chibi pixel-art game style, on pure black background, no character, no text".
   - Không dùng ref ảnh tham khảo làm `--ref` (ảnh có chữ + nhân vật). Nếu cần, crop phần rồng ra file riêng rồi mới làm ref.
2. **Dựng frame bằng Python** (PIL/numpy):
   - anticipation → đỉnh → tắt dần (STYLE_GUIDE §7);
   - lớp glow, hạt, tia, vết nứt, mảnh vỡ;
   - rồng chuyển động bằng warp/uốn theo đường cong, dịch, scale, tan rã thành hạt.
   - Dùng lại `art/vfx/tools/vfx_lib.py` / `effects.py` bằng cách COPY sang nhánh.
3. Ép màu theo dải nguyên tố (8–12 bậc trong dải, không bắt buộc 5 màu như cũ).
   - **Soát không lẫn tím Độc `#5A2E8F`**, nhất là dải đỏ sẫm.
   - Mép ô alpha ≈ 0. Hiệu ứng thân không che kín người (alpha trung bình frame ≤ ~0,35).

## Credit (bắt buộc)
- CHỈ qua `cd art && uv run -q --python 3.12 python gear/tools/gen.py skill_v2-<nhánh> <out.png> --key 2 --prompt-file <TUYỆT ĐỐI> --model nano-banana|nano-banana-pro --aspect 1:1|4:3|3:4|16:9|9:16 [--ref <TUYỆT ĐỐI>]`.
- Ngân sách mỗi nhánh **50**.
  - exit 3 = hết → ghi `CẦN QUYẾT:` vào STATUS rồi dừng món đó.
  - exit 4 = hết credit → dừng.
  - exit 5 = 429 → chờ 30–60 s.
- Mỗi ảnh tối đa 2 lần vẽ lại; quá thì ghi TỒN.

## Giao hàng
- Làm trong `art/vfx2/<nhánh>/`: `source/`, `tools/`, `sprites/` (1x + @2x), `preview/`, `notes.md`, `STATUS.md`.
- **Trước khi ghi đè file 1x trong `client/assets/sprites/`:** sao lưu bản cũ vào `art/vfx2/<nhánh>/old/` (cùng tên). Chỉ ghi đè đúng file trong bảng nhánh mình.
- Meta: `art/vfx2/<nhánh>/sprites_entries.json`, mỗi file 1 mục `{"cell":[w,h],"frames":n,"fps":f}`.
  - KHÔNG sửa `sprites.json`, KHÔNG chạy merge: luồng chính gộp.
- Preview:
  - `preview/<file>.gif`: vẽ đúng cách client vẽ (ADD hoặc thường), trên `client/assets/sprites/terrain_grass.png`, có hero ô đầu `hero_<cls>_nam_p1_down` đúng chỗ neo;
  - `preview/contact.png`: frame đỉnh của 4 chiêu.
  - Tự xem và sửa một lượt trước khi báo xong.
- KHÔNG sửa .gd/.rs/docs, không commit, không push. Không đụng file nhánh khác.
- `STATUS.md`:
  - dòng cuối `XONG` + bảng file / ô / frame / fps / credit;
  - ghi những gì cần lập trình (vd đổi tên chiêu, màu procedural, muốn chuyển `fx_loi_kich` thành đạn bay).

## Giới hạn kích thước (bổ sung 2026-11-07)
- **Mỗi chiều ảnh ≤ 4096 px.** Điện thoại / WebGL không nhận ảnh lớn hơn, vẽ ra ô đen. Desktop thì vẫn chạy nên dễ không phát hiện.
- Sheet nhiều frame xếp thành LƯỚI: số cột = rộng ảnh / `cell.x`, frame f nằm ở cột f % cols, hàng f / cols. Client đã đọc lưới.
- Chạy `art/vfx2/tools/grid_pack.py` sau khi chép vào client để tự xếp lại các file quá cỡ.
