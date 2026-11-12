# Sử Ký — Định dạng dữ liệu nhiệm vụ

Dữ liệu nằm ở `server/content/su_ky/` (KHÔNG để trong `server/data/`: thư mục đó là dữ liệu lúc chạy và bị gitignore).
Nguồn nội dung: `docs/su_ky/A_…E_*.md` (mỗi dòng sự kiện = NV nhiệm vụ, mỗi bước trong cột **Kiểu NV** = 1 nhiệm vụ).
Server đọc file lúc khởi động (việc lập trình T1 trong `art/su_ky/GODOT_TASKS.md`).

## 1. Cấu trúc thư mục

```
server/content/su_ky/
  quests/<năm>.tsv        # mỗi năm 1 file nhiệm vụ
  codex/<năm>.md          # trang Sử Ký của năm
  reg/<phần>/npcs.tsv     # NPC cần đặt (mỗi agent 1 thư mục <phần>, gộp sau)
  reg/<phần>/items.tsv    # vật phẩm nhiệm vụ
  reg/<phần>/points.tsv   # điểm reach/defend
  reg/<phần>/escorts.tsv  # đối tượng hộ tống
  reg/<phần>/choices.tsv  # câu hỏi choose
  reg/<phần>/nodes.tsv    # node khai thác mới (nếu có)
```

**TSV:** UTF-8, phân cách bằng **TAB**, dòng đầu là tên cột, không có dấu ngoặc kép bao quanh ô. Trong ô không được có TAB hay xuống dòng. Ô trống để rỗng.

## 2. `quests/<năm>.tsv` — 19 cột theo đúng thứ tự

| # | Cột | Ý nghĩa |
|---|---|---|
| 1 | `id` | Nhiệm vụ cũ: **giữ nguyên mã** (`q1`, `q2_04`, `sp4_1`…). Nhiệm vụ mới: `s<năm>_<sự kiện 2 số>_<bước>` — ví dụ `s190_03_2` = năm 190, sự kiện e190_03, bước 2 |
| 2 | `year` | Năm |
| 3 | `event` | Mã sự kiện trong file A–E (`e190_03`) |
| 4 | `type` | `chinh_su` · `than_binh` · `da_su` |
| 5 | `name` | Tên nhiệm vụ (ngắn, ≤ 6 chữ) |
| 6 | `npc` | Mã nhân vật giao (và nhận trả). NPC cũ giữ mã cũ (`luu_bi_qt`, `tao_thao`…). Nhân vật mới: tên không dấu, nối `_` (`chung_do`, `phap_chinh`). Cùng người ở nhiều map vẫn một mã; vị trí ghi ở `reg/npcs.tsv` |
| 7 | `kind` | `talk` · `kill` · `collect` · `gather` · `craft` · `reach` · `escort` · `defend` · `duel` · `choose` |
| 8 | `target` | talk → mã NPC · kill/duel → mã quái · collect/craft → mã vật phẩm · gather → mã node · reach/defend → mã điểm `pt_…` · escort → mã `esc_…` · choose → mã `ch_…` |
| 9 | `count` | kill/collect/gather: số lượng · defend: số giây (60–180) · còn lại: 1 |
| 10 | `map` | Map nơi làm nhiệm vụ (mã hoặc biến thể `map@x` trong `00_DANH_MUC.md`) |
| 11 | `scene` | `1` = chạy trong cảnh (bản sao, quái theo cấp người chơi), rỗng = map thường |
| 12 | `lv` | Cấp yêu cầu. Theo bảng cấp `00_DANH_MUC.md` mục 2 và cấp ghi ở tiêu đề năm trong file A–E; tăng dần trong năm |
| 13 | `prereq` | Mã nhiệm vụ phải xong trước (xem mục 4). Rỗng = không cần |
| 14 | `rk` | Kiểu thưởng: `talk` · `normal` · `elite` · `boss` · `side` · `repeat`. Nhiệm vụ cũ trong `data.rs` có EXP/vàng ghi tay thì dùng `fixed:<exp>:<vàng>` |
| 15 | `items` | Thưởng thêm: `ma×số;ma×số` (ví dụ `ruong_p1×1;binh_hp2×10`). Rỗng = chỉ EXP + vàng |
| 16 | `faction` | Chỉ dòng `than_binh`: áo lính người chơi khoác — `han` · `vien` · `tao` (cả Ngụy) · `ngo` · `thuc` · `tan` · `luong` (Tây Lương/Mã) · `man` (Nam Man) |
| 17 | `desc` | **Lời giao** — câu NPC nói khi giao (1–3 câu, xưng hô hợp vai: ta/ngươi, huynh/đệ…) |
| 18 | `done` | **Khi trả** — câu NPC nói khi trả; nếu người nói khác NPC giao thì mở đầu bằng `(Tên) ` như bảng cũ |
| 19 | `lines` | Hội thoại thêm khi trả (khoảnh khắc lớn kể bằng lời, nhiều người nói): `ma_npc: câu || ma_npc: câu`. Rỗng nếu không cần |

