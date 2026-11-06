extends Node2D
## Nền bản đồ (docs/YEU_CAU_SPRITE.md §8) cho map lớn 9600×7200:
## Mỗi bản đồ (5 map 4800×3600, nối bằng cổng ở mép) dựng lại renderer này khi `map_change`.
## Vùng (`zones`) có thể là hình chữ nhật hoặc đa giác hữu cơ (`poly`); vùng sau đè vùng trước.
##  - Chia ô 1200×900 (mỗi ô là 1 CanvasItem riêng → Godot tự bỏ qua ô ngoài màn hình).
##  - Có `map_<id>_ground_<cx>_<cy>.png` (mảng 2400×1800, lưới 4×4) → vẽ ảnh đó cho phần map tương ứng.
##  - Không có: texture lặp `terrain_<loại>.png` theo vùng (grass/forest/hill/mine/camp/town), nếu thiếu thì màu procedural.
##  - Decal `decal_<tên>.png` rải tất định theo vùng (không đè đường / sân lát / nước).
##  - Lớp trên: suối (`terrain_water.png`, 1 ảnh hoặc dải 4 frame ngang → 4 fps), đường (`terrain_road.png`), cầu.
## Vật cao (cây, nhà, lều...) KHÔNG vẽ ở đây mà là DecoView y-sort cùng nhân vật (world.gd).

const CHUNK := Vector2(1200, 900)
const IMG_CHUNK := Vector2(2400, 1800)
const ROAD_EDGE := Color("6B4A22")
const GROUNDS := ["grass", "forest", "hill", "mine", "camp", "town"]
## Decal theo vùng (≈3–4 mẫu/vùng). Thiếu file nào thì bỏ mẫu đó.
const DECALS := {
	"grass": ["decal_grass_flowers", "decal_grass_mud", "decal_grass_pebbles", "decal_grass_tufts", "decal_hoa_dai", "decal_co_dam", "decal_soi"],
	"forest": ["decal_forest_leaves", "decal_forest_moss", "decal_forest_petals", "decal_forest_twigs", "decal_la_rung", "decal_hoa_dao", "decal_bun"],
	"hill": ["decal_hill_drygrass", "decal_hill_pebbles", "decal_hill_slab", "decal_co_kho", "decal_da_vun"],
	"mine": ["decal_mine_cracks", "decal_mine_gravel", "decal_mine_ore_chips", "decal_vet_banh_xe"],
	"camp": ["decal_camp_ash", "decal_camp_footprints", "decal_camp_ruts", "decal_camp_straw", "decal_tro_bep", "decal_vet_chan"],
	"town": ["decal_town_leaves", "decal_town_moss", "decal_town_puddle", "decal_town_wheel_marks"],
}
const DECALS_PER_CHUNK := 7
## Màu nền tạm (khi chưa có terrain_<loại>.png) cho các biome giai đoạn 2.
const GROUND_FALLBACK := {"han_camp": "C9A66B", "rice_field": "C8A866", "swamp": "7A5230", "talisman_forest": "374C5A",
	"guangzong": "C8A866", "allied_camp": "B9A27E", "sishui_road": "B7AFA0", "luoyang_burning": "5E5048", "ruined_palace": "B7AFA0",
	"hulao": "8C8579"}

var map: Dictionary = {}
var map_id := "trac_quan"
var size_px := Vector2(9600, 7200)
var zones: Array = []  # [{rect: Rect2, ground: String, poly: PackedVector2Array (rỗng = rect)}]
var roads: Array = []  # [{k, w, pts: PackedVector2Array}]
var water: Array = []
var bridges: Array = []  # Rect2
var safe := Rect2()
var terrain: Dictionary = {}  # ground -> Texture2D
var road_tex: Texture2D = null
var water_frames: Array = []  # Texture2D (1 hoặc 4 frame)
var decal_tex: Dictionary = {}  # name -> Texture2D
var legacy_ground: Texture2D = null

# bản sao hằng số cho lớp con GroundChunk
var img_chunk := IMG_CHUNK
var decals := DECALS.duplicate()
var decals_per_chunk := DECALS_PER_CHUNK

var _water_layer: Node2D
var _road_layer: Node2D
var _water_f := 0
var _water_t := 0.0


