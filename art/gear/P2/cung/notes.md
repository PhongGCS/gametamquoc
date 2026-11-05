# Giáp P2 Bì Giáp — Thần Xạ nam + nữ (`cung_nam`, `cung_nu`), nhánh P2-cung

Ngày 2026-11-06. Quy trình theo `art/gear/BRIEF_DOT1.md`. Tool / spec chép từ `gear/B/cung` (nam) và `gear/D/cung_nu` (nữ), đổi p1 → p2.
Mỗi hero một thư mục: `nam/`, `nu/`. Chạy lại toàn bộ: `run_all.sh <nam|nu>`. Riêng các biến thể mask phải render bằng Python (xem mục Render).

## Credit (key 2, theo sổ): 66 / 70

| Ảnh | Model | Credit |
|---|---|---|
| Phác nam down | nano | 3 |
| Nam down / side / up v1 | pro ×3 | 27 |
| Nam up **v2** (làm lại: hở tóc đen sau gáy) | pro | 9 |
| Nữ down / side / up (ref2 = ảnh pro nam cùng hướng, không phác) | pro ×3 | 27 |

## Giao (client/assets/sprites, 1x)

| File | Nội dung |
|---|---|
| `hero_cung_{nam,nu}_p2_{down,side,up}.png` | Sheet giáp P2: áo giáp lá da nâu đỏ, đinh đồng, viền **xanh lá**. Đầu chỉ còn mặt. Ống tên thuộc sheet giáp. |
| `helm_cung_p2_{dir}.png` (nam) / `helm_cung_p2_nu_{dir}.png` (nữ) | Mũ da có vòng đinh đồng, viền xanh lá. Mũ nam hướng up có miếng che gáy. |
| `hero_cung_{nam,nu}_p2_fg_{dir}.png` | Bộ phận đè lên vũ khí, dùng được cho cả cung và nỏ. |

- Lớp tóc khi không đội mũ dùng lại `hair_cung_nam_*` / `hair_cung_nu_*` có sẵn, không xuất lại.
- Mục cần thêm vào `sprites.json`: `sprites_entries.json` (18 mục).

Ảnh duyệt:
- `nam/preview_cung_nam_p2.png`, `nu/preview_cung_nu_p2.png`: cầm cung P2.
- `*/preview_overlay_cung_*_p2.png`: chồng lên sheet cũ.
- `*/preview/*.gif`

## Điểm khác so với P1
- **`split.py` ([nam/tools/split.py](nam/tools/split.py), [nu/tools/split.py](nu/tools/split.py)):**
  - không còn vùng EXTRA, vì mũ da không có đuôi;
  - thu mũ quanh giữa đáy mũ, phần mũ cũ lộ ra thì xoá sạch:

    | | down | side | up |
    |---|---|---|---|
    | Nam | 100% | 92% (427 → 393 px) | 85% (436 → 372 px), bỏ 2 tai lơ lửng cạnh mũ như M0 |
    | Nữ | 100% | 92% | 100%, vì mũ chỉ rộng 382 px, đã hẹp hơn vai 398 px; thu nhỏ còn làm lộ thêm tóc |

  - bỏ các mảnh sót của mũ cũ còn nằm rời: mảnh mảnh, mảnh nhỏ dưới 400 px, mảnh lơ lửng ở nửa trên đầu, và mép mờ (alpha ≤ 40) không sát phần đã giữ.
- **Nam hướng side, ảnh pro vẽ chân đứng thẳng** nên đáy thấp hơn gốc chân 15 px. Mình **chỉ nén dọc vùng chân** (y ≥ 990, từ 1126 về 1111); thân và đầu giữ nguyên chỗ để khớp đa giác rig. Lý do: dời cả ảnh lên thì thân lệch 15 px.
- **Bản xem trước (`*p2bow`) cầm cung P2** của nhánh A: `grip_frac` 0,50, `height_frac` 0,55.
  - Phép đo cũ/mới dùng thêm biến thể `*p2bowold` (cầm cung gốc như sheet cũ), chỉ render Python, chỉ để đo, không giao.
  - Nếu đo bằng cung P2 thì hình và điểm cầm khác làm số lệch tâm bị đội lên (2–4 px).

## Render
- 4 biến thể đầu (`p2`, `full`, `hair`, `bow`) render bằng **Godot**.
- **Các biến thể mask** (`maska`, `maskb`, `maskonly`, của cả nam và nữ) cùng `bowold` render bằng **Python** (`frames_py`):
  - Lượt Godot đầu của các mask lỗi vì thiếu `work/rgba/mask_{a,b}.png` (đã chép lại từ nhánh B/D). Các container hero-rig-render của lượt đó **vẫn còn chạy**; mình không có quyền dừng.
  - Đã chạy lại tuần tự bằng Python. `post.py` đọc frame 4x của mask từ `godot/frames_py` (`PY_ONLY`).
  - Python và Godot khớp IoU ≥ 0,9987 ở các biến thể còn lại.
  - Bản mask nội bộ chạm mép phải ở `side/cast#5` (như nhánh B). Bản này không giao.

## Kiểm tra (đo bằng máy)

| | Nam | Nữ |
|---|---|---|
| Màu ngoài §6 (1x, @2x, mọi lớp kể cả fg) | 0 | 0 |
| Chạm mép / mảnh rời ở sheet giao | không | không |
| Đáy idle y | 119 cả 3 hướng | 119 cả 3 hướng |
| Cao idle khi có mũ (down / side / up) | 94 / 91 / 88 px | 98 / 96 / 97 px |
| IoU Godot / Python | ≥ 0,9991 | ≥ 0,9987 |
| Ghép lại, 1x (mép khử răng cưa) | lệch 99–246 px | lệch 110–352 px |

Thân cũ/mới (phần y ≥ 70, đo với bản cầm cung gốc):

| Hero / hướng | Lệch tâm TB | Lệch tâm max | IoU TB |
|---|---|---|---|
| Nam down | 0,10 | 0,23 | 0,990 |
| Nam side | 0,76 | 1,36 | 0,938 |
| Nam up | 0,39 | 3,70 | 0,980 |
| Nữ down | 0,08 | 0,33 | 0,990 |
| Nữ side | 0,14 | 0,67 | 0,990 |
| Nữ up | 0,22 | 0,93 | 0,986 |

- Nam up lệch 3,70 px **chỉ ở hàng `die`**: lúc nằm, đầu rơi vào vùng đo, và mũ khác hình búi tóc cũ. Các hàng khác lệch ≤ 0,4 px.
- Nam side IoU thân thấp hơn vì chân đứng thẳng thay vì sải bước. Mỗi chân vẫn nằm gọn trong đa giác của nó.

## Cần AD xem
- **Nữ hướng up:** AI vẫn vẽ một mảng tóc đen dưới mũ quanh bím, dù prompt yêu cầu che kín. Không còn credit trong ngân sách nhánh để làm lại (còn 4).
- **Nam hướng up:** mũ có miếng che gáy nhìn từ sau thành một khối da lớn trên vai. Không còn tóc đen, nhưng đầu trông như đội mũ trùm.
- **Nam hướng side:** chân đứng chụm, kém tự nhiên hơn bản cũ (sải bước), do ảnh pro vẽ như vậy.
