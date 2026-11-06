# Icon kỹ năng v2: trạng thái

Tốn 36 credit K2 (`skill_v2-icon`, ngân sách 40). Đã gọi `nano-banana-pro` 4 lần × 9:
- `raw/chien_v1.png`, `raw/muu_v1.png`, `raw/cung_v1.png`: lưới 3×2 cỡ 4:3, nền magenta. Ảnh tham chiếu là `icons/source/raw/skills_v1.png` và `vfx2/ref_*.png`.
- `raw/cung_v2.png`: vẽ lại `k_2` và `k_3`. Bản v1 có `k_2` quá dày, `k_3` trông như cục bột.

Prompt nằm trong `prompts/`. Dựng icon bằng `make_v2.py`:
- dùng lại `disc`/`finish` của `art/icons/make_icons.py`;
- thêm đĩa hệ "Băng" và "Lục";
- bảng màu có thêm màu hệ mới, bỏ các tông tím;
- thu hình vừa theo bán kính.

Ảnh xem trước tạo bằng `preview.py`.

Thay 14 file `client/assets/sprites/skill_<id>.png` (96×96): `c_1..c_4`, `m_basic`, `m_1..m_4`, `k_basic`, `k_1..k_4`.
- Không đổi `c_basic`.
- Icon cũ để trong `old/`.

| id | nguồn (tờ, cột, hàng) |
|---|---|
| c_1 | chien_v1 (1,1) |
| c_2 | chien_v1 (1,0) |
| c_3 | chien_v1 (2,1) |
| c_4 | chien_v1 (0,1) |
| m_1 | muu_v1 (0,0) |
| m_2 | muu_v1 (1,0) |
| m_3 | muu_v1 (2,0) |
| m_4 | muu_v1 (0,1) |
| m_basic | muu_v1 (1,1) |
| k_1 | cung_v1 (0,0) |
| k_2 | cung_v2 (1,0) |
| k_3 | cung_v2 (1,1) |
| k_4 | cung_v1 (0,1) |
| k_basic | cung_v1 (1,1) |

Đã soát: không còn tông tím, không có `#5A2E8F`.

Điểm chưa ưng:
- `k_3`: bóng cung thủ xanh đậm trên đĩa xanh đậm, độ tương phản thấp.
- `k_1`: vệt sáng lục không có viền tối.
- `m_4`: ở 48 px thành nhiều mảnh nhỏ.

XONG
