extends Control
## Nút tròn đa điểm chạm (bấm được cùng lúc với joystick). Có lớp phủ hồi chiêu, trạng thái khoá / mờ.

signal pressed_down
signal released

var text := ""
var sub := ""  # chữ nhỏ dưới (vd "Lv3", số lượng)
var sub_size := 13  # cỡ chữ dòng dưới (bình máu: 18 cho dễ đọc số lượng trên điện thoại)
var sub_color := Color(0, 0, 0, 0)  # a = 0 → màu mờ mặc định
var accent: Color = Pal.UI_GOLD
var cd_frac := 0.0  # 0..1 phần còn lại của hồi chiêu
var cd_text := ""
var locked := false
var dim := false
var held := false
var font_size := 18
var icon: Texture2D = null  # skill_<id>.png nếu có
var hotkey := ""  # số phím tắt ở góc trên-trái (thanh kỹ năng 1–4)
var badge := ""  # chữ nhỏ góc trên-phải (vd "A" = ô bật AUTO)
var glow := false  # viền sáng khi sẵn sàng / AUTO đang bật
var sub_below := false  # kiểu caption: `sub` vẽ dưới nút (AUTO / PK) thay vì góc
var caption := false  # nút tiện ích: icon phía trên + chữ nhỏ dưới, `sub` thành nhãn góc dưới-phải (vd bình "x7", PK "BẬT")
var _touch := -1


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP


func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	if event is InputEventScreenTouch:
		if event.pressed and _touch == -1 and _inside(event.position) and not (G.hud and G.hud.has_method("blocks_touch") and G.hud.blocks_touch(event.position)):
			_touch = event.index
			held = true
			pressed_down.emit()
			queue_redraw()
			get_viewport().set_input_as_handled()
		elif not event.pressed and event.index == _touch:
			_touch = -1
			held = false
			released.emit()
			queue_redraw()


func _inside(screen_pos: Vector2) -> bool:
	var local := get_global_transform_with_canvas().affine_inverse() * screen_pos
	var r := size.x / 2
	return local.distance_to(size / 2) <= r + 6


func _draw() -> void:
	var c := size / 2
	var r: float = min(size.x, size.y) / 2 - 3
	if caption and icon != null:
		_draw_caption(c, r)
		return
	var btn_tex := UI.ui_tex("ui_skill_btn")
	if btn_tex != null:
		_draw_tex(btn_tex, c)
		_draw_overlay(c, r)
		return
	draw_circle(c, r + 3, Pal.OUTLINE)
	var bg := Pal.UI_WOOD if not held else Pal.UI_WOOD_LIGHT
	if locked:
		bg = Pal.shade(Pal.UI_LOCKED)
	draw_circle(c, r, Color(bg, 0.92))
	draw_circle(c - Vector2(r, r) * 0.08, r * 0.86, Color(Pal.UI_WOOD_LIGHT if not locked else Pal.UI_LOCKED, 0.35))
	draw_arc(c, r, 0, TAU, 40, Pal.UI_GOLD if not locked else Pal.UI_LOCKED, 3)
	draw_arc(c, r - 6, 0, TAU, 40, Color(accent, 0.7), 2)
	var tc := Pal.UI_TEXT if not (locked or dim) else Pal.UI_LOCKED
	var w := size.x
	var ty := c.y + font_size * 0.35 - (6 if sub != "" else 0)
	if icon != null:
		var ir := r * 0.78
		var mod := Color.WHITE if not (locked or dim) else Color(0.45, 0.45, 0.45)
		draw_texture_rect(icon, Rect2(c - Vector2(ir, ir), Vector2(ir, ir) * 2), false, mod)
		ty = c.y + r * 0.62
	else:
		draw_string_outline(G.font, Vector2(0, ty), text, HORIZONTAL_ALIGNMENT_CENTER, w, font_size, 4, Pal.OUTLINE)
		draw_string(G.font, Vector2(0, ty), text, HORIZONTAL_ALIGNMENT_CENTER, w, font_size, tc)
	if sub != "":
		var sy := ty + 18 + (sub_size - 13)
		draw_string_outline(G.font, Vector2(0, sy), sub, HORIZONTAL_ALIGNMENT_CENTER, w, sub_size, 3, Pal.OUTLINE)
		draw_string(G.font, Vector2(0, sy), sub, HORIZONTAL_ALIGNMENT_CENTER, w, sub_size, (sub_color if sub_color.a > 0 else Pal.UI_TEXT_DIM) if not locked else Pal.UI_LOCKED)
	if cd_frac > 0.0:
		var pts := PackedVector2Array([c])
		var steps := 32
		for i in steps + 1:
			var a := -PI / 2 + TAU * cd_frac * float(i) / steps
			pts.append(c + Vector2.from_angle(a) * r)
		if pts.size() >= 3:
			draw_colored_polygon(pts, Color(Pal.UI_PANEL_SOLID, 0.7))
		draw_string_outline(G.font, Vector2(0, c.y + 9), cd_text, HORIZONTAL_ALIGNMENT_CENTER, w, 24, 5, Pal.OUTLINE)
		draw_string(G.font, Vector2(0, c.y + 9), cd_text, HORIZONTAL_ALIGNMENT_CENTER, w, 24, Pal.UI_TITLE)
	_draw_overlay(c, r)


