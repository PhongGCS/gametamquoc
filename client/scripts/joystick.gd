extends Control
## Joystick ảo đa điểm chạm (đế 200px, núm 90px). Chạm vào vùng của control thì đế dời tới chỗ chạm.

signal changed(v: Vector2)

const BASE_R := 88.0  # điện thoại: nhỏ hơn ~12% để nhường chỗ cảnh chơi
const KNOB_R := 40.0

var value := Vector2.ZERO
var _touch := -1
var _center := Vector2.ZERO
var _knob := Vector2.ZERO


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	modulate.a = 0.85  # hơi trong để không che cảnh
	_center = _home()


func _home() -> Vector2:
	return Vector2(BASE_R + 30, size.y - BASE_R - 30)


func _to_local_pos(screen_pos: Vector2) -> Vector2:
	return get_global_transform_with_canvas().affine_inverse() * screen_pos


func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	if event is InputEventScreenTouch:
		var lp := _to_local_pos(event.position)
		if event.pressed and _touch == -1 and Rect2(Vector2.ZERO, size).has_point(lp):
			_touch = event.index
			_center = lp
			_center.x = clamp(_center.x, BASE_R, size.x - BASE_R * 0.5)
			_center.y = clamp(_center.y, BASE_R * 0.5, size.y - BASE_R)
			_set_knob(lp)
			get_viewport().set_input_as_handled()
		elif not event.pressed and event.index == _touch:
			_touch = -1
			_center = _home()
			_knob = Vector2.ZERO
			_set_value(Vector2.ZERO)
	elif event is InputEventScreenDrag and event.index == _touch:
		_set_knob(_to_local_pos(event.position))
		get_viewport().set_input_as_handled()


func _set_knob(lp: Vector2) -> void:
	_knob = (lp - _center).limit_length(BASE_R)
	var v := _knob / BASE_R
	if v.length() < 0.18:
		v = Vector2.ZERO
	_set_value(v)


func _set_value(v: Vector2) -> void:
	value = v
	changed.emit(v)
	queue_redraw()


func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED and _touch == -1:
		_center = _home()
		queue_redraw()


func _draw() -> void:
	var a := 0.85 if _touch != -1 else 0.55
	var base := UI.ui_tex("ui_joy_base")
	var knob := UI.ui_tex("ui_joy_knob")
	if base != null and knob != null:
		# ảnh đã mờ sẵn lòng đế → chỉ nhân alpha 0.75 / 1.0
		var am := 1.0 if _touch != -1 else 0.75
		draw_texture_rect(base, Rect2(_center - Vector2(BASE_R, BASE_R), Vector2(BASE_R, BASE_R) * 2), false, Color(1, 1, 1, am))
		draw_texture_rect(knob, Rect2(_center + _knob - Vector2(KNOB_R, KNOB_R), Vector2(KNOB_R, KNOB_R) * 2), false, Color(1, 1, 1, am))
		return
	draw_circle(_center, BASE_R + 3, Color(Pal.OUTLINE, a * 0.8))
	draw_circle(_center, BASE_R, Color(Pal.UI_PANEL_SOLID, a * 0.6))
	draw_arc(_center, BASE_R, 0, TAU, 48, Color(Pal.UI_GOLD, a), 3)
	for i in 4:
		var d := Vector2.from_angle(i * PI / 2)
		var tip := _center + d * (BASE_R - 14)
		draw_colored_polygon(PackedVector2Array([tip, tip - d * 12 + d.orthogonal() * 8, tip - d * 12 - d.orthogonal() * 8]), Color(Pal.UI_GOLD, a))
	var k := _center + _knob
	draw_circle(k, KNOB_R + 3, Pal.OUTLINE)
	draw_circle(k, KNOB_R, Pal.shade(Pal.UI_WOOD_LIGHT))
	draw_circle(k - Vector2(KNOB_R, KNOB_R) * 0.12, KNOB_R * 0.84, Pal.UI_WOOD_LIGHT)
	draw_arc(k, KNOB_R, 0, TAU, 32, Pal.UI_GOLD, 3)
	draw_circle(k + Vector2(-KNOB_R * 0.4, -KNOB_R * 0.4), 6, Pal.hi(Pal.UI_WOOD_LIGHT))
