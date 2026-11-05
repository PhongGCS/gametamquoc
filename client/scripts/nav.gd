extends RefCounted
## Dữ liệu điều hướng của 1 bản đồ (từ server: `map.obstacles` + `map.nav`) — dùng chung luật với server (nav.rs):
## va chạm theo CHÂN vật (tròn / hộp / đa giác), lưới điều hướng, A* 8 hướng không cắt góc (AStarGrid2D),
## làm mượt đường bằng line-of-sight, trượt dọc vật cản.
## Mọi toạ độ ở đây là toạ độ THẾ GIỚI (world). world → ô: cell_of(); ô → world: centre(). Màn hình ↔ world do
## camera lo (get_global_mouse_position), nav không bao giờ nhận toạ độ màn hình.

const AGENT_R := 10.0
const BUCKET := 128.0
## A* trên client: giới hạn chiều dài đường (ô) — quá thì vẫn trả đường một phần.
const COST := {"g": 1.2, "r": 1.0, "b": 1.0}

var w := 4800.0
var h := 3600.0
var cell := 32.0
var gw := 0
var gh := 0
var terrain := PackedByteArray()  # mã ký tự RLE: g r b w f x
var walk := PackedByteArray()  # 1 = đi được
## Vật cản: [{"k": kind, "t": "c"|"b"|"p", "c": Vector2, "r": float, "rect": Rect2, "pts": PackedVector2Array, "bb": Rect2}]
var obs: Array = []
var _buckets: Dictionary = {}  # Vector2i -> Array[int]
var _bw := 0
var water: Array = []  # [{"w": float, "pts": PackedVector2Array}]
var bridges: Array = []  # Rect2
var astar: AStarGrid2D = null
var ok := false


func setup(m: Dictionary) -> void:
	w = float(m.get("w", 4800))
	h = float(m.get("h", 3600))
	for r in m.get("water", []):
		if r is Dictionary:
			var pts := PackedVector2Array()
			for q in r.get("pts", []):
				pts.append(Vector2(float(q[0]), float(q[1])))
			water.append({"w": float(r.get("w", 0)), "pts": pts})
	for b in m.get("bridges", []):
		if b is Array and b.size() >= 4:
			bridges.append(Rect2(float(b[0]), float(b[1]), float(b[2]), float(b[3])))
	_bw = int(ceil(w / BUCKET)) + 1
	for o in m.get("obstacles", []):
		if not (o is Array) or o.size() < 2 or not (o[1] is Array):
			continue
		var s: Array = o[1]
		var e := {"k": str(o[0]), "t": str(s[0])}
		match e.t:
			"c":
				e.c = Vector2(float(s[1]), float(s[2]))
				e.r = float(s[3])
				e.bb = Rect2(e.c - Vector2(e.r, e.r), Vector2(e.r, e.r) * 2.0)
			"b":
				e.rect = Rect2(float(s[1]), float(s[2]), float(s[3]), float(s[4]))
				e.bb = e.rect
			"p":
				var pts := PackedVector2Array()
				var i := 1
				while i + 1 < s.size():
					pts.append(Vector2(float(s[i]), float(s[i + 1])))
					i += 2
				e.pts = pts
				var bb := Rect2(pts[0], Vector2.ZERO)
				for p in pts:
					bb = bb.expand(p)
				e.bb = bb
			_:
				continue
		var idx := obs.size()
		obs.append(e)
		var b0 := Vector2i(int(floor(e.bb.position.x / BUCKET)), int(floor(e.bb.position.y / BUCKET)))
		var b1 := Vector2i(int(floor(e.bb.end.x / BUCKET)), int(floor(e.bb.end.y / BUCKET)))
		for by in range(b0.y, b1.y + 1):
			for bx in range(b0.x, b1.x + 1):
				var key := Vector2i(bx, by)
				if not _buckets.has(key):
					_buckets[key] = []
				_buckets[key].append(idx)
	_decode_grid(m.get("nav", {}))