func setup(m: Dictionary) -> void:
	map = m
	map_id = str(m.get("id", "trac_quan"))
	size_px = Vector2(float(m.get("w", 9600)), float(m.get("h", 7200)))
	safe = _r(m.get("safe"))
	for z in _arr(m.get("zones")):
		if z is Dictionary:
			var poly := PackedVector2Array()
			for q in _arr(z.get("poly")):
				if q is Array and q.size() >= 2:
					poly.append(Vector2(float(q[0]), float(q[1])))
			if poly.size() < 3:
				poly = PackedVector2Array()
			zones.append({"rect": _r(z.get("rect")), "ground": str(z.get("ground", "grass")), "poly": poly})
	roads = _lines(m.get("roads"))
	water = _lines(m.get("water"))
	for b in _arr(m.get("bridges")):
		bridges.append(_r(b))
	var grounds: Array = GROUNDS.duplicate()
	for z in zones:
		if not (z.ground in grounds):
			grounds.append(z.ground)
	for g in grounds:
		var t := SpriteSheets.tex("terrain_" + g)
		if t != null:
			terrain[g] = t
		# biome mới: decal_<biome>_*.png lấy theo danh sách trong sprites.json
		if not decals.has(g):
			var names: Array = []
			for k in SpriteSheets.manifest():
				if str(k).begins_with("decal_%s_" % g):
					names.append(str(k))
			decals[g] = names
	road_tex = SpriteSheets.tex("terrain_road")
	water_frames = _water_textures()
	for g in decals:
		for n in decals[g]:
			if not decal_tex.has(n):
				var dt := SpriteSheets.tex(n)
				if dt != null:
					decal_tex[n] = dt
	legacy_ground = SpriteSheets.tex("map_%s_ground" % map_id)
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	# ô nền
	var nx := int(ceil(size_px.x / CHUNK.x))
	var ny := int(ceil(size_px.y / CHUNK.y))
	for cy in ny:
		for cx in nx:
			var ch := GroundChunk.new()
			ch.r = self
			ch.rect = Rect2(Vector2(cx, cy) * CHUNK, CHUNK).intersection(Rect2(Vector2.ZERO, size_px))
			ch.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
			add_child(ch)
	_water_layer = Node2D.new()
	_water_layer.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	_water_layer.draw.connect(_draw_water)
	add_child(_water_layer)
	_road_layer = Node2D.new()
	_road_layer.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	_road_layer.draw.connect(_draw_roads)
	add_child(_road_layer)
	set_process(water_frames.size() > 1)


func _process(delta: float) -> void:
	_water_t += delta
	var f := int(_water_t * 4.0) % water_frames.size()
	if f != _water_f:
		_water_f = f
		_water_layer.queue_redraw()


# ------------------------------------------------------------------ dữ liệu

func _arr(v) -> Array:
	return v if v is Array else []


func _r(a) -> Rect2:
	if a is Array and a.size() >= 4:
		return Rect2(float(a[0]), float(a[1]), float(a[2]), float(a[3]))
	return Rect2()


func _lines(v) -> Array:
	var out: Array = []
	for r in _arr(v):
		if not (r is Dictionary):
			continue
		var pts := PackedVector2Array()
		for p in _arr(r.get("pts")):
			if p is Array and p.size() >= 2:
				pts.append(Vector2(float(p[0]), float(p[1])))
		if pts.size() >= 2:
			out.append({"k": str(r.get("k", "main")), "w": float(r.get("w", 128)), "pts": pts})
	return out


## terrain_water.png: 1 ảnh, hoặc dải 4 frame xếp ngang (rộng = 4 × cao).
func _water_textures() -> Array:
	var t := SpriteSheets.tex("terrain_water")
	if t == null:
		return []
	var w := t.get_width()
	var h := t.get_height()
	if w >= h * 4 and h > 0:
		var img := t.get_image()
		if img != null:
			if img.is_compressed():
				img.decompress()
			var out: Array = []
			for i in 4:
				out.append(ImageTexture.create_from_image(img.get_region(Rect2i(i * h, 0, h, h))))
			return out
	return [t]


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
	if GROUND_FALLBACK.has(g):
		return Color(GROUND_FALLBACK[g])
	return Pal.GRASS[0]


func color_of(g: String) -> Color:
	return ground_color(g)


func ground_at(p: Vector2) -> String:
	for i in range(zones.size() - 1, -1, -1):
		var z: Dictionary = zones[i]
		if z.rect.has_point(p) and (z.poly.is_empty() or Geometry2D.is_point_in_polygon(p, z.poly)):
			return z.ground
	return "grass"


func seg_dist(p: Vector2, a: Vector2, b: Vector2) -> float:
	var ab := b - a
	var l2 := ab.length_squared()
	var t: float = 0.0 if l2 == 0.0 else clampf((p - a).dot(ab) / l2, 0.0, 1.0)
	return p.distance_to(a + ab * t)


