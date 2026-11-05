# Giáp P2 Bì Giáp — Quân Sư nam + nữ (`muu_nam`, `muu_nu`), nhánh P2-muu

Ngày 2026-11-06. Theo `KE_HOACH_TRANG_BI.md` §2.1, quy tắc chung `art/gear/BRIEF_DOT1.md`.
**Credit theo sổ** (key 2, `K2:P2-muu`): **57/70**.
- Nam: 1 phác nano-banana (3) + 3 nano-banana-pro (27).
- Nữ: 3 nano-banana-pro (27), không phác; ref2 là ảnh pro hướng down của nam P2.
- Không phải làm lại ảnh nào.

## Giao (bản 1x đã chép vào `client/assets/sprites/`)

| File | Nội dung |
|---|---|
| `hero_muu_nam_p2_{down,side,up}.png`, `hero_muu_nu_p2_*` | Sheet giáp, cùng lưới hero cũ (768×1152, 9 hàng × 6 ô 128, pivot 64,119). Đầu chỉ có mặt, không vũ khí. |
| `helm_muu_p2_*` (nam), `helm_muu_p2_nu_*` (nữ) | Lớp mũ da P2: mũ/búi da đinh đồng, đai lam, gồm cả tóc lộ quanh mũ (như lớp khăn P1). |
| `hero_muu_nam_p2_fg_*`, `hero_muu_nu_p2_fg_*` | Lớp đè vũ khí (khối mask trùm cả quạt lẫn trượng). |

- Lớp tóc khi không đội mũ dùng chung `hair_muu_nam_*` / `hair_muu_nu_*` đã có. Không xuất lại.
- Thứ tự vẽ như M0: sheet → (mũ/tóc nếu `helm_over_weapon` = false) → vũ khí → fg → (mũ/tóc nếu true).
- Mục cho `sprites.json`: `nam/sprites_entries.json`, `nu/sprites_entries.json`, để luồng chính gộp.

Ảnh duyệt:
- `nam/preview_p2_muu_nam.png`, `nu/preview_p2_muu_nu.png`: 3 hướng × idle / walk / attack / cast / die / ride_walk, cầm quạt P2 của nhánh A. Có cột hero cũ và hàng minh hoạ các lớp.
- `nam/preview_overlay_p2.png`, `nu/preview_overlay_p2.png`: viền sheet cũ (đỏ) chồng lên sheet mới, có vạch y=119 và pivot.
- `nam/preview/*.gif`, `nu/preview/*.gif`.

## Thiết kế P2
- Áo dài nho sinh trắng ngà, ngoài khoác áo giáp da thuộc đỏ nâu (#8C5A3C / #6B3A22) che ngực và bụng.
- Phần da: vai da tròn nhỏ, bao tay da, đinh đồng (#C9873A). Thắt lưng da có khoá đồng.
- **Viền lam** (#3A6EA5) ở cổ áo, cổ tay và gấu áo; mép da viền dây lam. Đây là màu nhận diện hệ muu.
- Mũ da cứng nhỏ giữ búi tóc, vòng đinh đồng và đai lụa lam. Mặt, tai, chân tóc trước để lộ.
- Prompt: `{nam,nu}/source/prompts/`. Raw + task id: `{nam,nu}/source/raw/`.

## Cách làm
Công cụ chép từ nhánh B-muu (nam) và D-muu_nu (nữ), đổi sang phẩm `p2`:
- `{nam,nu}/tools/`: `prep`, `split`, `layers`, `fg`, `preview`, `build_all.sh`;
- `{nam,nu}/specs/`: 7 biến thể (`face`, `full`, `hair`, `fan`, `maska`, `maskb`, `maskhi`), có `crop_full`, `fig_h` / `feet_y` theo ảnh rig gốc;
- `RIG_GODOT` riêng cho từng hero.

Các bước:
1. **Căn khung:**
   - nam: tỉ lệ 1,00, không dời; IoU thân 0,988 / 0,952 / 0,978.
   - nữ: down 1,00, side 0,97 (đầu vẽ hơi nhỏ), up 1,00; IoU thân 0,986 / 0,953 / 0,986.
2. **Nữ hướng down:** giày P2 vẽ thấp hơn gốc nên đáy idle ra y=120. Đã dời ảnh nguồn lên 5 px, đáy về y=119.
3. **Chỉnh tông:** chỉ tăng viền lam. Da thuộc và trắng ngà để nguyên; khi ép màu §6 vẫn ra nâu đỏ/đồng.
4. **Lấy lớp:** mũ/tóc theo hiệu ảnh, lớp fg theo 3 bản render mask. Render Godot tuần tự, không lượt nào treo.

## Kiểm tra (đo bằng máy)
- **§10 và đáy:** 0 màu ngoài bảng §6 ở mọi file 1x và @2x. Không file giao nào chạm mép. Đáy idle y = 119 ở cả 3 hướng, cả 2 hero.
  - Chỉ các biến thể mask (không giao) chạm mép ở side/die.
- **IoU Godot/Python:**
  - nam ≥ 0,9986;
  - nữ ≥ 0,9970, thấp nhất ở hướng side. Đây là lệch lấy mẫu ở vài frame nhỏ, không thấy bằng mắt.
- **Ghép lại lệch ở 1x** (chỉ ở mép khử răng cưa):
  - nam: down 184 / 180 px, side 287 / 278 px, up 119 / 145 px;
  - nữ: down 200 / 173 px, side 257 / 175 px, up 165 / 167 px.
- **Chồng lên sheet cũ:**
  - Tâm thân lệch 0–2,3 px ở idle, walk, die.
  - Riêng attack hướng side lệch 5–8 px, và IoU idle khoảng 0,92. Lý do: sheet cũ có quạt to, sheet giáp mới không vũ khí, nên vòng quạt cũ bị tính vào thân.
  - Nhìn ảnh chồng thì thân, đầu, chân bám đúng viền cũ; pivot không đổi.

## Cần AD xem
- **Hướng up:** mũ da nhỏ trên búi tóc khá kín đáo. Nhìn từ sau chủ yếu thấy tóc đen và mảng da sau lưng.
- **Nữ hướng side:** đầu vẽ hơi nhỏ hơn hero gốc. Căn theo thân nên đầu nằm thấp hơn khoảng 2 px ở 1x; khi ghép mũ/tóc vẫn liền.
- **Ống tay bản P2 hẹp hơn áo trắng gốc** vì có bao tay da. Khi vung quạt, ống tay không còn xoè rộng như cũ.
