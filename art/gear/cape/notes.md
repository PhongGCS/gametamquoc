# Áo choàng P1–P4 (dùng chung mọi hệ / giới) — 2026-11-06

**Credit (key 2, sổ `K2:cape`): 15/150** — gồm phác nano up 3, phác nano side 3 (không dùng) và pro up 9.

## Giao (client/assets/sprites, bản 1x)
- `cape_p<1-4>_<down|side|up>.png`: ô 64×64, điểm neo `anchor` = tâm cổ áo, ghi trong `cape_p<n>_<dir>.json`. Neo theo hướng: down (32,7), up (32,7), side (46,7) — side loe sang trái.
- `icon_cape_p<1-4>.png` (64×64): cắt từ ảnh nhìn từ sau. Hướng down chỉ thấy mặt lót tối và bị người che, nên không đọc được ở cỡ icon.
- `art/gear/cape_anchor.json`, luồng chính chép vào client:
  - phủ 6 hero (chien / muu / cung × nam / nu) × 3 hướng × 9 hàng animation, tổng 792 frame;
  - mỗi frame gồm `x, y` = điểm cổ gắn THÂN (xương body · vị trí nghỉ của xương head, ô 1x) và `m` = ma trận 2×2 của xương body (xoay, co giãn thở / nhún / ngã);
  - nội suy: ô = (x, y) + m · (điểm ảnh − anchor).

**Thứ tự vẽ (ghi trong `cape_anchor.json`):**
- **down / side:** áo choàng VẼ TRƯỚC TIÊN, rồi đến sheet giáp → vũ khí → fg → mũ / tóc.
- **up:** sheet giáp → vũ khí → fg → ÁO CHOÀNG → mũ / tóc. Nhìn từ sau, áo che lưng và che cả vũ khí đang ở sau lưng; mũ / tóc đè lên cổ áo.

## Màu theo phẩm
- P1: vải nâu sờn, gấu rách, có miếng vá.
- P2: da đỏ nâu, đinh đồng ở cổ.
- P3: đỏ sẫm, viền đỏ thẫm.
- P4: lam đậm, viền đồng.

## Cách làm (`tools/cape.py`, `tools/cape_anchor.py`, `tools/cape_icon.py`)
1. Meshy pro vẽ 4 áo choàng nhìn từ sau trên 1 ảnh (`raw/cape_up_v1.png`, prompt trong `prompts/`).
   - Ảnh phác side bị vẽ chính diện nên không dùng; hướng side dựng từ ảnh up.
2. **up:** rộng 34 px, cao 38 px (tới bắp chân).
3. **down:** ảnh up lật ngang, tối ×0,72 để thành mặt lót; rộng 54 px, cao 44 px, để vạt loe ra hai bên và lộ dưới gấu, sau người.
4. **side:** ép ảnh up thành dải 14 px, vạt dưới loe ra sau 23 px; điểm neo gần mép phải, nên dải áo nằm sau gáy.
5. Thu về @2x, viền ngoài 2 px, ép màu §6, ra 1x.

## Kiểm tra
- 0 màu ngoài §6 (24 file 1x + @2x); không ảnh nào chạm mép ô.
- `preview_capes.png`: hàng = hero × phẩm × hướng, cột = idle#0, walk#2, attack#4, die#5, ride_walk#2. Các bộ ghép thử:
  - chien_nam với giáp P3 + mũ;
  - muu_nam, cung_nam với giáp P1 + khăn;
  - chien_nu, cung_nu với giáp P1;
  - muu_nu với sheet cũ (lúc chạy chưa có giáp P1 nữ).
- `preview/cape_<hero>_p<n>_<dir>_walk.gif` (9 GIF). Vai khớp ở mọi tư thế, kể cả lúc ngã và lúc cưỡi ngựa; không hở khe.

## Cần AD xem
- **Hướng side:** chỉ lộ dải vạt sau lưng (khoảng 6–10 px), vì áo vẽ sau sheet.
- **Hướng up cần sheet giáp có đầu tách lớp.** Với sheet hero cũ (đầu vẽ liền), cổ áo đè lên chân tóc khoảng 2 px.
- **Dùng chung một cỡ cho cả 6 hero** (chibi cùng cao 96 px). `cape_anchor.json` chưa có hệ số co theo vai từng hero.