func on_road_or_water(p: Vector2, pad: float) -> bool:
	for list in [roads, water]:
		for r in list:
			var pts: PackedVector2Array = r.pts
			for i in pts.size() - 1:
				if seg_dist(p, pts[i], pts[i + 1]) < r.w / 2.0 + pad:
					return true
	return false


# ------------------------------------------------------------------ vẽ có texture lặp (toạ độ thế giới)

## Hình chữ nhật phủ texture lặp theo toạ độ thế giới (liền mép giữa các ô).
func tex_rect(ci: CanvasItem, tex: Texture2D, rc: Rect2) -> void:
	ci.draw_texture_rect_region(tex, rc, rc)


func tex_poly(ci: CanvasItem, pts: PackedVector2Array, tex: Texture2D, col := Color.WHITE) -> void:
	if tex == null:
		ci.draw_colored_polygon(pts, col)
		return
	var uvs := PackedVector2Array()
	var ts := Vector2(tex.get_width(), tex.get_height())
	for p in pts:
		uvs.append(p / ts)
	ci.draw_colored_polygon(pts, col, uvs, tex)


func circle_pts(c: Vector2, r: float, n := 14) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in n:
		pts.append(c + Vector2.from_angle(TAU * i / n) * r)
	return pts


## Dải polyline bề rộng w: mỗi đoạn 1 tứ giác + khớp tròn.
func strip(ci: CanvasItem, pts: PackedVector2Array, w: float, tex: Texture2D, col: Color) -> void:
	for i in pts.size() - 1:
		var a := pts[i]
		var b := pts[i + 1]
		var n := (b - a).orthogonal().normalized() * (w / 2.0)
		tex_poly(ci, PackedVector2Array([a + n, b + n, b - n, a - n]), tex, col)
	for p in pts:
		tex_poly(ci, circle_pts(p, w / 2.0, 18), tex, col)


func _draw_water() -> void:
	var tex: Texture2D = water_frames[_water_f] if water_frames.size() > 0 else null
	for r in water:
		strip(_water_layer, r.pts, r.w + 26, null, Pal.shade(Pal.WATER))
		strip(_water_layer, r.pts, r.w, tex, Color.WHITE if tex else Pal.WATER)
		if tex == null:
			# gợn sóng procedural
			var pts: PackedVector2Array = r.pts
			for i in pts.size() - 1:
				var a := pts[i]
				var b := pts[i + 1]
				var n := int(a.distance_to(b) / 90)
				for j in n:
					var p: Vector2 = a.lerp(b, (j + 0.5) / n) + (b - a).orthogonal().normalized() * (sin(j * 2.3) * float(r.w) * 0.25)
					_water_layer.draw_line(p - Vector2(14, 0), p + Vector2(14, 0), Pal.WATER_WAVE, 3)


func _draw_roads() -> void:
	# viền trước (mép #6B4A22 cho đường đất, mép đá cho phố), rồi mặt đường
	for r in roads:
		var street: bool = r.k == "street"
		strip(_road_layer, r.pts, r.w + 16, null, Pal.shade(Pal.PAVING) if street else ROAD_EDGE)
	for r in roads:
		var street: bool = r.k == "street"
		var tex: Texture2D = terrain.get("town") if street else road_tex
		var col: Color = Color.WHITE if tex else (Pal.PAVING.lightened(0.06) if street else Pal.DIRT)
		strip(_road_layer, r.pts, r.w, tex, col)
	# cầu: ván gỗ ngang dòng chảy
	for b in bridges:
		_road_layer.draw_rect(b.grow(6), Pal.OUTLINE)
		_road_layer.draw_rect(b, Pal.WOOD_WALL)
		var y: float = b.position.y + 6
		while y < b.end.y - 4:
			_road_layer.draw_line(Vector2(b.position.x, y), Vector2(b.end.x, y), Pal.shade(Pal.WOOD_WALL), 3)
			y += 22
		_road_layer.draw_rect(Rect2(b.position.x, b.position.y - 8, b.size.x, 10), Pal.shade(Pal.WOOD_WALL))
		_road_layer.draw_rect(Rect2(b.position.x, b.end.y - 2, b.size.x, 10), Pal.shade(Pal.WOOD_WALL))


# ------------------------------------------------------------------ 1 ô nền

