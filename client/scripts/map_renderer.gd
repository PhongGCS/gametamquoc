extends Node2D
## Lớp 1 — nền đất (docs/YEU_CAU_SPRITE.md §8). Có `assets/sprites/map_<id>_ground.png` thì kéo giãn
## ảnh đó phủ toàn map; không có thì vẽ procedural theo zone. Vật cao (cây, nhà, lều...) KHÔNG vẽ ở đây
## mà là DecoView được y-sort cùng nhân vật (world.gd).

var map: Dictionary = {}
var ground_tex: Texture2D = null


func setup(m: Dictionary) -> void:
	map = m
	ground_tex = SpriteSheets.tex("map_%s_ground" % str(m.get("id", "trac_quan")))
	queue_redraw()


static func ground_color(g: String) -> Color:
	match g:
		"forest":
			return Pal.FOREST
		"hill":
			return Pal.HILL
		"mine":
			return Pal.MINE
		"camp":
			return Pal.CAMP
		"town":
			return Pal.PAVING
		"water":
			return Pal.WATER
	return Pal.GRASS[0]


func _r(a) -> Rect2:
	if a is Array and a.size() >= 4:
		return Rect2(float(a[0]), float(a[1]), float(a[2]), float(a[3]))
	return Rect2()


func _draw() -> void:
	var w := float(map.get("w", 3200))
	var h := float(map.get("h", 2400))
	if ground_tex != null:
		draw_texture_rect(ground_tex, Rect2(0, 0, w, h), false)
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = 184
	draw_rect(Rect2(0, 0, w, h), Pal.GRASS[0])
	# lốm đốm cỏ 3 tông
	for i in 1400:
		var p := Vector2(rng.randf() * w, rng.randf() * h)
		draw_circle(p, rng.randf_range(10, 30), Pal.GRASS[1 + (i % 2)])
	var zones = map.get("zones", [])
	var spawn := Vector2(w / 2, h / 2)
	var sp = map.get("spawn", null)
	if sp is Array and sp.size() >= 2:
		spawn = Vector2(float(sp[0]), float(sp[1]))
	# đường đất từ thành tới từng khu
	if zones is Array:
		for z in zones:
			if not (z is Dictionary):
				continue
			var rc := _r(z.get("rect"))
			if str(z.get("ground", "")) == "town":
				continue
			_road(spawn, rc.get_center(), rng)
	# nền từng khu: viền mép mềm bằng các vệt tròn
	if zones is Array:
		for z in zones:
			if not (z is Dictionary):
				continue
			var rc := _r(z.get("rect"))
			var c := ground_color(str(z.get("ground", "grass")))
			var inner := rc.grow(-30)
			draw_rect(inner, c)
			var n := int((rc.size.x + rc.size.y) / 22)
			for i in n:
				var tt := rng.randf()
				var edge := rng.randi() % 4
				var p := Vector2()
				match edge:
					0: p = Vector2(rc.position.x + tt * rc.size.x, rc.position.y + 30)
					1: p = Vector2(rc.position.x + tt * rc.size.x, rc.end.y - 30)
					2: p = Vector2(rc.position.x + 30, rc.position.y + tt * rc.size.y)
					_: p = Vector2(rc.end.x - 30, rc.position.y + tt * rc.size.y)
				draw_circle(p, rng.randf_range(26, 44), c)
			# chi tiết nền
			for i in int(rc.get_area() / 9000):
				var p2 := Vector2(rng.randf_range(inner.position.x, inner.end.x), rng.randf_range(inner.position.y, inner.end.y))
				var g := str(z.get("ground", ""))
				if g == "forest":
					draw_circle(p2, rng.randf_range(3, 6), Pal.PEACH if rng.randf() < 0.3 else Pal.shade(c))
				elif g in ["hill", "mine", "camp"]:
					Cel.circle(self, p2, rng.randf_range(3, 7), c.lightened(0.08), 1.5)
				else:
					draw_circle(p2, rng.randf_range(3, 6), Pal.shade(c))
	# vùng an toàn: sân lát đá
	var safe := _r(map.get("safe"))
	if safe.size.x > 0:
		draw_rect(safe.grow(8), Pal.shade(Pal.PAVING))
		draw_rect(safe, Pal.PAVING)
		var step := 48.0
		var lc := Color(Pal.shade(Pal.PAVING), 0.6)
		var yy := safe.position.y
		var row := 0
		while yy < safe.end.y:
			draw_line(Vector2(safe.position.x, yy), Vector2(safe.end.x, yy), lc, 2)
			var xx := safe.position.x + (step / 2 if row % 2 == 1 else 0.0)
			while xx < safe.end.x:
				draw_line(Vector2(xx, yy), Vector2(xx, min(yy + step, safe.end.y)), lc, 2)
				xx += step
			yy += step
			row += 1
	# mép bản đồ
	draw_rect(Rect2(0, 0, w, h), Pal.shade(Pal.FOREST), false, 16)


func _road(a: Vector2, b: Vector2, rng: RandomNumberGenerator) -> void:
	var pts := PackedVector2Array()
	var n := 24
	var perp := (b - a).orthogonal().normalized()
	var wob := rng.randf_range(-60, 60)
	for i in n + 1:
		var k := float(i) / n
		pts.append(a.lerp(b, k) + perp * sin(k * PI) * wob)
	draw_polyline(pts, Pal.shade(Pal.DIRT), 64)
	draw_polyline(pts, Pal.DIRT, 54)
	for p in pts:
		draw_circle(p, 27, Pal.DIRT)
