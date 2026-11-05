extends Node2D
## Lớp 2 — vật thể cao trên map (cây, nhà, lều, lửa, cờ, tường/vách...). Gốc (position) = giữa chân vật,
## được y-sort cùng nhân vật để nhân vật đi khuất được sau vật.
## Có `assets/sprites/prop_<kind>.png` → vẽ ảnh (pivot giữa cạnh dưới). Không có → vẽ procedural.

var kind := "tree"
var zone := "grass"  # ground của khu chứa vật (đổi màu cây/vách)
var wall_size := Vector2.ZERO  # chỉ dùng cho kind "wall"
var in_town := false
var wall_kind := "cliff"  # town_wall | house | cliff | fence | rock (map.wall_kinds)
var tex: Texture2D = null
var seed_v := 0.0
var _t := 0.0


func setup(k: String, pos: Vector2, z: String) -> void:
	kind = k
	position = pos
	zone = z
	seed_v = fmod(pos.x * 0.37 + pos.y * 0.11, 10.0)
	tex = SpriteSheets.tex("prop_" + k)
	set_process(tex == null and kind in ["fire", "flag", "lantern"])


## Tường chặn từ server: rect thế giới. Gốc đặt ở giữa cạnh dưới.
func setup_wall(rc: Rect2, town: bool, z: String, wk := "") -> void:
	kind = "wall"
	wall_size = rc.size
	in_town = town
	zone = z
	wall_kind = wk if wk != "" else ("house" if town else "cliff")
	seed_v = fmod(rc.position.x * 0.37 + rc.position.y * 0.11, 10.0)
	position = Vector2(rc.get_center().x, rc.end.y)
	tex = SpriteSheets.tex("prop_" + wall_kind)
	if tex == null and wall_kind == "rock":
		tex = SpriteSheets.tex("prop_cliff")
	set_process(false)


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	if tex != null:
		if kind == "wall":
			draw_texture_rect(tex, Rect2(-wall_size.x / 2, -wall_size.y - 48, wall_size.x, wall_size.y + 48), false)
		else:
			draw_texture(tex, Vector2(-tex.get_width() / 2.0, -tex.get_height() + 8))
		return
	Cel.ellipse(self, Vector2.ZERO, 30, 10, Pal.FOOT_SHADOW)
	match kind:
		"wall":
			_wall()
		"tree":
			_tree()
		"rock":
			Cel.poly(self, PackedVector2Array([Vector2(-30, 0), Vector2(-22, -30), Vector2(4, -40), Vector2(28, -22), Vector2(30, 0)]), Pal.MINE)
		"tent":
			_tent()
		"fire":
			_fire()
		"flag":
			_flag()
		"house":
			_house(Vector2(150, 80))
		"well":
			Cel.ellipse(self, Vector2(0, -12), 30, 14, Pal.shade(Pal.PAVING))
			Cel.rect(self, Rect2(-30, -24, 60, 22), Pal.PAVING)
			Cel.ellipse(self, Vector2(0, -26), 24, 9, Pal.WATER)
			Cel.rect(self, Rect2(-28, -78, 6, 54), Pal.WOOD_WALL)
			Cel.rect(self, Rect2(22, -78, 6, 54), Pal.WOOD_WALL)
			Cel.poly(self, PackedVector2Array([Vector2(-40, -74), Vector2(0, -96), Vector2(40, -74)]), Pal.ROOF)
		"lantern":
			Cel.rect(self, Rect2(-3, -70, 6, 70), Pal.WOOD_WALL)
			var g := 0.18 + 0.06 * sin(_t * 5 + seed_v)
			draw_circle(Vector2(0, -74), 26, Color(Pal.FX_FIRE[1], g))
			Cel.ellipse(self, Vector2(0, -74), 11, 14, Pal.CHIEN[0])
			draw_circle(Vector2(-3, -78), 3, Pal.FX_FIRE[0])
		_:
			Cel.circle(self, Vector2(0, -16), 16, Pal.MINE)


func _tree() -> void:
	Cel.rect(self, Rect2(-8, -60, 16, 60), Pal.WOOD_WALL)
	var leaf: Color = Pal.FOREST if zone != "forest" else Pal.GRASS[1]
	var blossom := zone == "forest"
	var blobs := [Vector2(-30, -86), Vector2(28, -88), Vector2(0, -116), Vector2(-14, -70), Vector2(18, -68)]
	for b in blobs:
		Cel.circle(self, b, 32, leaf, 2.0)
	if blossom:
		for i in 14:
			var a := i * 2.4 + seed_v
			var p := Vector2(0, -92) + Vector2(cos(a), sin(a) * 0.7) * (16 + (i % 4) * 11)
			draw_circle(p, 5, Pal.PEACH)
			draw_circle(p + Vector2(-1, -1), 2, Pal.hi(Pal.PEACH))


func _tent() -> void:
	var cloth := Pal.KHAN_VANG[0] if zone == "camp" else Pal.KHAN_VANG[2]
	Cel.poly(self, PackedVector2Array([Vector2(-62, 0), Vector2(0, -88), Vector2(62, 0)]), cloth)
	Cel.poly(self, PackedVector2Array([Vector2(-14, 0), Vector2(0, -40), Vector2(14, 0)]), Pal.KHAN_VANG[1])
	draw_line(Vector2(0, -88), Vector2(0, -104), Pal.WOOD_WALL, 4)


