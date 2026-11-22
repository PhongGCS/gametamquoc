extends Node2D
## Lớp 2 — vật thể cao trên map (cây, nhà, lều, lửa, cờ, tường/vách...). Gốc (position) = giữa chân vật,
## được y-sort cùng nhân vật để nhân vật đi khuất được sau vật.
## Có `assets/sprites/prop_<kind>.png` → vẽ ảnh (pivot giữa cạnh dưới). Không có → vẽ procedural.
## Bản web: ảnh tra kiểu lazy (chưa tải) — world.gd `_need_decos` gọi need() khi vật sắp vào khung hình.

var kind := "tree"
var zone := "grass"  # ground của khu chứa vật (đổi màu cây/vách)
var wall_size := Vector2.ZERO  # chỉ dùng cho kind "wall"
var in_town := false
var wall_kind := "cliff"  # town_wall | <prop nhà> | cliff | fence | rock (map.wall_kinds)
var tex: Texture2D = null
var seed_v := 0.0
var _t := 0.0
## Prop ảnh: tỉ lệ vẽ (đều 2 chiều) và vùng ảnh nguồn đã cắt viền trong suốt.
var prop_scale := 1.0
var _used := Rect2()
var _pivot := Vector2.ZERO  # điểm trong ảnh đặt trùng gốc (giữa chân)
## Tường thành dọc: 1 khúc (y-sort riêng từng khúc); `wall_end` = khúc cuối (vẽ mặt tiền đầu tường).
var wall_end := false
var wall_east := false
var wall_off := 0.0  # khoảng cách từ đầu tường tới khúc này (để vân gỗ nối liền)
## Vùng vẽ (toạ độ cục bộ) — world.gd làm mờ vật khi nhân vật mình đứng khuất sau nó.
var fade_rect := Rect2()
## Tường ngang: các khoảng x (cục bộ) không vẽ vì cổng thành đã che (world.gd).
var skip_x: Array = []
## Prop động `prop_<kind>_anim.png`: dải ngang, ô vuông = chiều cao ảnh, số frame = rộng / cao (art/props_zones/notes.md).
var anim_tex: Texture2D = null
var anim_frames := 1
var anim_cell := 0.0
var anim_fps := 7.0
var _anim_phase := 0.0
var _frame := -1
## Ảnh khúc tường dọc (prop_wall_town_v | prop_fence_v).
var piece_code := "prop_wall_town_v"
## Cổng Đông: ảnh cổng nhìn nghiêng vẽ cho tường Tây → lật ngang (giống prop_wall_town_v).
var flip_x := false

## Deco điểm (server `deco`) → [ảnh, tỉ lệ]. Cổng N/S phóng 1,25 để cửa rộng 140 px (mapgen GATE_DOOR).
const DECO_PROP := {"gate": ["prop_gate", 1.25], "gate_side": ["prop_gate_side", 1.0], "wall_corner": ["prop_wall_corner", 1.0]}
## Nhà trong thành (wall kind = tên prop). "house" cũ → prop_house_1.
const BUILDINGS := ["wall_corner", "forge", "shop", "warehouse", "stable", "guild_hall", "house_1", "house_2", "house_3", "market_stall", "notice_board"]
## Tường dạng dải (vách đá / vách mỏ / hàng rào ngang): lặp ảnh theo chiều dài, không kéo giãn.
const STRIP_WALLS := ["cliff", "mine_wall", "fence"]
## FPS của prop động (gợi ý 6–8).
const ANIM_FPS := {"flag": 7.0, "fire": 8.0, "flag_han": 8.0, "water_wheel": 8.0, "hut_burnt": 10.0, "wisp": 10.0}
## Bộ ảnh tường / cổng thành theo map (map.wall_skin, world.gd đặt): "" = Trác Quận, "guangzong" = Quảng Tông…
static var wall_skin := ""


## prop_wall_town[_v] / prop_wall_corner / prop_gate → bản theo wall_skin nếu có ảnh.
static func _sk(code: String) -> String:
	if wall_skin == "":
		return code
	var alt := code
	match code:
		"prop_wall_town":
			alt = "prop_wall_" + wall_skin
		"prop_wall_town_v":
			alt = "prop_wall_%s_v" % wall_skin
		"prop_wall_corner":
			alt = "prop_wall_%s_corner" % wall_skin
		"prop_gate":
			alt = "prop_gate_" + wall_skin
	return alt if SpriteSheets.tex(alt, true) != null else code
