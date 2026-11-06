# VFX v2 — nhánh muu (Băng Long), 2026-11-06

Ảnh gốc Meshy (`source/`, prompt ở `prompts/`), hoạt hình dựng bằng script (`tools/`).
- `dragon.png`: rồng băng nằm ngang, đầu phải, nền đen. Dùng cho m_1, m_2, m_3.
- `crystals2.png`: tinh thể băng rơi có vệt. Dùng cho m_4, m_basic.
- `spikes.png`: cụm gai băng trồi. Dùng cho m_1, m_2, m_3, m_4.
- `crystals.png`: lần 1, hình chéo chữ X, KHÔNG dùng.

## Dựng lại
```bash
cd art/vfx2/muu
uv run -q --python 3.12 --with pillow --with numpy --with scipy python tools/build.py [fx_... ]   # ~25 s cả 5
for n in fx_hoa_ke fx_loi_kich fx_hoi_xuan fx_bat_tran fx_phu_chu; do cp sprites/$n.png ../../../client/assets/sprites/; done
```
- `tools/lib.py`:
  - tách alpha theo độ sáng trên nền đen;
  - `Dragon`: uốn rồng theo đường cong (rải điểm ảnh theo độ dài cung, thân đi theo vết đầu, có sóng uốn);
  - hạt: mảnh băng, sao, bông tuyết, sương;
  - ép màu về dải băng 10 bậc `16294A … 3A6EA5 … 8FD3FF … FFFFFF`, không có tím. `fx_hoi_xuan` thêm 3 màu hồi máu `2E8B57/7EE07E/F0FFE0` cho hạt bay lên;
  - mờ mép ô 6 px.
- `tools/build.py`:
  - mỗi chiêu một hàm;
  - xuất `sprites/` (1x + @2x), `preview/<file>.gif`, `<file>_peak.png`, `checks.json`;
  - ghi `sprites_entries.json`.
- `preview/contact.png` gộp 4 ảnh `_peak` (frame đỉnh), chạy riêng sau build.

## Từng chiêu
| File | Ô | Frame | fps | Thời lượng | Blend | Nội dung |
|---|---|---|---|---|---|---|
| `fx_hoa_ke` (m_1 Tam Long Băng Phá) | 448×448 | 14 | 16 | 0,88 s | thường | vòng băng r=110 kèm gai nhỏ trên viền; 3 rồng băng hiện từ khí lạnh, so le 1 frame, bổ xuống 3 điểm trong vòng; mỗi rồng có gai băng trồi, chớp, mảnh vỡ; frame 7 cụm gai lớn giữa vòng + sóng xung kích |
| `fx_loi_kich` (m_2 Băng Long Xuất Hải) | 384×512 | 12 | 16 | 0,75 s | ADD | f0–4: vòng ngắm dưới đất, rồng hiện từ sương bên trái, lượn ngang nửa trên rồi bổ xuống; f5: đầu rồng chạm tâm ô (= chân mục tiêu), chớp sáng; f5–11: gai băng trồi, 2 sóng xung kích, mảnh vỡ, tắt dần |
| `fx_hoi_xuan` (m_3 Băng Long Hộ Thể) | 256×256 | 12 | 14 | 0,86 s | ADD | cầu băng (viền sáng, vân lục giác, phản quang) bọc người; vòng gai dưới chân; 9 bông tuyết; 1 rồng băng nhỏ lượn quanh (nửa sau mờ hơn); hạt lục bay lên báo hồi máu; f9–11 cầu vỡ thành mảnh |
| `fx_bat_tran` (m_4 Băng Tinh Vẫn Lạc) | 560×560 | 14 | 14 | 1,0 s | thường | vùng sương giá r=200 (vòng + gai viền + sương trôi = làm chậm); 20 tinh thể rơi chéo 62° từ trên-trái, so le f0–9; khi chạm: tinh thể cắm xiên, gai băng trồi, chớp, mảnh vỡ, sương |
| `fx_phu_chu` (m_basic Băng Châm) | 96×48 | 4 | 12 | lặp | ADD | mũi băng hướng +x, mũi ở x≈80; vệt sáng và hạt chạy lặp phía sau |

## Kiểm tra (`preview/checks.json`)
- Mép ô: alpha lớn nhất = 0 ở cả 5 file.
- Alpha trung bình mỗi frame:
  - lớn nhất 0,14 (bat_tran), dưới ngưỡng 0,35;
  - hiệu ứng thân (hoi_xuan) ≤ 0,11.
- Bề rộng sheet lớn nhất 7840 (bat_tran), dưới 8192.
- Màu: 5–9 màu mỗi file, đều thuộc dải băng (+ 3 màu hồi máu ở hoi_xuan).