func _fire() -> void:
	Cel.rect(self, Rect2(-24, -8, 48, 9), Pal.WOOD_WALL)
	draw_line(Vector2(-20, -14), Vector2(20, -2), Pal.shade(Pal.WOOD_WALL), 7)
	draw_line(Vector2(-20, -2), Vector2(20, -14), Pal.WOOD_WALL, 7)
	draw_circle(Vector2(0, -20), 44, Color(Pal.FX_FIRE[1], 0.14 + 0.05 * sin(_t * 9)))
	for i in 5:
		var h := 26.0 + 12 * sin(_t * 11 + i * 1.3 + seed_v)
		var x := -14.0 + i * 7
		var f := PackedVector2Array([Vector2(x - 7, -4), Vector2(x + 7, -4), Vector2(x + sin(_t * 7 + i) * 3, -4 - h)])
		draw_colored_polygon(f, Pal.FX_FIRE[2] if i % 2 == 0 else Pal.FX_FIRE[1])
	draw_circle(Vector2(0, -12), 7, Pal.FX_FIRE[0])


func _flag() -> void:
	Cel.rect(self, Rect2(-3, -130, 6, 130), Pal.WOOD_WALL)
	var pts := PackedVector2Array()
	for j in 7:
		pts.append(Vector2(3 + j * 9, -128 + sin(_t * 5 + j * 0.8 + seed_v) * 4))
	for j in range(6, -1, -1):
		pts.append(Vector2(3 + j * 9, -86 + sin(_t * 5 + j * 0.8 + seed_v) * 4))
	draw_colored_polygon(pts, Pal.KHAN_VANG[0])
	draw_polyline(pts, Pal.KHAN_VANG[1], 2)


func _house(sz: Vector2) -> void:
	var w := sz.x
	var h := sz.y
	Cel.rect(self, Rect2(-w / 2, -h, w, h), Pal.EARTH_WALL)
	for i in 4:
		var x := -w / 2 + i * w / 3.0
		draw_line(Vector2(x, -h), Vector2(x, 0), Pal.WOOD_WALL, 5)
	Cel.rect(self, Rect2(-14, -42, 28, 42), Pal.WOOD_WALL)
	# mái nhìn 3/4: thấy mặt trên
	Cel.poly(self, PackedVector2Array([Vector2(-w / 2 - 18, -h + 6), Vector2(-w / 2 + 10, -h - 46),
		Vector2(w / 2 - 10, -h - 46), Vector2(w / 2 + 18, -h + 6)]), Pal.ROOF)
	for i in 6:
		var x2 := -w / 2 + 6 + i * (w - 12) / 5.0
		draw_line(Vector2(x2, -h - 40), Vector2(x2 * 1.1, -h + 2), Pal.shade(Pal.ROOF), 2)


func _wall() -> void:
	var w := wall_size.x
	var h := wall_size.y
	match wall_kind:
		"house":
			_house(Vector2(w, max(h, 50.0)))
			return
		"town_wall":
			_town_wall(w, h)
			return
		"fence":
			_fence(w, h)
			return
	var c := Pal.MINE if zone in ["mine", "camp"] else Pal.HILL
	# vách đá: khối chính + đỉnh lởm chởm (mặt trên nhìn thấy)
	Cel.rect(self, Rect2(-w / 2, -h, w, h), c)
	var top := PackedVector2Array([Vector2(-w / 2, -h)])
	var n := int(max(2.0, w / 40.0))
	for i in n + 1:
		top.append(Vector2(-w / 2 + w * i / n, -h - 18 - 14 * abs(sin(i * 1.7 + seed_v))))
	top.append(Vector2(w / 2, -h))
	Cel.poly(self, top, c.lightened(0.1))


## Tường thành: thân tường đất + mái ngói chạy dọc đỉnh (nhìn 3/4 thấy mặt trên).
func _town_wall(w: float, h: float) -> void:
	var tall := 70.0
	Cel.rect(self, Rect2(-w / 2, -h - tall, w, h + tall), Pal.EARTH_WALL)
	Cel.rect(self, Rect2(-w / 2 - 4, -h - tall - 14, w + 8, 18), Pal.ROOF)
	if w >= h:
		var n := int(w / 48)
		for i in n:
			var x := -w / 2 + 12 + i * 48
			draw_rect(Rect2(x, -h - tall - 28, 22, 14), Pal.ROOF)
			draw_rect(Rect2(x, -h - tall - 28, 22, 14), Pal.OUTLINE, false, 2)
	else:
		var y := -h - tall
		while y < -20:
			draw_line(Vector2(-w / 2, y), Vector2(w / 2, y), Pal.shade(Pal.EARTH_WALL), 2)
			y += 40


## Hàng rào gỗ nhọn dọc theo rect.
func _fence(w: float, h: float) -> void:
	var horiz := w >= h
	var n := int(max(w, h) / 22)
	for i in n + 1:
		var k: float = float(i) / maxi(1, n)
		var p := Vector2(-w / 2 + w * k, 0.0) if horiz else Vector2(0.0, -h + h * k)
		Cel.poly(self, PackedVector2Array([p + Vector2(-8, 0), p + Vector2(-8, -46), p + Vector2(0, -58), p + Vector2(8, -46), p + Vector2(8, 0)]), Pal.WOOD_WALL)
	if horiz:
		draw_line(Vector2(-w / 2, -30), Vector2(w / 2, -30), Pal.shade(Pal.WOOD_WALL), 5)