## Tường thành: mặt trên (gờ ngói + mặt + răng cưa) cao TOP_BAND px ảnh tính từ mép trên vùng có hình, phần dưới là mặt tiền.
const TOP_BAND := 56.0
const WALL_W := 56.0  # bề rộng hiển thị tường dọc (khối va chạm 40)


func setup(k: String, pos: Vector2, z: String) -> void:
	kind = k
	position = pos
	zone = z
	seed_v = fmod(pos.x * 0.37 + pos.y * 0.11, 10.0)
	var code := "prop_" + k
	if DECO_PROP.has(k):
		code = _sk(DECO_PROP[k][0])
		prop_scale = DECO_PROP[k][1]
	flip_x = k == "gate_side" and pos.x > float(G.map.get("w", 4800)) / 2.0
	tex = SpriteSheets.tex(code, true)
	if tex == null and k == "tree_burnt":
		# chưa có ảnh cây cháy: dùng cây đào tô tối (cháy sém)
		code = "prop_tree"
		tex = SpriteSheets.tex(code, true)
		modulate = Color(0.42, 0.36, 0.32)
	if tex != null:
		_use_metrics(code)
		anim_tex = SpriteSheets.tex(code + "_anim", true)
		var asz := SpriteSheets.orig_size(anim_tex) if anim_tex != null else Vector2.ZERO  # ảnh gốc (có thể đã cắt viền)
		if anim_tex != null and asz.y > 0:
			anim_cell = asz.y
			anim_frames = maxi(1, int(asz.x / asz.y))
			anim_fps = float(ANIM_FPS.get(k, 7.0))
			_anim_phase = randf() * anim_frames  # lệch pha ngẫu nhiên mỗi vật
	set_process((tex == null and kind in ["fire", "flag", "lantern"]) or (anim_tex != null and anim_frames > 1))


func _use_metrics(code: String) -> void:
	var m := SpriteSheets.prop_metrics(code)
	if m.is_empty():
		var sz := SpriteSheets.orig_size(tex)
		_used = Rect2(Vector2.ZERO, sz)
		_pivot = Vector2(sz.x / 2.0, sz.y - 8)
	else:
		_used = m.used
		_pivot = Vector2((float(m.base0) + float(m.base1)) / 2.0, _used.end.y)
	fade_rect = Rect2((_used.position - _pivot) * prop_scale, _used.size * prop_scale)
	if flip_x:
		fade_rect.position.x = -fade_rect.end.x


## Tường chặn từ server: rect thế giới. Gốc đặt ở giữa cạnh dưới.
func setup_wall(rc: Rect2, town: bool, z: String, wk := "") -> void:
	kind = "wall"
	wall_size = rc.size
	in_town = town
	zone = z
	wall_kind = wk if wk != "" else ("house" if town else "cliff")
	if wall_kind == "house":
		wall_kind = "house_1"
	seed_v = fmod(rc.position.x * 0.37 + rc.position.y * 0.11, 10.0)
	position = Vector2(rc.get_center().x, rc.end.y)
	set_process(false)
	if wall_kind == "town_wall":
		tex = SpriteSheets.tex(_sk("prop_wall_town"), true)
		if tex != null:
			_use_metrics(_sk("prop_wall_town"))
			fade_rect = Rect2(-wall_size.x / 2, -_used.size.y, wall_size.x, _used.size.y)
		return
	var bcode := _sk("prop_" + wall_kind)
	tex = SpriteSheets.tex(bcode, true)
	if wall_kind in BUILDINGS and tex != null:
		var m := SpriteSheets.prop_metrics(bcode)
		var bw: float = float(m.get("base1", SpriteSheets.orig_size(tex).x)) - float(m.get("base0", 0))
		prop_scale = rc.size.x / maxf(1.0, bw)  # chân nhà rộng đúng bằng khối va chạm, không kéo méo
		_use_metrics(bcode)
		return
	if tex == null and wall_kind == "mine_wall":
		tex = SpriteSheets.tex("prop_cliff", true)
	if tex != null:
		_use_metrics("prop_" + wall_kind if SpriteSheets.tex("prop_" + wall_kind, true) != null else "prop_cliff")
		if wall_kind in STRIP_WALLS:
			fade_rect = Rect2(-wall_size.x / 2, -_used.size.y, wall_size.x, _used.size.y)
		elif wall_kind == "rock":
			prop_scale = _rock_scale()
			fade_rect = Rect2(-wall_size.x / 2, -_used.size.y * prop_scale, wall_size.x, _used.size.y * prop_scale)


## Đá chặn: phóng đều 2 chiều cho vừa khối (không kéo méo); khối dài thì đặt nhiều hòn (xem _draw_rocks).
func _rock_scale() -> float:
	var target := minf(wall_size.x, wall_size.y * 1.6)
	return clampf(target / maxf(1.0, _used.size.x), 0.6, 2.0)