func _decode_grid(nav) -> void:
	if not (nav is Dictionary) or not nav.has("rle"):
		return
	cell = float(nav.get("cell", 32))
	gw = int(nav.get("w", 0))
	gh = int(nav.get("h", 0))
	var n := gw * gh
	terrain.resize(n)
	walk.resize(n)
	var s: String = str(nav.rle)
	var i := 0
	var num := 0
	for ch in s:
		var c := ch.unicode_at(0)
		if c >= 48 and c <= 57:
			num = num * 10 + (c - 48)
			continue
		var run := num if num > 0 else 1
		num = 0
		var wk := 1 if ch in ["g", "r", "b"] else 0
		for _k in run:
			if i < n:
				terrain[i] = c
				walk[i] = wk
			i += 1
	if i != n:
		push_warning("nav: RLE %d ô, cần %d" % [i, n])
		return
	astar = AStarGrid2D.new()
	astar.region = Rect2i(0, 0, gw, gh)
	astar.cell_size = Vector2(cell, cell)
	astar.offset = Vector2(cell / 2.0, cell / 2.0)
	astar.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	astar.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	astar.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	astar.update()
	for y in gh:
		for x in gw:
			var k := y * gw + x
			if walk[k] == 0:
				astar.set_point_solid(Vector2i(x, y), true)
			else:
				astar.set_point_weight_scale(Vector2i(x, y), COST.get(char(terrain[k]), 1.2))
	ok = true


# ------------------------------------------------------------------ chuyển đổi toạ độ

func cell_of(p: Vector2) -> Vector2i:
	return Vector2i(clampi(int(floor(p.x / cell)), 0, maxi(0, gw - 1)), clampi(int(floor(p.y / cell)), 0, maxi(0, gh - 1)))


func centre(c: Vector2i) -> Vector2:
	return Vector2((c.x + 0.5) * cell, (c.y + 0.5) * cell)


func walkable(c: Vector2i) -> bool:
	return c.x >= 0 and c.y >= 0 and c.x < gw and c.y < gh and walk[c.y * gw + c.x] == 1


# ------------------------------------------------------------------ va chạm (giống MapDef::blocked)

func _hit(e: Dictionary, p: Vector2, r: float) -> bool:
	match e.t:
		"c":
			return p.distance_squared_to(e.c) < (e.r + r) * (e.r + r)
		"b":
			var rc: Rect2 = e.rect
			return p.x > rc.position.x - r and p.x < rc.end.x + r and p.y > rc.position.y - r and p.y < rc.end.y + r
		"p":
			if not e.bb.grow(r).has_point(p):
				return false
			if Geometry2D.is_point_in_polygon(p, e.pts):
				return true
			var pts: PackedVector2Array = e.pts
			for i in pts.size():
				var a := pts[i]
				var b := pts[(i + 1) % pts.size()]
				if p.distance_squared_to(Geometry2D.get_closest_point_to_segment(p, a, b)) < r * r:
					return true
	return false


func first_hit(p: Vector2, r: float) -> int:
	var b0 := Vector2i(int(floor((p.x - r) / BUCKET)), int(floor((p.y - r) / BUCKET)))
	var b1 := Vector2i(int(floor((p.x + r) / BUCKET)), int(floor((p.y + r) / BUCKET)))
	for by in range(b0.y, b1.y + 1):
		for bx in range(b0.x, b1.x + 1):
			var l = _buckets.get(Vector2i(bx, by))
			if l == null:
				continue
			for i in l:
				if _hit(obs[i], p, r):
					return i
	return -1


func in_water(p: Vector2, r: float) -> bool:
	for rv in water:
		var pts: PackedVector2Array = rv.pts
		var d := INF
		for i in range(pts.size() - 1):
			d = minf(d, p.distance_to(Geometry2D.get_closest_point_to_segment(p, pts[i], pts[i + 1])))
		if d < rv.w / 2.0 + r * 0.5:
			for b in bridges:
				if b.has_point(p):
					return false
			return true
	return false


func blocked(p: Vector2, r: float) -> bool:
	if p.x < r or p.y < r or p.x > w - r or p.y > h - r:
		return true
	if first_hit(p, r) >= 0:
		return true
	return in_water(p, r)


## Tâm vật cản tròn (cây, đá, NPC) tại p — để trượt vòng quanh (giống Collision::round_at).
func round_at(p: Vector2, r: float):
	var i := first_hit(p, r)
	if i < 0:
		return null
	var e: Dictionary = obs[i]
	if e.t == "c":
		return e.c
	if e.t == "p":
		return e.bb.get_center()
	return null