**Nhiệm vụ lặp lại:** `rk=repeat`, hoặc id bắt đầu bằng `qd` (kể cả khi `rk=fixed:…`, ví dụ `qd1`) — server coi là lặp lại.
**Mã thưởng cũ `kill`** trong `gd2.rs` ghi là `normal` (cùng mức thưởng).
**Nhiệm vụ phụ/lặp lại cũ** (`sp…`, `qd…`) không có prereq thì để ngoài tuyến chính; sự kiện mới nối vào nhiệm vụ Chính sử chính, không nối vào sp/qd.

Mỗi năm, **nhiệm vụ cuối của tuyến Chính sử** mở trang Sử Ký: thêm `codex=sk_<năm>` vào cuối cột `items` (ví dụ `ruong_p2×1;codex=sk_190`).

## 3. Quy tắc nội dung

- **Không có NPC chiến đấu, không đi cùng.** Người chơi tự làm. Tướng phe mình chỉ giao/trả. Khoảnh khắc lớn của tướng kể ở `done`/`lines`.
- **Thân binh** (`than_binh`): luôn `scene=1`, có `faction`.
- **Dã sử** (`da_su`): `rk=side` (trừ bước talk dùng `talk`).
- **Chính sử** (`chinh_su`): `rk` theo việc — talk → `talk`, giết thường/thu thập → `normal`, giết tinh anh → `elite`, giết boss → `boss`.
- **Số lượng kill:** thường 15–30 (map thường), 8–15 (trong cảnh); tinh anh/boss: 1. collect: 8–12.
- **Cảnh theo Diễn nghĩa.** Văn phong tiếng Việt dễ đọc, câu ngắn, đúng vai. Không bịa sự kiện. Không âm dương/thái cực.
- **Nhiệm vụ cũ** (mã `q…`, `sp…`, `qd…` ghi ở cột Ghi chú file A–E): **chép đúng** tên, NPC, kind, target, count, lv, prereq, items, desc, done từ `server/src/data.rs` (hàm `quests_init`/`self.quest(...)`) và `server/src/data/gd2.rs` (`self.q(...)`). Chỉ thêm year, event, type, map. Không sửa lời.
- Mỗi sự kiện phải có **đúng số NV** như file A–E, và các bước đúng thứ tự cột Kiểu NV.

## 4. Chuỗi nhiệm vụ (`prereq`)

- Trong một sự kiện: bước n cần bước n−1.
- Bước đầu của sự kiện **Chính sử**: cần bước cuối của sự kiện Chính sử ngay trước (kể cả năm trước). Tuyến Chính sử là một chuỗi liền từ `q1` đến hết năm 280.
- Bước đầu của sự kiện **Thân binh / Dã sử**: cần bước cuối của sự kiện Chính sử gần nhất đứng **trước** nó trong cùng năm (nếu sự kiện đó đứng đầu năm thì cần bước cuối Chính sử của năm trước).
- Nhiệm vụ cũ giữ `prereq` cũ, trừ khi chuỗi mới bắt buộc phải nối (ghi rõ lý do trong báo cáo).

## 5. File đăng ký (`reg/<phần>/…`), mỗi file có dòng tên cột

| File | Cột |
|---|---|
| `npcs.tsv` | `id` · `name` (tên hiển thị) · `title` (danh xưng) · `map` · `role` (`giao_nv`/`nguoi_dan`/`tu_binh`…) · `years` · `note`. Mỗi cặp (id, map) một dòng. Bỏ qua NPC đã có trong game |
| `items.tsv` | `id` · `name` · `desc` (1 câu) · `source` (quái rơi / node / NPC đưa) · `icon_lot` (mã ảnh lô L8 trong file A–E nếu có) |
| `points.tsv` | `id` (`pt_<map>_<tên>`) · `map` · `desc` (vị trí trên map, mô tả để đặt) |
| `escorts.tsv` | `id` (`esc_…`) · `who` (dân/xe lương/thuyền…) · `map` · `from` · `to` · `note` |
| `choices.tsv` | `id` (`ch_…`) · `question` · `options` (các đáp án cách nhau ` || `, đáp án đúng có `*` ở đầu) · `explain` (1 câu giải thích khi chọn sai) |
| `nodes.tsv` | `id` · `name` · `map` · `item` (vật phẩm cho ra) |

## 6. `codex/<năm>.md`

```
# <năm> — <tên chương>
<Sử thật: 4–8 câu, kể ngắn gọn chuyện năm đó, ai làm gì, vì sao.>

**Diễn nghĩa kể khác:** <chỉ khi có; 1–3 câu>

**Nhân vật:** <tên, tên, …>
```