## 1 khúc tường dọc (world.gd cắt tường dọc thành khúc ~48 px để y-sort đúng với nhân vật).
## code = prop_wall_town_v (tường thành) | prop_fence_v (hàng rào chạy Bắc–Nam).
func setup_wall_piece(rc: Rect2, off: float, last: bool, east: bool, code := "prop_wall_town_v") -> void:
	kind = "wall_v"
	wall_kind = "town_wall" if code == "prop_wall_town_v" else "fence_v"
	piece_code = code
	wall_size = rc.size
	wall_off = off
	wall_end = last
	wall_east = east
	position = Vector2(rc.get_center().x, rc.end.y)
	set_process(false)
	tex = SpriteSheets.tex(_sk(code), true)
	if tex != null:
		# ảnh dải dọc: nằm đúng trên khối va chạm (không nâng), lặp theo chiều cao ảnh; tường Đông lật ngang
		_use_metrics(_sk(code))
		fade_rect = Rect2(-_used.size.x / 2, -rc.size.y, _used.size.x, rc.size.y)
		return
	if code != "prop_wall_town_v":
		kind = "wall"  # không có ảnh rào dọc → rào procedural
		wall_kind = "fence"
		return
	tex = SpriteSheets.tex(_sk("prop_wall_town"), true)
	if tex != null:
		_use_metrics(_sk("prop_wall_town"))
		var face := _used.size.y - TOP_BAND
		fade_rect = Rect2(-WALL_W / 2, -rc.size.y - face, WALL_W, rc.size.y + face)


## Bắt đầu tải ảnh của vật (bản web, tra kiểu lazy). true = có ảnh còn chờ (world.gd giữ trong danh sách cần tải).
func need_tex() -> void:
	Assets.need(tex)
	Assets.need(anim_tex)


func waits_tex() -> bool:
	return Assets.waiting(tex) or Assets.waiting(anim_tex)


func _process(delta: float) -> void:
	_t += delta
	# vật động ngoài khung hình (+ lề cho cây / cờ cao): khỏi vẽ lại
	if not get_viewport_rect().grow(480.0).has_point(get_global_transform_with_canvas().origin):
		return
	if anim_tex != null:
		var f := int(_t * anim_fps + _anim_phase) % anim_frames
		if f != _frame:
			_frame = f
			queue_redraw()
		return
	queue_redraw()


func _draw() -> void:
	if tex != null:
		if kind == "wall_v":
			_draw_wall_piece()
		elif kind == "wall" and wall_kind == "town_wall":
			_draw_wall_h()
		elif kind == "wall" and wall_kind in STRIP_WALLS:
			_draw_strip()
		elif kind == "wall" and wall_kind == "rock":
			_draw_rocks()
		elif kind == "wall" and not (wall_kind in BUILDINGS):
			draw_texture_rect(tex, Rect2(-wall_size.x / 2, -wall_size.y - 48, wall_size.x, wall_size.y + 48), false)
		elif anim_tex != null:
			# frame hiện tại của dải animation: cùng khung cắt và pivot với ảnh tĩnh (frame 0)
			var f := maxi(0, _frame)
			var cell := Vector2(anim_cell, anim_cell)
			SpriteSheets.draw_cell(self, anim_tex, Rect2(-_pivot * prop_scale, cell * prop_scale), Rect2(f * anim_cell, 0, anim_cell, anim_cell))
		else:
			# prop đúng tỉ lệ: giữa chân ảnh (pivot) trùng gốc, phóng đều 2 chiều
			if flip_x:
				draw_set_transform(Vector2.ZERO, 0.0, Vector2(-1, 1))
			SpriteSheets.draw_cell(self, tex, Rect2((_used.position - _pivot) * prop_scale, _used.size * prop_scale), _used)
			draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		return
	Cel.ellipse(self, Vector2.ZERO, 30, 10, Pal.FOOT_SHADOW)
	match kind:
		"wall":
			_wall()
		"tree", "pine", "tree_burnt":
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
	if wall_kind in BUILDINGS:
		_house(Vector2(w, max(h, 50.0)))
		return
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