## Bước di chuyển có trượt — giống hệt nav::slide trên server (dự đoán khớp với server).
func slide(p: Vector2, d: Vector2, amount: float, r: float) -> Vector2:
	var f := p + d * amount
	if not blocked(f, r):
		return f
	var major_x := absf(d.x) >= absf(d.y)
	var tries := [Vector2(d.x, 0), Vector2(0, d.y)] if major_x else [Vector2(0, d.y), Vector2(d.x, 0)]
	for a in tries:
		if absf(a.x) + absf(a.y) > 0.01:
			var q: Vector2 = p + a * amount
			if not blocked(q, r):
				return q
	var hh := 0.70710678
	for sgn in [1.0, -1.0]:
		var rv := Vector2(d.x * hh - d.y * sgn * hh, d.x * sgn * hh + d.y * hh)
		var q2: Vector2 = p + rv * amount * 0.9
		if not blocked(q2, r):
			return q2
	var c = round_at(f, r)
	if c != null:
		var o: Vector2 = p - c
		var l := o.length()
		if l > 0.01:
			var t1 := Vector2(-o.y / l, o.x / l)
			var t := t1 if t1.dot(d) >= -0.001 else -t1
			if t.dot(d) > -0.2:
				var q3 := p + t * amount * 0.95
				if not blocked(q3, r):
					return q3
	return p


# ------------------------------------------------------------------ tìm đường

func nearest_walkable(c: Vector2i, max_r: int) -> Vector2i:
	if walkable(c):
		return c
	for r in range(1, max_r + 1):
		var best := Vector2i(-1, -1)
		var bd := 1 << 30
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				if absi(dx) != r and absi(dy) != r:
					continue
				var q := c + Vector2i(dx, dy)
				if walkable(q) and dx * dx + dy * dy < bd:
					bd = dx * dx + dy * dy
					best = q
		if best.x >= 0:
			return best
	return Vector2i(-1, -1)


## Hành lang thẳng a→b rộng 2·half: mọi ô chạm vào đều đi được (giống NavGrid::los).
func los(a: Vector2, b: Vector2, half := AGENT_R * 0.7) -> bool:
	var dv := b - a
	var l := dv.length()
	var steps := maxi(1, int(ceil(l / (cell * 0.25))))
	var nrm := Vector2(-dv.y, dv.x) / l * half if l > 0 else Vector2.ZERO
	for i in steps + 1:
		var p := a + dv * (float(i) / steps)
		if not walkable(cell_of(p)) or not walkable(cell_of(p + nrm)) or not walkable(cell_of(p - nrm)):
			return false
	return true


func smooth(pts: Array) -> Array:
	if pts.size() <= 2:
		return pts.duplicate()
	var out := [pts[0]]
	var i := 0
	while i < pts.size() - 1:
		var j := pts.size() - 1
		while j > i + 1 and not los(pts[i], pts[j]):
			j -= 1
		out.append(pts[j])
		i = j
	return out


## Đường từ `from` tới `to` (toạ độ world). Đích bị chặn → ô đi được gần nhất (`adjusted`).
## Trả về {"pts": [Vector2...] (không gồm from), "goal": Vector2, "reached": bool, "adjusted": bool, "raw": int}.
func find_path(from: Vector2, to: Vector2) -> Dictionary:
	var res := {"pts": [], "goal": from, "reached": false, "adjusted": false, "raw": 0}
	if not ok:
		res.pts = [to]
		res.goal = to
		res.reached = true
		return res
	var s := nearest_walkable(cell_of(from), 6)
	var gc := cell_of(to)
	var target_free := walkable(gc) and not blocked(to, AGENT_R)
	var g := nearest_walkable(gc, 16)
	if s.x < 0 or g.x < 0:
		return res
	var goal := to if target_free else centre(g)
	if los(from, goal):
		res.pts = [goal]
		res.goal = goal
		res.reached = true
		res.adjusted = not target_free
		return res
	var ids: Array[Vector2i] = astar.get_id_path(s, g, true)
	if ids.is_empty():
		return res
	res.raw = ids.size()
	var reached := ids[ids.size() - 1] == g
	var pts := []
	for c in ids:
		pts.append(centre(c))
	pts[0] = from
	if reached:
		pts[pts.size() - 1] = goal
	var sm := smooth(pts)
	sm.remove_at(0)
	res.pts = sm
	res.reached = reached
	res.goal = goal if reached else (sm[sm.size() - 1] if not sm.is_empty() else from)
	res.adjusted = (not target_free) or (not reached)
	return res
