class_name Pal
extends RefCounted
## Bảng màu chính — docs/STYLE_GUIDE.md §6. MỌI màu trong game lấy từ đây, không dùng màu tuỳ tiện.
## Bóng (shadow) và highlight được suy ra bằng shade()/hi() theo §5.

# --- Da, tóc, viền
const OUTLINE := Color("2A1A12")
const SKIN := Color("F2C9A0")
const SKIN_DARK := Color("D9A27A")
const SKIN_RED := Color("C8553D")  # Quan Vũ
const SKIN_TAN := Color("8C5A3C")  # Trương Phi
const HAIR_BLACK := Color("2B2321")
const HAIR_GREY := Color("D8D2C4")

# --- Hệ / phe: [chính, phụ, kim loại/nhấn]
const CHIEN := [Color("B8322A"), Color("6B3A22"), Color("C9873A")]
const MUU := [Color("EFE8D8"), Color("3A6EA5"), Color("E8C547")]
const CUNG := [Color("3E8E4E"), Color("8A5A34"), Color("A0703A")]
const HAN := [Color("2E8B57"), Color("1F4E5F"), Color("D4A537")]
const KHAN_VANG := [Color("E0B23A"), Color("7A5230"), Color("B9A27E")]
const SON_TAC := [Color("6E6A62"), Color("5A4632"), Color("8E3B32")]
const BOSS := [Color("E0B23A"), Color("A87B2E"), Color("C9962A")]
const BOSS_EYE := Color("E5352B")

# --- Thú
const RABBIT := Color("B98A5E")
const RABBIT_BELLY := Color("EAD7BD")
const WOLF := Color("7F8287")
const WOLF_BELLY := Color("C7C3BA")
const WOLF_EYE := Color("F2C230")
const HORSE_NAU := Color("8A5A34")
const HORSE_O := Color("2B2A30")
const HORSE_O_SHEEN := Color("4A5A78")
const XICH_THO := Color("C2321F")
const FLAME_A := Color("FF8A2A")
const FLAME_B := Color("FFD34D")

# --- Môi trường
const GRASS := [Color("7DB35A"), Color("6AA04B"), Color("8FC266")]
const DIRT := Color("C9A66B")
const PAVING := Color("B7AFA0")
const WATER := Color("4FA3C7")
const WATER_WAVE := Color("8FD0E6")
const FOREST := Color("5E8F45")
const PEACH := Color("F4A6B8")
const HILL := Color("A89A7E")
const MINE := Color("8C8579")
const CAMP := Color("C8A866")
const ROOF := Color("4F6B7A")
const WOOD_WALL := Color("8A5A34")
const EARTH_WALL := Color("D8C3A0")

# --- VFX theo nguyên tố: [lõi, chính, viền tối]
const FX_FIRE := [Color("FFF1B0"), Color("FF7A2A"), Color("B8321A")]
const FX_LIGHTNING := [Color("FFFFFF"), Color("8FD3FF"), Color("3A6EA5")]
const FX_ICE := [Color("FFFFFF"), Color("8FD3FF"), Color("3A6EA5")]  # Băng (Quân Sư, bộ skill v2)
const FX_JADE := [Color("F0FFE0"), Color("7EE07E"), Color("3E8E4E")]  # tên lục ánh vàng (Cung Thủ, bộ skill v2)
const FX_HEAL := [Color("F0FFE0"), Color("7EE07E"), Color("2E8B57")]
const FX_BUFF := [Color("FFF6C8"), Color("FFD34D"), Color("C9873A")]
const FX_WIND := [Color("E8FFFF"), Color("6FE3FF"), Color("2A8FA8")]
const FX_ARRAY := [Color("F4E6FF"), Color("B36BFF"), Color("5A2E8F")]
const FX_PHYS := [Color("FFFFFF"), Color("FFE2B0"), Color("C9873A")]
const FX_EARTH := [Color("F3DFA8"), Color("C9A35A"), Color("6B4A22")]

# --- Độ hiếm
const RARITY := [Color("E8E4D8"), Color("5FC95F"), Color("4AA3FF"), Color("B36BFF"), Color("FF9A2E")]

# --- UI
const UI_WOOD := Color("5A3A22")
const UI_WOOD_LIGHT := Color("8A5A34")
const UI_PAPER := Color("EAD9B5")
const UI_INK := Color("2A1A12")
const UI_GOLD := Color("D4A537")
const UI_PANEL := Color(0.1176, 0.0863, 0.0706, 0.9)  # #1E1612 @ 90%
const UI_PANEL_SOLID := Color("1E1612")
const UI_HP := Color("D9433A")
const UI_MP := Color("3A7FD9")
const UI_EXP := Color("E8C547")
const UI_LOCKED := Color("6E6A62")
const UI_TITLE := Color("FFD34D")  # tiêu đề trên nền tối, viền OUTLINE
const UI_TEXT := Color("EAD9B5")  # chữ trên nền tối = giấy cổ
const UI_TEXT_DIM := Color("B9A27E")
const UI_GOOD := Color("5FC95F")
const UI_BAD := Color("D9433A")
const UI_INFO := Color("8FD3FF")

const OUTLINE_W := 3.0
const FOOT_SHADOW := Color(0.1647, 0.102, 0.0706, 0.35)  # OUTLINE, mờ


## Tông bóng: xoay hue ~15° về phía tím (lạnh) hoặc đỏ (ấm), giảm sáng ~25% (§5).
static func shade(c: Color) -> Color:
	var h := c.h
	var shift := 15.0 / 360.0
	if h > 0.17 and h < 0.75:
		h += shift  # lục/lam -> về tím
	elif h <= 0.17:
		h -= shift  # vàng/cam/đỏ -> về đỏ
	else:
		h += shift  # tím/hồng -> về đỏ (vòng qua 1.0)
	h = fposmod(h, 1.0)
	return Color.from_hsv(h, min(1.0, c.s * 1.08 + 0.03), c.v * 0.75, c.a)


## Highlight nhỏ (chỉ dùng cho kim loại, tóc, mắt).
static func hi(c: Color) -> Color:
	return c.lerp(Color(1, 0.97, 0.88), 0.45)


static func cls_colors(cls: String) -> Array:
	match cls:
		"muu":
			return MUU
		"cung":
			return CUNG
	return CHIEN


## Màu độ hiếm từ hex item (server gửi màu theo độ hiếm). Nếu không khớp bảng, chọn màu gần nhất.
static func rarity_of(hex) -> Color:
	if not (hex is String) or hex == "":
		return RARITY[0]
	var c := Color.from_string(hex, RARITY[0])
	var best: Color = RARITY[0]
	var bd := 99.0
	for r in RARITY:
		var d: float = abs(r.r - c.r) + abs(r.g - c.g) + abs(r.b - c.b)
		if d < bd:
			bd = d
			best = r
	return best
