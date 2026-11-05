extends Control
## Nút tròn đa điểm chạm (bấm được cùng lúc với joystick). Có lớp phủ hồi chiêu, trạng thái khoá / mờ.

signal pressed_down
signal released

var text := ""
var sub := ""  # chữ nhỏ dưới (vd "Lv3", số lượng)
var accent: Color = Pal.UI_GOLD
var cd_frac := 0.0  # 0..1 phần còn lại của hồi chiêu
var cd_text := ""
var locked := false
var dim := false
var held := false
var font_size := 18
var icon: Texture2D = null  # skill_<id>.png nếu có
var _touch := -1


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP


func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	if event is InputEventScreenTouch:
		if event.pressed and _touch == -1 and _inside(event.position):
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
	var btn_tex := UI.ui_tex("ui_skill_btn")
	if btn_tex != null:
		_draw_tex(btn_tex, c)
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
		draw_string_outline(G.font, Vector2(0, ty + 18), sub, HORIZONTAL_ALIGNMENT_CENTER, w, 13, 3, Pal.OUTLINE)
		draw_string(G.font, Vector2(0, ty + 18), sub, HORIZONTAL_ALIGNMENT_CENTER, w, 13, Pal.UI_TEXT_DIM if not locked else Pal.UI_LOCKED)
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
		draw_string_outline(G.font, Vector2(0, ty + 17), sub, HORIZONTAL_ALIGNMENT_CENTER, w, 13, 3, Pal.OUTLINE)
		draw_string(G.font, Vector2(0, ty + 17), sub, HORIZONTAL_ALIGNMENT_CENTER, w, 13, Pal.UI_TEXT_DIM if not locked else Pal.UI_LOCKED)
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