## Nút bằng ảnh `ui_skill_btn` (120 px, lỗ icon bán kính 44 tại tâm) phóng theo cỡ nút; hồi chiêu = quạt từ `ui_skill_cd`.
func _draw_tex(btn_tex: Texture2D, c: Vector2) -> void:
	var d: float = min(size.x, size.y)
	var k := d / 120.0
	var mod := Color.WHITE
	if locked:
		mod = Color(0.45, 0.45, 0.45)
	elif held:
		mod = Color(1.2, 1.15, 1.05)
	draw_texture_rect(btn_tex, Rect2(c - Vector2(d, d) / 2, Vector2(d, d)), false, mod)
	var hole := 44.0 * k
	draw_arc(c, hole - 1, 0, TAU, 40, Color(accent, 0.55 if not locked else 0.2), 2)
	var tc := Pal.UI_TEXT if not (locked or dim) else Pal.UI_LOCKED
	var w := size.x
	var fs := int(font_size * clampf(k, 0.7, 1.2))
	var ty := c.y + fs * 0.35 - (6 if sub != "" else 0)
	if icon != null:
		var im := Color.WHITE if not (locked or dim) else Color(0.45, 0.45, 0.45)
		draw_texture_rect(icon, Rect2(c - Vector2(hole, hole), Vector2(hole, hole) * 2), false, im)
		ty = c.y + hole * 0.8
	else:
		draw_string_outline(G.font, Vector2(0, ty), text, HORIZONTAL_ALIGNMENT_CENTER, w, fs, 4, Pal.OUTLINE)
		draw_string(G.font, Vector2(0, ty), text, HORIZONTAL_ALIGNMENT_CENTER, w, fs, tc)
	if sub != "":
		var sy := ty + 17 + (sub_size - 13)
		draw_string_outline(G.font, Vector2(0, sy), sub, HORIZONTAL_ALIGNMENT_CENTER, w, sub_size, 3, Pal.OUTLINE)
		draw_string(G.font, Vector2(0, sy), sub, HORIZONTAL_ALIGNMENT_CENTER, w, sub_size, (sub_color if sub_color.a > 0 else Pal.UI_TEXT_DIM) if not locked else Pal.UI_LOCKED)
	if cd_frac > 0.0:
		var cd_tex := UI.ui_tex("ui_skill_cd")
		var pts := PackedVector2Array([c])
		var steps := 32
		for i in steps + 1:
			var a := -PI / 2 + TAU * cd_frac * float(i) / steps
			pts.append(c + Vector2.from_angle(a) * hole)
		if cd_tex != null:
			var uvs := PackedVector2Array()
			for p in pts:
				uvs.append((p - c) / d + Vector2(0.5, 0.5))
			draw_polygon(pts, PackedColorArray([Color.WHITE]), uvs, cd_tex)
		else:
			draw_colored_polygon(pts, Color(Pal.UI_PANEL_SOLID, 0.7))
		draw_string_outline(G.font, Vector2(0, c.y + 9), cd_text, HORIZONTAL_ALIGNMENT_CENTER, w, 24, 5, Pal.OUTLINE)
		draw_string(G.font, Vector2(0, c.y + 9), cd_text, HORIZONTAL_ALIGNMENT_CENTER, w, 24, Pal.UI_TITLE)