## Vách đá / vách mỏ / hàng rào ngang: lặp ảnh theo bước = bề rộng phần có hình, chân ảnh = mép dưới khối.
## Dải lặp căn giữa khối, phần thừa hai đầu cắt bỏ (không kéo giãn).
func _draw_strip() -> void:
	var tw := _used.size.x
	var w := wall_size.x
	var n := maxi(1, int(ceil(w / tw - 0.02)))
	var x := -n * tw / 2.0
	for i in n:
		var x0 := maxf(x, -w / 2)
		var x1 := minf(x + tw, w / 2)
		if x1 - x0 > 0.5:
			SpriteSheets.draw_cell(self, tex, Rect2(x0, -_used.size.y, x1 - x0, _used.size.y),
				Rect2(_used.position + Vector2(x0 - x, 0), Vector2(x1 - x0, _used.size.y)))
		x += tw


## Đá chặn: 1 hòn phóng đều, khối dài thì xếp nhiều hòn cạnh nhau.
func _draw_rocks() -> void:
	var rw := _used.size.x * prop_scale
	var n := maxi(1, int(round(wall_size.x / rw)))
	var step := (wall_size.x - rw) / maxf(1.0, n - 1.0) if n > 1 else 0.0
	for i in n:
		var cx := -wall_size.x / 2 + rw / 2 + i * step if n > 1 else 0.0
		var dy := -6.0 * float(i % 2)  # so le nhẹ cho đỡ đều
		SpriteSheets.draw_cell(self, tex, Rect2(Vector2(cx, dy) + (_used.position - _pivot) * prop_scale, _used.size * prop_scale), _used)


## Tường thành ngang: lặp ảnh liền mép `prop_wall_town` theo chiều dài (không kéo giãn), chân ảnh = mép dưới khối.
func _draw_wall_h() -> void:
	var tw := _used.size.x
	var x := -wall_size.x / 2
	var x_end := wall_size.x / 2
	while x < x_end - 0.5:
		var w := minf(tw, x_end - x)
		_wall_span(x, w)
		x += w


## 1 ô tường [x, x+w) trừ các khoảng skip_x (ô ảnh luôn bắt đầu ở mép trái ô để vân liền).
func _wall_span(x: float, w: float) -> void:
	var parts: Array = [Vector2(x, x + w)]
	for sk in skip_x:
		var nxt: Array = []
		for pr in parts:
			if sk.y <= pr.x or sk.x >= pr.y:
				nxt.append(pr)
				continue
			if sk.x > pr.x:
				nxt.append(Vector2(pr.x, sk.x))
			if sk.y < pr.y:
				nxt.append(Vector2(sk.y, pr.y))
		parts = nxt
	for pr in parts:
		var pw: float = pr.y - pr.x
		if pw < 0.5:
			continue
		SpriteSheets.draw_cell(self, tex, Rect2(pr.x, -_used.size.y, pw, _used.size.y),
			Rect2(_used.position + Vector2(pr.x - x, 0), Vector2(pw, _used.size.y)))


## Tường thành dọc nhìn 3/4: thấy mặt trên chạy dọc (dải mặt trên của ảnh xoay 90°, nâng cao bằng mặt tiền)
## và mặt tiền ở đầu dưới. Răng cưa quay ra ngoài thành.
func _draw_wall_piece() -> void:
	var face := _used.size.y - TOP_BAND
	var l := wall_size.y
	if tex == SpriteSheets.tex(_sk(piece_code), true):
		var y := -l
		var sy := _used.position.y + fposmod(wall_off, _used.size.y)
		if wall_east:
			draw_set_transform(Vector2.ZERO, 0.0, Vector2(-1, 1))
		while y < -0.5:
			var h := minf(-y, _used.end.y - sy)
			SpriteSheets.draw_cell(self, tex, Rect2(-_used.size.x / 2, y, _used.size.x, h), Rect2(_used.position.x, sy, _used.size.x, h))
			y += h
			sy = _used.position.y
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		return
	var src_x := _used.position.x + fposmod(wall_off, _used.size.x - l) if l < _used.size.x else _used.position.x
	var src := Rect2(src_x, _used.position.y, minf(l, _used.size.x), TOP_BAND)
	if wall_east:
		draw_set_transform(Vector2(-WALL_W / 2, -face), -PI / 2, Vector2(1, WALL_W / TOP_BAND))
	else:
		draw_set_transform(Vector2(WALL_W / 2, -l - face), PI / 2, Vector2(1, WALL_W / TOP_BAND))
	SpriteSheets.draw_cell(self, tex, Rect2(0, 0, l, TOP_BAND), src)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if wall_end:
		var fs := Rect2(_used.position.x + 40, _used.position.y + TOP_BAND, WALL_W, face)
		SpriteSheets.draw_cell(self, tex, Rect2(-WALL_W / 2, -face, WALL_W, face), fs)
		draw_line(Vector2(-WALL_W / 2, -face), Vector2(WALL_W / 2, -face), Pal.OUTLINE, 2)
