extends Node2D
## Điểm khai thác (quặng sắt / quặng đồng / cây / thảo dược). Sprite `node_<kind>.png` (2 frame: đầy | cạn) nếu có.

var node_id := 0
var kind := "quang_sat"
var active := true
var _t := 0.0


const RARE := ["cay_co_thu", "mach_ngoc", "huyen_thiet", "linh_chi"]


func setup(d: Dictionary) -> void:
	node_id = int(d.get("id", 0))
	kind = str(d.get("kind", "quang_sat"))
	position = Vector2(float(d.get("x", 0)), float(d.get("y", 0)))
	set_process(kind in RARE)


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _kind_color() -> Color:
	var nk = G.defs.get("nodes_kinds", {})
	if nk is Dictionary and nk.has(kind):
		return Color.from_string(str(nk[kind].get("color", "")), Pal.MINE)
	return Pal.MINE


## Hào quang mờ nhấp nháy cho node hiếm (vẽ cộng màu nhẹ, không viền).
func _aura(c: Vector2, r: float, col: Color) -> void:
	var p := 0.5 + 0.5 * sin(_t * 3.0)
	for i in 3:
		draw_circle(c, r * (1.0 + 0.18 * i + 0.08 * p), Color(col, (0.16 - 0.04 * i) * (0.6 + 0.4 * p)))


func set_active(a: bool) -> void:
	if a != active:
		active = a
		queue_redraw()


func display_name() -> String:
	var nk = G.defs.get("nodes_kinds", {})
	if nk is Dictionary and nk.has(kind):
		return str(nk[kind].get("name", kind))
	return kind