## Viền sáng "sẵn sàng", số phím tắt, huy hiệu AUTO (dùng cho cả hai kiểu vẽ).
func _draw_overlay(c: Vector2, r: float) -> void:
	if glow and not locked and cd_frac <= 0.0:
		var pulse := 0.55 + 0.35 * sin(Time.get_ticks_msec() / 220.0)
		draw_arc(c, r + 1, 0, TAU, 48, Color(Pal.UI_TITLE, pulse), 4)
	if hotkey != "":
		var hp := c + Vector2(-r * 0.78, -r * 0.62)
		draw_circle(hp, 12, Color(Pal.UI_PANEL_SOLID, 0.9))
		draw_arc(hp, 12, 0, TAU, 20, Pal.UI_GOLD, 1.5)
		draw_string(G.font, hp + Vector2(-12, 6), hotkey, HORIZONTAL_ALIGNMENT_CENTER, 24, 16, Pal.UI_TITLE)
	if badge != "":
		var bp := c + Vector2(r * 0.78, -r * 0.62)
		draw_circle(bp, 11, Color(Pal.UI_GOOD, 0.95))
		draw_string(G.font, bp + Vector2(-11, 5), badge, HORIZONTAL_ALIGNMENT_CENTER, 22, 13, Pal.OUTLINE)


## Kiểu nút tiện ích (AUTO / PK / Cưỡi / bình thuốc): nền tròn như nút thường, icon lớn ở trên,
## chữ ngắn sát đáy, `sub` là nhãn nhỏ ở góc dưới-phải.
func _draw_caption(c: Vector2, r: float) -> void:
	var ic := icon
	var t := text
	var sb := sub
	icon = null
	text = ""
	sub = ""
	var btn_tex := UI.ui_tex("ui_skill_btn")
	if btn_tex != null:
		_draw_tex(btn_tex, c)
	else:
		draw_circle(c, r + 3, Pal.OUTLINE)
		draw_circle(c, r, Color(Pal.UI_WOOD if not held else Pal.UI_WOOD_LIGHT, 0.92))
		draw_arc(c, r, 0, TAU, 40, Pal.UI_GOLD, 3)
	icon = ic
	text = t
	sub = sb
	var mod := Color.WHITE if not (locked or dim) else Color(0.5, 0.5, 0.5)
	var ir := r * (0.5 if t != "" else 0.62)
	var icc := c + Vector2(0, -r * 0.16 if t != "" else 0.0)
	draw_texture_rect(icon, Rect2(icc - Vector2(ir, ir), Vector2(ir, ir) * 2), false, mod)
	if t != "":
		var ty := c.y + r * 0.72
		draw_string_outline(G.font, Vector2(0, ty), t, HORIZONTAL_ALIGNMENT_CENTER, size.x, font_size, 4, Pal.OUTLINE)
		draw_string(G.font, Vector2(0, ty), t, HORIZONTAL_ALIGNMENT_CENTER, size.x, font_size, Pal.UI_TEXT if not (locked or dim) else Pal.UI_LOCKED)
	if sb != "" and sub_below:
		# trạng thái (BẬT / TẮT / đếm ngược) dưới nút, không đè chữ
		var by := size.y + sub_size + 1
		draw_string_outline(G.font, Vector2(0, by), sb, HORIZONTAL_ALIGNMENT_CENTER, size.x, sub_size, 4, Pal.OUTLINE)
		draw_string(G.font, Vector2(0, by), sb, HORIZONTAL_ALIGNMENT_CENTER, size.x, sub_size, sub_color if sub_color.a > 0 else Pal.UI_TEXT)
	elif sb != "":
		var sp := Vector2(c.x + r * 0.15, c.y + r + 2)
		draw_string_outline(G.font, sp, sb, HORIZONTAL_ALIGNMENT_LEFT, -1, sub_size, 4, Pal.OUTLINE)
		draw_string(G.font, sp, sb, HORIZONTAL_ALIGNMENT_LEFT, -1, sub_size, sub_color if sub_color.a > 0 else Pal.UI_TEXT)
	_draw_overlay(c, r)
