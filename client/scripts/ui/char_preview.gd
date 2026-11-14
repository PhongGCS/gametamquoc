extends Control
## Hình nhân vật xem trước (túi đồ): ghép lớp đúng như ngoài map (GearDraw → sheet gốc nếu không ghép được),
## tự diễn hoạt ảnh đứng → đi → đánh, vòng sáng chân theo độ hiếm. Chạm vào hình để xoay (xuống → phải → lên → trái).

signal turned

## [hướng, lật]: side + lật = quay trái
const DIRS := [["down", false], ["side", false], ["up", false], ["side", true]]
## Hoạt ảnh trình diễn [tên, giây]; "atk" 6 frame × 12 fps = 0.5 s chạy đúng 1 lượt
const SHOW := [["idle", 2.4], ["walk", 2.4], ["atk", 0.5], ["idle", 0.8]]
const FOOT_PAD := 16.0  # chân cách đáy khung
const FIG_H := 133.0  # cao nhất: đỉnh lông mũ y 11 (helm_cung_p4_nu) − V2_HEAD_SHIFT 24 (lớp mũ vẽ cao lên) → −13, chân y 120

var cls := "chien"
var gender := "nam"
var gear: Dictionary = {}
var dir_i := 0
var _phase := 0
var _t := 0.0
var _life := 0.0
var _k := 1.0
var _fig: Node2D
var _bg: StyleBoxFlat


func _init() -> void:
	custom_minimum_size = Vector2(228, 288)  # 2× cần 133×2 + FOOT_PAD + 4 (lông mũ không chạm mép); rộng 228: vũ khí 80 px vung ngang khi đánh không chạm mép
	mouse_filter = Control.MOUSE_FILTER_STOP
	clip_contents = true
	tooltip_text = "Chạm để xoay nhân vật"
	_bg = StyleBoxFlat.new()
	_bg.bg_color = Color(Pal.OUTLINE, 0.55)
	_bg.border_color = Color(Pal.UI_GOLD, 0.45)
	_bg.set_border_width_all(1)
	_bg.set_corner_radius_all(8)
	_fig = Node2D.new()
	_fig.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST  # pixel art phóng nguyên lần, không nhoè
	add_child(_fig)
	_fig.draw.connect(_draw_fig)
	resized.connect(_place)


## Đổi bộ đồ đang xem; đổi thật thì cho đứng lại từ đầu để nhìn rõ dáng mới.
func show_gear(c: String, g: String, ge: Dictionary) -> void:
	if c == cls and g == gender and ge == gear:
		return
	cls = c
	gender = "nu" if g == "nu" else "nam"
	gear = ge.duplicate()
	_phase = 0
	_t = 0.0
	queue_redraw()
	_fig.queue_redraw()


func _place() -> void:
	# phóng nguyên lần (2×, 3×…) để điểm ảnh vuông đều; khung thấp quá thì 1×
	_k = maxf(1.0, floorf((size.y - FOOT_PAD - 4.0) / FIG_H))
	_fig.scale = Vector2(_k, _k)
	_fig.position = Vector2(roundf(size.x / 2.0), roundf(size.y - FOOT_PAD))
	queue_redraw()


func _process(dt: float) -> void:
	if not is_visible_in_tree():
		return
	_life += dt
	_t += dt
	if _t >= float(SHOW[_phase][1]):
		_t = 0.0
		_phase = (_phase + 1) % SHOW.size()
	_fig.queue_redraw()
	if gear.get("r", null) is String:
		queue_redraw()  # vòng sáng nhấp nháy


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and not e.pressed:
		dir_i = (dir_i + 1) % DIRS.size()
		_fig.queue_redraw()
		turned.emit()
		accept_event()


func _glow() -> Color:
	if not (gear.get("r", null) is String):
		return Color(0, 0, 0, 0)
	var c := Pal.rarity_of(gear.r)
	c.a = 0.75 + 0.25 * sin(_life * 3.0)
	return c


func _draw() -> void:
	draw_style_box(_bg, Rect2(Vector2.ZERO, size))
	var feet := _fig.position
	# bóng chân
	draw_set_transform(feet, 0.0, Vector2(_k, _k * 0.36))
	draw_circle(Vector2.ZERO, 26.0, Color(Pal.OUTLINE, 0.45))
	# vòng sáng phẩm chất (giống entity_view._draw_rarity_aura): Xanh / Cam + hạt / Hoàn Mỹ (xanh lá) + nhiều hạt
	var g := _glow()
	if g.a > 0.0:
		draw_circle(Vector2.ZERO, 28.0, Color(g, 0.16 * g.a))
		draw_arc(Vector2.ZERO, 28.0, 0.0, TAU, 40, Color(g, 0.6 * g.a), 1.5)
		draw_set_transform(feet, 0.0, Vector2(_k, _k))
		var n := int({"#FF9A2E": 3, "#5FC95F": 6}.get(str(gear.r).to_upper(), 0))
		for i in n:
			var ph := fmod(_life * 0.6 + float(i) / n, 1.0)
			var ang := TAU * float(i) / n + _life * 0.8
			draw_circle(Vector2(cos(ang) * 22.0, sin(ang) * 7.0 - ph * 70.0), 1.6, Color(g.lightened(0.4), (1.0 - ph) * 0.8))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	# gợi ý xoay: tự vẽ mũi tên vòng (font web không có ký tự "↻" → hiện ô vuông)
	var ic := Vector2(size.x - 16, 16)
	var col := Color(Pal.UI_TEXT_DIM, 0.8)
	draw_arc(ic, 6.0, -PI * 0.35, PI * 1.35, 16, col, 1.6, true)
	var tip := ic + Vector2(cos(-PI * 0.35), sin(-PI * 0.35)) * 6.0
	draw_colored_polygon(PackedVector2Array([tip + Vector2(-3.5, -2.5), tip + Vector2(3.0, -1.0), tip + Vector2(-0.5, 3.5)]), col)


## Hướng nghiêng + vũ khí cán dài (thương / đao, kể cả đao mặc định của Mãnh Tướng): đòn đánh vung quá mép khung.
func _long_side() -> bool:
	if DIRS[dir_i][0] != "side":
		return false
	var w := str(gear.get("w", ""))
	var t := w.get_slice("_p", 0) if w != "" else str(GearDraw.WEAPON_A.get(cls, ""))
	return t in ["thuong", "dao"]


func _draw_fig() -> void:
	var d: Array = DIRS[dir_i]
	var anim: String = SHOW[_phase][0]
	if anim == "atk" and _long_side():
		anim = "idle"  # thương / đao dài vung ngang hướng nghiêng vượt mép khung → đứng yên thay đòn đánh
	var loop := anim != "atk"
	var fps := 12.0 if anim == "atk" else 10.0
	if not GearDraw.draw(_fig, cls, gender, gear, d[0], anim, _t, d[1], loop, fps, Color.WHITE, Vector2.ZERO, _glow()):
		SpriteSheets.draw_frame(_fig, "hero_%s_%s" % [cls, gender], d[0], anim, _t, d[1], loop, fps)