class GroundChunk extends Node2D:
	var r  # MapRenderer
	var rect := Rect2()

	func _draw() -> void:
		var R = r
		# 1) ảnh nền vẽ tay theo mảng 2400×1800
		var ci := Vector2i(int(rect.position.x / R.img_chunk.x), int(rect.position.y / R.img_chunk.y))
		var img: Texture2D = SpriteSheets.tex("map_%s_ground_%d_%d" % [R.map_id, ci.x, ci.y])
		if img != null:
			var base: Vector2 = Vector2(ci) * R.img_chunk
			var sc: Vector2 = Vector2(img.get_width(), img.get_height()) / R.img_chunk
			draw_texture_rect_region(img, rect, Rect2((rect.position - base) * sc, rect.size * sc))
			return
		if R.legacy_ground != null:
			var sc2: Vector2 = Vector2(R.legacy_ground.get_width(), R.legacy_ground.get_height()) / R.size_px
			draw_texture_rect_region(R.legacy_ground, rect, Rect2(rect.position * sc2, rect.size * sc2))
			return
		var rng := RandomNumberGenerator.new()
		rng.seed = hash("%s:%d:%d" % [R.map_id, int(rect.position.x), int(rect.position.y)])
		# 2) cỏ nền
		_fill(rect, "grass", rng)
		# 3) các vùng (mép mềm bằng các vệt tròn cùng texture)
		for z in R.zones:
			var zr: Rect2 = z.rect
			var inter := zr.grow(60).intersection(rect)
			if inter.size.x <= 0 or inter.size.y <= 0:
				continue
			var poly: PackedVector2Array = z.poly
			if poly.is_empty():
				_fill(zr.intersection(rect), z.ground, rng)
				_soft_edges(zr, z.ground, rng)
			else:
				_fill_poly(poly, z.ground, rng)
				_soft_poly(poly, z.ground, rng)
		# 4) sân lát đá trong thành
		if R.safe.size.x > 0 and R.terrain.get("town") == null:
			var inter2: Rect2 = R.safe.intersection(rect)
			if inter2.size.x > 0 and inter2.size.y > 0:
				_paving_lines(inter2)
		# 5) decal
		_decals(rng)

	func _fill(rc: Rect2, g: String, rng: RandomNumberGenerator) -> void:
		if rc.size.x <= 0 or rc.size.y <= 0:
			return
		var tex: Texture2D = r.terrain.get(g)
		if tex != null:
			r.tex_rect(self, tex, rc)
			return
		var c: Color = r.color_of(g)
		draw_rect(rc, c)
		# chi tiết procedural
		for i in int(rc.get_area() / 9000):
			var p := Vector2(rng.randf_range(rc.position.x, rc.end.x), rng.randf_range(rc.position.y, rc.end.y))
			_detail(p, g, c, i, rng)

	func _detail(p: Vector2, g: String, c: Color, i: int, rng: RandomNumberGenerator) -> void:
		if g == "grass":
			draw_circle(p, rng.randf_range(10, 26), Pal.GRASS[1 + (i % 2)])
		elif g == "forest":
			draw_circle(p, rng.randf_range(3, 6), Pal.PEACH if rng.randf() < 0.3 else Pal.shade(c))
		elif g in ["hill", "mine", "camp"]:
			Cel.circle(self, p, rng.randf_range(3, 7), c.lightened(0.08), 1.5)
		elif g != "town":
			draw_circle(p, rng.randf_range(3, 6), Pal.shade(c))

	## Vùng đa giác: cắt theo ô này rồi phủ texture / màu, chi tiết chỉ rải bên trong đa giác.
	func _fill_poly(poly: PackedVector2Array, g: String, rng: RandomNumberGenerator) -> void:
		var clip := PackedVector2Array([rect.position, Vector2(rect.end.x, rect.position.y), rect.end, Vector2(rect.position.x, rect.end.y)])
		var parts: Array = Geometry2D.intersect_polygons(poly, clip)
		if parts.is_empty():
			return
		var tex: Texture2D = r.terrain.get(g)
		var c: Color = r.color_of(g)
		for part in parts:
			var pp: PackedVector2Array = part
			if pp.size() < 3:
				continue
			if tex != null:
				r.tex_poly(self, pp, tex)
			else:
				draw_colored_polygon(pp, c)
		if tex != null:
			return
		for i in int(rect.get_area() / 9000):
			var p := Vector2(rng.randf_range(rect.position.x, rect.end.x), rng.randf_range(rect.position.y, rect.end.y))
			if Geometry2D.is_point_in_polygon(p, poly):
				_detail(p, g, c, i, rng)

	## Mép mềm cho vùng đa giác: vệt tròn dọc các cạnh (bỏ cạnh nằm trên mép bản đồ).
	func _soft_poly(poly: PackedVector2Array, g: String, rng: RandomNumberGenerator) -> void:
		if g == "town":
			return
		var tex: Texture2D = r.terrain.get(g)
		var col: Color = r.color_of(g)
		var view := rect.grow(60)
		var sz: Vector2 = r.size_px
		for i in poly.size():
			var a: Vector2 = poly[i]
			var b: Vector2 = poly[(i + 1) % poly.size()]
			if (a.x <= 0 and b.x <= 0) or (a.y <= 0 and b.y <= 0) or (a.x >= sz.x and b.x >= sz.x) or (a.y >= sz.y and b.y >= sz.y):
				continue
			if not Rect2(a, Vector2.ZERO).expand(b).grow(60).intersects(view):
				continue
			var n: int = max(1, int(a.distance_to(b) / 70))
			for j in n:
				var p := a.lerp(b, (j + rng.randf()) / n)
				if not view.has_point(p):
					continue
				var rad := rng.randf_range(30, 52)
				if tex != null:
					r.tex_poly(self, r.circle_pts(p, rad), tex)
				else:
					draw_circle(p, rad, col)

	func _soft_edges(zr: Rect2, g: String, rng: RandomNumberGenerator) -> void:
		if g == "town":
			return
		var tex: Texture2D = r.terrain.get(g)
		var col: Color = r.color_of(g)
		var view := rect.grow(60)
		for edge in 4:
			var a := Vector2()
			var b := Vector2()
			match edge:
				0: a = zr.position; b = Vector2(zr.end.x, zr.position.y)
				1: a = Vector2(zr.position.x, zr.end.y); b = zr.end
				2: a = zr.position; b = Vector2(zr.position.x, zr.end.y)
				_: a = Vector2(zr.end.x, zr.position.y); b = zr.end
			# chỉ phần cạnh nằm trong ô này; bỏ cạnh trùng mép bản đồ
			if (edge == 0 and a.y <= 0) or (edge == 1 and a.y >= r.size_px.y) or (edge == 2 and a.x <= 0) or (edge == 3 and a.x >= r.size_px.x):
				continue
			var seg := Rect2(a, b - a).abs().grow(1)
			var inter := seg.intersection(view)
			if inter.size.x <= 0 and inter.size.y <= 0:
				continue
			var len := a.distance_to(b)
			var n := int(len / 70)
			for i in n:
				var p := a.lerp(b, (i + rng.randf()) / max(1, n))
				if not view.has_point(p):
					continue
				var rad := rng.randf_range(30, 52)
				if tex != null:
					r.tex_poly(self, r.circle_pts(p, rad), tex)
				else:
					draw_circle(p, rad, col)

	func _paving_lines(rc: Rect2) -> void:
		draw_rect(rc, Pal.PAVING)
		var step := 48.0
		var lc := Color(Pal.shade(Pal.PAVING), 0.6)
		var yy: float = floorf(rc.position.y / step) * step
		while yy < rc.end.y:
			if yy >= rc.position.y:
				draw_line(Vector2(rc.position.x, yy), Vector2(rc.end.x, yy), lc, 2)
			var row := int(yy / step)
			var xx: float = floorf(rc.position.x / step) * step + (step / 2 if row % 2 == 1 else 0.0)
			while xx < rc.end.x:
				if xx >= rc.position.x:
					draw_line(Vector2(xx, max(yy, rc.position.y)), Vector2(xx, min(yy + step, rc.end.y)), lc, 2)
				xx += step
			yy += step

	func _decals(rng: RandomNumberGenerator) -> void:
		if r.decal_tex.is_empty():
			return
		for i in r.decals_per_chunk:
			var p := Vector2(rng.randf_range(rect.position.x, rect.end.x), rng.randf_range(rect.position.y, rect.end.y))
			var g: String = r.ground_at(p)
			var names: Array = []
			for n in r.decals.get(g, []):
				if r.decal_tex.has(n):
					names.append(n)
			if names.is_empty() or r.safe.grow(40).has_point(p) or r.on_road_or_water(p, 110):
				continue
			var t: Texture2D = r.decal_tex[names[rng.randi() % names.size()]]
			var sz := Vector2(t.get_width(), t.get_height()) * rng.randf_range(0.8, 1.15)
			var flip := 1.0 if rng.randf() < 0.5 else -1.0
			draw_set_transform(p, 0.0, Vector2(flip, 1))
			draw_texture_rect(t, Rect2(-sz / 2, sz), false)
			draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