func _draw() -> void:
	var tex := SpriteSheets.tex("node_" + kind)
	if tex != null:
		if active and kind in RARE:
			# hào quang trong ảnh là tĩnh → vẽ thêm vầng sáng nhấp nháy phía sau cho "thở"
			var aura := {"cay_co_thu": [Vector2(0, -70), 70.0, Pal.FX_HEAL[1]], "mach_ngoc": [Vector2(0, -36), 52.0, Pal.FX_HEAL[1]],
				"huyen_thiet": [Vector2(0, -24), 46.0, Pal.FX_ARRAY[1]], "linh_chi": [Vector2(0, -20), 40.0, Pal.FX_FIRE[1]]}
			var au: Array = aura.get(kind, [Vector2(0, -30), 44.0, Pal.FX_BUFF[1]])
			_aura(au[0], au[1], au[2])
		var fw := tex.get_width() / 2.0
		draw_texture_rect_region(tex, Rect2(-fw / 2, -tex.get_height() + 8, fw, tex.get_height()),
			Rect2(0 if active else fw, 0, fw, tex.get_height()))
	else:
		Cel.ellipse(self, Vector2.ZERO, 30, 10, Pal.FOOT_SHADOW)
		match kind:
			"cay", "go":
				Cel.rect(self, Rect2(-9, -22 if not active else -54, 18, 22 if not active else 54), Pal.WOOD_WALL)
				if active:
					for b in [Vector2(-18, -60), Vector2(18, -62), Vector2(0, -84)]:
						Cel.circle(self, b, 22, Pal.FOREST)
				else:
					Cel.ellipse(self, Vector2(0, -22), 9, 4, Pal.DIRT)
			"thao_duoc":
				var n := 7 if active else 2
				for i in n:
					var p := Vector2(-18 + i * 6, -6 - (i % 3) * 5)
					draw_line(p + Vector2(0, 6), p + Vector2(sin(i) * 4, -14), Pal.shade(Pal.GRASS[1]), 3)
					if active:
						Cel.circle(self, p + Vector2(sin(i) * 4, -16), 4, Pal.FX_ARRAY[1], 1.5)
			"cay_co_thu":
				if active:
					_aura(Vector2(0, -70), 70, Pal.FX_HEAL[1])
				Cel.poly(self, PackedVector2Array([Vector2(-22, 0), Vector2(-14, -60), Vector2(-26, -84), Vector2(0, -70),
					Vector2(24, -90), Vector2(14, -58), Vector2(24, 0)]), Pal.shade(Pal.WOOD_WALL))
				if active:
					for b in [Vector2(-40, -96), Vector2(36, -100), Vector2(0, -126), Vector2(-20, -80), Vector2(22, -78)]:
						Cel.circle(self, b, 30, Pal.FOREST)
					for i in 6:
						var a := _t * 1.5 + i
						draw_circle(Vector2(cos(a) * 40, -100 + sin(a * 1.3) * 24), 3, Pal.FX_HEAL[0])
			"mach_ngoc":
				if active:
					_aura(Vector2(0, -36), 52, Pal.FX_HEAL[1])
				Cel.poly(self, PackedVector2Array([Vector2(-44, 0), Vector2(-38, -46), Vector2(-6, -60), Vector2(34, -50), Vector2(44, 0)]), Pal.MINE)
				if active:
					for c in [[Vector2(-18, -20), 0.0], [Vector2(6, -34), 0.4], [Vector2(22, -14), -0.3]]:
						var b2: Vector2 = c[0]
						var r2: float = c[1]
						var n2 := Vector2.from_angle(r2 - PI / 2)
						Cel.poly(self, PackedVector2Array([b2 + n2.orthogonal() * 7, b2 + n2 * 26, b2 - n2.orthogonal() * 7]), Pal.HAN[0], 1.5)
						draw_circle(b2 + n2 * 14, 2, Pal.FX_HEAL[0])
			"huyen_thiet":
				if active:
					_aura(Vector2(0, -24), 46, Pal.FX_ARRAY[1])
				var rk := PackedVector2Array([Vector2(-36, 0), Vector2(-30, -28), Vector2(-6, -44), Vector2(26, -34), Vector2(36, 0)])
				if not active:
					for i in rk.size():
						rk[i] *= 0.55
				Cel.poly(self, rk, Pal.HORSE_O)
				if active:
					var gl := Color(Pal.FX_ARRAY[1], 0.6 + 0.4 * sin(_t * 4))
					draw_polyline(PackedVector2Array([Vector2(-20, -8), Vector2(-10, -22), Vector2(-14, -32), Vector2(2, -38)]), gl, 3)
					draw_polyline(PackedVector2Array([Vector2(6, -6), Vector2(14, -20), Vector2(24, -26)]), gl, 3)
			"linh_chi":
				if active:
					_aura(Vector2(0, -20), 40, Pal.FX_FIRE[1])
				Cel.rect(self, Rect2(-24, -16, 48, 16), Pal.WOOD_WALL)
				if active:
					for m in [[Vector2(-12, -18), 13.0], [Vector2(10, -22), 16.0], [Vector2(0, -12), 10.0]]:
						var mp: Vector2 = m[0]
						var mr: float = m[1]
						Cel.circle(self, mp, mr * 0.55, Pal.CHIEN[1], 2.0)
						Cel.circle(self, mp + Vector2(0, -mr * 0.2), mr * 0.5, Pal.CHIEN[0], 2.0, Color(0, 0, 0, 0), true)
					for i in 5:
						var a2 := _t * 2 + i * 1.3
						draw_circle(Vector2(cos(a2) * 34, -40 + sin(a2 * 1.7) * 18), 2.5, Color(Pal.FX_BUFF[1], 0.5 + 0.5 * sin(_t * 6 + i)))
			"quang_sat", "quang_dong":
				var base := Pal.MINE
				var vein := Pal.KHAN_VANG[2] if kind == "quang_sat" else Pal.CHIEN[2]
				var s := 1.0 if active else 0.55
				var pts := PackedVector2Array([Vector2(-32, 0), Vector2(-26, -30), Vector2(-4, -44), Vector2(24, -34), Vector2(32, 0)])
				for i in pts.size():
					pts[i] *= s
				Cel.poly(self, pts, base)
				if active:
					draw_line(Vector2(-16, -20), Vector2(-2, -30), vein, 4)
					draw_line(Vector2(4, -14), Vector2(18, -24), vein, 4)
					draw_circle(Vector2(-9, -26), 2, Pal.hi(vein))
			_:
				# node lạ: tảng đá nhuộm theo màu nodes_kinds
				var tint := _kind_color()
				var ps := PackedVector2Array([Vector2(-30, 0), Vector2(-24, -28), Vector2(0, -40), Vector2(26, -26), Vector2(30, 0)])
				if not active:
					for i in ps.size():
						ps[i] *= 0.55
				Cel.poly(self, ps, Pal.MINE.lerp(tint, 0.6))
	if active:
		var ty := -66.0 if tex != null else -56.0  # ảnh quặng / thảo dược cao ~55 px → nhãn trên đỉnh
		if kind in ["cay", "go"]:
			ty = -98
		elif kind == "cay_co_thu":
			ty = -166
		elif kind == "mach_ngoc":
			ty = -72
		Cel.text(self, Vector2(0, ty), display_name(), 13, Pal.UI_TITLE if kind in RARE else Pal.UI_TEXT)
