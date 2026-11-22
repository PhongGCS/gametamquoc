extends Node2D
## Thế giới: bản đồ, entity (y-sort cùng vật thể), camera, dự đoán chuyển động, chạm để chọn / đi tới / khai thác.

const EntityView := preload("res://scripts/entity_view.gd")
const DecoView := preload("res://scripts/deco_view.gd")
const NodeView := preload("res://scripts/node_view.gd")
const MapRenderer := preload("res://scripts/map_renderer.gd")
const Fx := preload("res://scripts/fx.gd")
const PortalView := preload("res://scripts/portal_view.gd")
const Nav := preload("res://scripts/nav.gd")
const NavDebug := preload("res://scripts/nav_debug.gd")
const GroundView := preload("res://scripts/ground_view.gd")
const PICKUP_RANGE := 100.0

const BASE_SPEED := 200.0
const PLAYER_R := 10.0
const NPC_RANGE := 140.0
const GATHER_RANGE := 64.0
## Số người chơi khác tối đa được vẽ (gần nhất); quá MAX_NAMES người trên màn hình thì ẩn tên.
const MAX_OTHERS := 60
const MAX_NAMES := 30
## Người chơi khác gần nhất được vẽ đủ lớp đồ; xa hơn vẽ gọn (thân + tóc + vũ khí thường, không vòng sáng, không hiệu
## ứng chiêu) → đông người không nạp ảnh đồ riêng của từng người. Máy bật "Ảnh nhẹ" dùng FULL_DRAW_LOW.
const FULL_DRAW := 16
const FULL_DRAW_LOW := 8

var ground: Node2D
var portals: Node2D  # cổng sang bản đồ khác (PortalView)
var ground_items: Node2D  # đồ nằm trên đất (GroundView)
var ysort: Node2D
var fx: Node2D
var cam: Camera2D

var entities: Dictionary = {}  # id -> EntityView
var npc_views: Dictionary = {}  # npc_id -> EntityView
var node_views: Dictionary = {}  # node_id -> NodeView
var walls: Array = []  # Rect2
## Vật cao (nhà, cổng, tường, cây có ảnh) — làm mờ khi nhân vật mình đứng khuất sau.
var fade_views: Array = []
## Bản web: nhà cửa / cây cối dựng sẵn cả bản đồ nhưng ảnh chưa tải (SpriteSheets.tex lazy) — _need_decos tải khi vật
## vào gần khung hình (NEED_MARGIN), đi tới đâu tải tới đó.
var _lazy_decos: Array = []
var _need_t := 0.0
const NEED_MARGIN := 700.0
var _reveal_seq := 0
const WALL_PIECE := 48.0
const FADE_ALPHA := 0.45
## Chỉ vật đủ cao mới làm mờ (nhà, cổng, tháp, tường) — đèn lồng, sạp, bảng không mờ.
const FADE_MIN_H := 150.0
var map_size := Vector2(3200, 2400)

var me_view = null
var pred_pos := Vector2.ZERO
var server_pos := Vector2.ZERO
var has_pos := false
var target_id := -1
var joy := Vector2.ZERO  # từ HUD
var _sent_dir := Vector2(99, 99)
var _resend_t := 0.0

# tự đi tới: {"kind":"npc"|"node"|"cast"|"point", ...}
var goal: Dictionary = {}

# tìm đường (docs/PATHFINDING.md): A* trên lưới của server, làm mượt, đi theo waypoint; server vẫn kiểm va chạm
var nav = null  # nav.gd của bản đồ hiện tại
var nav_debug = null  # nav_debug.gd: đánh dấu đích + lớp debug (F3 / "/nav")
var path: Array = []  # waypoint (world) còn phải đi, đã làm mượt
var path_raw: Array = []  # đường A* thô (debug)
var path_goal := Vector2.ZERO  # đích đã dùng khi tính đường (có thể đã dời sang ô đi được gần nhất)
var _path_for := Vector2(-1e9, -1e9)  # vị trí mục tiêu lúc tính đường (mục tiêu di chuyển > REPATH_DIST → tính lại)
var _repath_cd := 0.0
var _stuck_t := 0.0
var _stuck_n := 0
var _prog_pos := Vector2.ZERO
var path_ms := 0.0  # thời gian A* lần gần nhất (debug)
const REPATH_DIST := 48.0
const REPATH_MIN_S := 0.3  # không tính đường quá ~3 lần/giây (không bao giờ mỗi frame)
const WAYPOINT_R := 10.0

# đổi bản đồ
var fade_layer: CanvasLayer
var fade_rect: ColorRect
var title_label: Label
var _fade_tw: Tween
var _title_tw: Tween
var _transit := false  # đang tối màn hình chờ dựng bản đồ mới
var _held: Array = []  # snap đến trong lúc chuyển


func setup() -> void:
	cam = Camera2D.new()
	cam.position_smoothing_enabled = true
	cam.position_smoothing_speed = 10.0
	add_child(cam)
	cam.make_current()
	_build_fade()
	_build_map(G.map)
	var sp = G.map.get("spawn", [map_size.x / 2, map_size.y / 2])
	if sp is Array and sp.size() >= 2:
		pred_pos = Vector2(float(sp[0]), float(sp[1]))
		cam.position = pred_pos
	Net.message.connect(_on_message)
	G.me_changed.connect(_refresh_npc_markers)
	G.settings_changed.connect(_apply_visibility)
	G.chat_received.connect(_on_chat_bubble)
	G.quest_story.connect(_on_quest_story)
	G.quest_escort.connect(_on_quest_escort)
	_refresh_npc_markers()
	_show_title(str(G.map.get("name", "")), 0.0)
	if Assets.on():
		# bản web: ảnh tải theo nhu cầu → màn đen tới khi ảnh quanh chỗ đứng tải xong (tối đa 8 s) rồi mới sáng
		fade_rect.color.a = 1.0
		_need_decos(0.0, true)
		_reveal(8.0, 0.4)


## Dựng mọi thứ của 1 bản đồ: nền, cổng, tường/vật thể, node, NPC. Gọi lại khi `map_change`.
func _build_map(m: Dictionary) -> void:
	map_size = Vector2(float(m.get("w", 3200)), float(m.get("h", 2400)))
	DecoView.wall_skin = str(m.get("wall_skin", ""))
	ground = MapRenderer.new()
	add_child(ground)
	move_child(ground, 0)
	ground.setup(m)
	portals = Node2D.new()
	add_child(portals)
	move_child(portals, 1)
	for p in _arr(m.get("portals")):
		if p is Dictionary:
			var pv := PortalView.new()
			pv.setup(p, map_size)
			portals.add_child(pv)
	ground_items = GroundView.new()
	add_child(ground_items)
	move_child(ground_items, 2)
	ysort = Node2D.new()
	ysort.y_sort_enabled = true
	add_child(ysort)
	move_child(ysort, 3)
	fx = Fx.new()
	fx.world = self
	fx.z_index = 5
	add_child(fx)
	move_child(fx, 4)
	# hiệu ứng mặt đất (blend thường) nằm dưới nhân vật / prop: chuyển lớp `ground` của Fx xuống trước ysort
	fx.remove_child(fx.ground)
	fx.ground.show_behind_parent = false  # nếu không sẽ vẽ trước cả nền map (con của world)
	add_child(fx.ground)
	move_child(fx.ground, 2)
	cam.limit_left = 0
	cam.limit_top = 0
	cam.limit_right = int(map_size.x)
	cam.limit_bottom = int(map_size.y)
	# tường / vật thể / node / npc
	var safe := _rect(m.get("safe"))
	var wl = m.get("walls", [])
	var wk = m.get("wall_kinds", [])
	if wl is Array:
		for i in wl.size():
			var rc := _rect(wl[i])
			if rc.size.x <= 0:
				continue
			walls.append(rc)
			var town := safe.size.x > 0 and safe.grow(10).has_point(rc.get_center())
			var k := str(wk[i]) if wk is Array and i < wk.size() else ("house" if town else "cliff")
			if k == "hidden":
				continue  # chỉ để va chạm (hình là prop riêng, ví dụ tường ải Hổ Lao)
			var fence_v: bool = k == "fence_v" or (k == "fence" and rc.size.y > rc.size.x * 2.0)
			if fence_v:
				k = "fence_v"
			var vert_code := ""
			if k == "town_wall" and rc.size.y > rc.size.x * 2.0 and SpriteSheets.tex("prop_wall_town") != null:
				vert_code = "prop_wall_town_v"
			elif fence_v:
				vert_code = "prop_fence_v"
			if vert_code != "":
				# tường / rào dọc: cắt khúc 48 px, mỗi khúc y-sort riêng (nhân vật đi dọc tường bị che đúng chỗ)
				var east := k == "town_wall" and rc.get_center().x > safe.get_center().x
				var off := 0.0
				while off < rc.size.y - 0.5:
					var l := minf(WALL_PIECE, rc.size.y - off)
					var pv := DecoView.new()
					pv.setup_wall_piece(Rect2(rc.position.x, rc.position.y + off, rc.size.x, l), off, off + l >= rc.size.y - 0.5, east, vert_code)
					ysort.add_child(pv)
					_fade_add(pv)
					off += l
				continue
			var dv := DecoView.new()
			dv.setup_wall(rc, town, zone_at(rc.get_center()), k)
			ysort.add_child(dv)
			_fade_add(dv)
	for d in _arr(m.get("deco")):
		if d is Dictionary:
			var dv2 := DecoView.new()
			var p := Vector2(float(d.get("x", 0)), float(d.get("y", 0)))
			dv2.setup(str(d.get("k", "rock")), p, zone_at(p))
			ysort.add_child(dv2)
			_fade_add(dv2)
	_hide_walls_under_gates()
	nav = Nav.new()
	nav.setup(m)
	nav_debug = NavDebug.new()
	nav_debug.world = self
	nav_debug.z_index = 6
	nav_debug.on = G.nav_debug
	add_child(nav_debug)
	for n in _arr(m.get("nodes")):
		if n is Dictionary:
			var nv := NodeView.new()
			nv.setup(n)
			ysort.add_child(nv)
			node_views[nv.node_id] = nv
	for n in G.npcs_here():
		var ev := EntityView.new()
		var inf: Dictionary = n.duplicate()
		inf["k"] = "n"
		inf["n"] = str(n.get("name", ""))
		inf["id_str"] = str(n.get("id", ""))
		inf["id"] = 0
		ev.setup_from(inf)
		ysort.add_child(ev)
		npc_views[str(n.get("id", ""))] = ev


func _clear_map() -> void:
	var fx_ground: Node = fx.ground if fx != null and is_instance_valid(fx) else null
	# free() ngay (không queue_free): ảnh của bản đồ cũ phải được giải phóng TRƯỚC khi _build_map nạp ảnh bản đồ mới,
	# không thì bộ nhớ đỉnh = cũ + mới (điện thoại bị giết tab khi qua cổng)
	for n in [ground, portals, ground_items, ysort, fx, fx_ground]:
		if n != null and is_instance_valid(n):
			remove_child(n)
			n.free()
	ground = null
	portals = null
	ground_items = null
	ysort = null
	fx = null
	entities.clear()
	npc_views.clear()
	escort_views.clear()
	node_views.clear()
	walls.clear()
	fade_views.clear()
	_lazy_decos.clear()
	me_view = null
	target_id = -1
	goal = {}
	_clear_path()
	if nav_debug != null and is_instance_valid(nav_debug):
		remove_child(nav_debug)
		nav_debug.free()
	nav_debug = null
	nav = null


# ------------------------------------------------------------------ đổi bản đồ (cổng ở mép map)

func _build_fade() -> void:
	fade_layer = CanvasLayer.new()
	fade_layer.layer = 20
	add_child(fade_layer)
	fade_rect = ColorRect.new()
	fade_rect.color = Color(Pal.OUTLINE, 0.0)
	fade_rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	fade_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fade_layer.add_child(fade_rect)
	title_label = Label.new()
	title_label.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	title_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	title_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	title_label.add_theme_font_override("font", G.title_font)
	title_label.add_theme_font_size_override("font_size", 64)
	title_label.add_theme_color_override("font_color", Pal.UI_TITLE)
	title_label.add_theme_color_override("font_outline_color", Pal.OUTLINE)
	title_label.add_theme_constant_override("outline_size", 14)
	title_label.modulate.a = 0.0
	fade_layer.add_child(title_label)


## Tên bản đồ to giữa màn hình rồi mờ dần (delay = chờ trước khi mờ).
func _show_title(t: String, delay: float) -> void:
	if title_label == null or t == "":
		return
	title_label.text = t
	if _title_tw:
		_title_tw.kill()
	title_label.modulate.a = 1.0
	_title_tw = create_tween()
	_title_tw.tween_interval(delay + 1.4)
	_title_tw.tween_property(title_label, "modulate:a", 0.0, 0.8)


## `map_change {map, x, y, ch}`: tối dần → dọn & dựng bản đồ mới → sáng dần.
## Trong lúc tối, `snap` được giữ lại và phát lại sau khi dựng xong (entity của bản đồ mới).
func _begin_map_change(d: Dictionary) -> void:
	var m = d.get("map", {})
	if not (m is Dictionary):
		return
	var pos := Vector2(float(d.get("x", 0)), float(d.get("y", 0)))
	if _fade_tw:
		_fade_tw.kill()
	_transit = true
	_reveal_seq += 1  # bỏ lượt chờ sáng màn của lần qua cổng trước (nếu còn)
	_held.clear()
	goal = {}
	WebLog.note("qua cổng %s → %s (%s, %d ảnh nạp)" % [G.map_id(), str(m.get("id", "?")), WebLog.mem_text(), SpriteSheets._cache.size()])
	_show_title(str(m.get("name", "")), 0.6)
	_fade_tw = create_tween()
	_fade_tw.tween_property(fade_rect, "color:a", 1.0, 0.25)
	_fade_tw.tween_callback(_swap_map.bind(m, pos))
	if Assets.on():
		_fade_tw.tween_callback(_reveal.bind(6.0, 0.5))  # bản web: chờ ảnh của bản đồ mới tải xong rồi mới sáng
	else:
		_fade_tw.tween_interval(0.3)
		_fade_tw.tween_property(fade_rect, "color:a", 0.0, 0.5)


func _swap_map(m: Dictionary, pos: Vector2) -> void:
	var t0 := Time.get_ticks_msec()
	_clear_map()
	SpriteSheets.clear_cache()
	GearDraw.clear_cache()
	WebLog.note("dọn bản đồ cũ xong (%s), dựng %s" % [WebLog.mem_text(), str(m.get("id", "?"))])
	_build_map(m)
	WebLog.note("dựng xong %s trong %d ms (%s)" % [str(m.get("id", "?")), Time.get_ticks_msec() - t0, WebLog.mem_text()])
	pred_pos = pos
	server_pos = pos
	has_pos = true
	cam.position = pos
	cam.reset_smoothing()
	_transit = false
	_need_decos(0.0, true)
	var held := _held.duplicate()
	_held.clear()
	for sd in held:
		_on_snap(sd)
	_refresh_npc_markers()


## Màn đen chờ ảnh tải xong (Assets.wait_idle, tối đa `max_wait` giây) rồi sáng dần trong `fade_s` giây.
## Lần qua cổng mới bắt đầu trong lúc chờ → _reveal_seq đổi → lượt chờ cũ bỏ.
func _reveal(max_wait: float, fade_s: float) -> void:
	_reveal_seq += 1
	var seq := _reveal_seq
	var t0 := Time.get_ticks_msec()
	await Assets.wait_idle(max_wait)
	if seq != _reveal_seq or not is_inside_tree():
		return
	WebLog.note("ảnh bản đồ %s tải xong sau %d ms (%s; %s)" % [G.map_id(), Time.get_ticks_msec() - t0, Assets.stats_text(),
		WebLog.mem_text()])
	if _fade_tw:
		_fade_tw.kill()
	_fade_tw = create_tween()
	_fade_tw.tween_property(fade_rect, "color:a", 0.0, fade_s)


## Tải ảnh nhà cửa / cây cối sắp vào khung hình (4 lần / giây; `now` = xét ngay).
func _need_decos(delta: float, now := false) -> void:
	if _lazy_decos.is_empty():
		return
	_need_t -= delta
	if _need_t > 0.0 and not now:
		return
	_need_t = 0.25
	var view := get_viewport_rect().size / (cam.zoom if cam else Vector2.ONE)
	var r := Rect2(pred_pos - view / 2.0, view).grow(NEED_MARGIN)
	var i := _lazy_decos.size() - 1
	while i >= 0:
		var dv = _lazy_decos[i]
		if not is_instance_valid(dv) or not dv.waits_tex():
			_lazy_decos.remove_at(i)
		elif r.has_point(dv.position) or r.intersects(Rect2(dv.position + dv.fade_rect.position, dv.fade_rect.size)):
			dv.need_tex()
			_lazy_decos.remove_at(i)
		i -= 1


func _arr(v) -> Array:
	return v if v is Array else []


func _rect(a) -> Rect2:
	if a is Array and a.size() >= 4:
		return Rect2(float(a[0]), float(a[1]), float(a[2]), float(a[3]))
	return Rect2()


## Loại nền tại điểm p — vùng sau đè vùng trước (cùng thứ tự vẽ của map_renderer).
func zone_at(p: Vector2) -> String:
	var zs := _arr(G.map.get("zones"))
	for i in range(zs.size() - 1, -1, -1):
		var z = zs[i]
		if not (z is Dictionary) or not _rect(z.get("rect")).has_point(p):
			continue
		var poly = z.get("poly")
		if poly is Array and poly.size() >= 3:
			var pts := PackedVector2Array()
			for q in poly:
				if q is Array and q.size() >= 2:
					pts.append(Vector2(float(q[0]), float(q[1])))
			if not Geometry2D.is_point_in_polygon(p, pts):
				continue
		return str(z.get("ground", "grass"))
	return "grass"


func my_pos() -> Vector2:
	return pred_pos


func entity_pos(id: int):
	if id == G.my_id:
		return pred_pos
	var e = entities.get(id)
	if e:
		return e.position
	return null


# ------------------------------------------------------------------ mạng

func _on_message(t: String, d: Dictionary) -> void:
	match t:
		"map_change":
			_begin_map_change(d)
		"snap":
			if _transit:
				_held.append(d)
			else:
				_on_snap(d)
		"ent":
			# thông tin tĩnh đổi (lên cấp, đổi bang, lên/xuống ngựa) cho entity đang thấy
			var l = d.get("e", [])
			if l is Array:
				for e in l:
					if e is Dictionary:
						var ev = entities.get(int(e.get("id", -1)))
						if ev:
							for k in e:
								ev.info[k] = e[k]
							if str(e.get("k", "")) == "p" and not e.has("gear"):
								ev.info.erase("gear")  # tháo hết đồ mới → server bỏ khoá gear
		"fx":
			if _transit or fx == null:
				return
			var k := str(d.get("k", ""))
			match k:
				"dmg":
					var id := int(d.get("id", -1))
					fx.damage(id, int(d.get("v", 0)), d.get("crit", false) == true, d.get("heal", false) == true, id == G.my_id)
					var ev = entities.get(id)
					if ev and not d.get("heal", false):
						ev.flash()
				"miss":
					fx.miss(int(d.get("id", -1)))
				"lvup":
					fx.level_up(int(d.get("id", -1)))
				"warn":
					fx.warn(Vector2(float(d.get("x", 0)), float(d.get("y", 0))), float(d.get("r", 100)), float(d.get("ms", 1000)))
				"skill":
					fx.skill(d)
					var src = entities.get(int(d.get("src", -1)))
					if src and str(d.get("skill", "")) == "boss_slam" and src.anim != "skill":
						# server phát cú đập lúc chùy chạm đất = frame 5 hàng "skill" (10 fps) — snap "skill" bị lỡ thì nhảy thẳng tới frame đó
						src.set_local_anim("skill")
						src.t = 0.5
					if src and int(d.get("src", -1)) != G.my_id:
						var at := Vector2(float(d.get("x", src.position.x)), float(d.get("y", src.position.y)))
						if abs(at.x - src.position.x) > 4:
							src.facing = 1 if at.x > src.position.x else -1
		"me":
			if d.get("dead", false):
				goal = {}


## snap: e = [[id, x, y, hp, mhp, a, f, d], ...] chỉ các entity đổi trạng thái; gone = id rời tầm nhìn.
## Thông tin tĩnh (tên, cấp, hệ...) lấy từ G.ents (message `ent`).
func _on_snap(d: Dictionary) -> void:
	var gone = d.get("gone", [])
	if gone is Array:
		for gid in gone:
			var id := int(gid)
			if id == G.my_id:
				continue
			G.ents.erase(id)
			var ev2 = entities.get(id)
			if ev2:
				entities.erase(id)
				if ev2 == me_view:
					me_view = null
				ev2.queue_free()
			if id == target_id:
				target_id = -1
	var list = d.get("e", [])
	if list is Array:
		for a in list:
			if not (a is Array) or a.size() < 8:
				continue
			var id := int(a[0])
			var e: Dictionary = G.ents.get(id, {"id": id, "k": "m" if id >= 1000000 else "p"}).duplicate()
			e["id"] = id
			e["x"] = a[1]
			e["y"] = a[2]
			e["hp"] = a[3]
			e["mhp"] = a[4]
			e["a"] = a[5]
			e["f"] = a[6]
			e["d"] = a[7]
			var ev = entities.get(id)
			if ev == null:
				ev = EntityView.new()
				ev.setup_from(e)
				ev.is_me = (id == G.my_id)
				ysort.add_child(ev)
				entities[id] = ev
				if ev.is_me:
					me_view = ev
			if id == G.my_id:
				_on_my_snap(ev, e)
			else:
				ev.push(e)
	var ns = d.get("nodes", [])
	if ns is Array:
		for n in ns:
			if n is Array and n.size() >= 2:
				var nv = node_views.get(int(n[0]))
				if nv:
					nv.set_active(int(n[1]) == 1)
	_apply_visibility()


## Chỉ vẽ MAX_OTHERS người chơi khác gần nhất (hoặc ẩn hết nếu bật "Ẩn người chơi khác");
## đông quá MAX_NAMES người trên màn hình thì ẩn tên cho đỡ rối.
func _apply_visibility() -> void:
	var others: Array = []
	for id in entities:
		var ev = entities[id]
		if ev.kind == "p" and not ev.is_me:
			others.append(ev)
	var me_p := pred_pos
	if G.hide_others:
		for ev in others:
			ev.visible = ev.id == target_id
			ev.lite = false
		_npc_names(me_p)
		return
	var full_n := FULL_DRAW_LOW if G.low_tex else FULL_DRAW
	if others.size() > full_n:
		others.sort_custom(func(a, b): return a.position.distance_squared_to(me_p) < b.position.distance_squared_to(me_p))
	var vis_count := 0
	var view := get_viewport_rect().size / (cam.zoom if cam else Vector2.ONE)
	var screen := Rect2(me_p - view / 2, view)
	for i in others.size():
		var ev = others[i]
		ev.visible = i < MAX_OTHERS or ev.id == target_id
		ev.lite = i >= full_n and ev.id != target_id
		if ev.visible and screen.has_point(ev.position):
			vis_count += 1
	var names := vis_count <= MAX_NAMES
	for ev in others:
		ev.show_name = names or ev.id == target_id
	_npc_names(me_p)


## Hiệu ứng chiêu của người chơi khác bị bỏ: bật "Ẩn hiệu ứng chiêu người khác", hoặc người đó đang vẽ gọn / bị ẩn
## (đông người, ở xa) → khỏi nạp ảnh hiệu ứng (mỗi sheet vài MB).
func skip_fx_of(src_id) -> bool:
	if src_id == null:
		return false
	var ev = entities.get(int(src_id))
	if ev == null or not is_instance_valid(ev) or ev.kind != "p" or ev.is_me:
		return false
	return G.hide_fx or ev.lite or not ev.visible


const NPC_NAME_DIST := 280.0


## Tên NPC chỉ hiện khi ở gần (đỡ chồng nhãn); dấu !/? vẫn luôn hiện.
func _npc_names(me_p: Vector2) -> void:
	for nid in npc_views:
		var nv = npc_views[nid]
		var near: bool = nv.position.distance_to(me_p) <= NPC_NAME_DIST
		if nv.show_name != near:
			nv.show_name = near
			nv.queue_redraw()


func _on_my_snap(ev, e: Dictionary) -> void:
	ev.info = e
	server_pos = Vector2(float(e.get("x", 0)), float(e.get("y", 0)))
	if not has_pos or server_pos.distance_to(pred_pos) > 160:
		pred_pos = server_pos
		has_pos = true
		cam.position = pred_pos
		cam.reset_smoothing()
	var a := str(e.get("a", "idle"))
	if a == "hurt":
		ev.flash()
	elif a in ["atk", "cast", "dead", "gather"]:
		ev.set_local_anim(a)
	elif ev.anim in ["dead", "gather"] and a in ["idle", "walk"]:
		ev.set_local_anim(a)


# ------------------------------------------------------------------ vòng lặp

func _process(delta: float) -> void:
	SpriteSheets.tick()  # bộ đệm ảnh có hạn: bỏ ảnh lâu không vẽ (điện thoại ít bộ nhớ)
	var dirv := _input_dir()
	var dead: bool = G.me.get("dead", false) == true
	if dead:
		dirv = Vector2.ZERO
	_repath_cd -= delta
	if dirv != Vector2.ZERO:
		if not goal.is_empty():
			goal = {}  # điều khiển tay (joystick / phím) huỷ tự đi
			_clear_path()
	elif not goal.is_empty():
		_check_stuck(delta)
		dirv = _goal_dir()
	elif not path.is_empty():
		_clear_path()
	_send_dir(dirv, delta)
	if _transit:
		return
	# dự đoán
	if has_pos and not dead:
		var step := dirv * _speed() * delta
		pred_pos = _move(pred_pos, step)
		# hoà giải mềm với server
		var err := server_pos - pred_pos
		if dirv == Vector2.ZERO:
			pred_pos += err * min(1.0, delta * 8.0)
		elif err.length() > 48:
			pred_pos += err * min(1.0, delta * 2.0)
	elif has_pos:
		pred_pos = pred_pos.lerp(server_pos, min(1.0, delta * 10))
	if me_view:
		me_view.position = pred_pos
		if dirv != Vector2.ZERO:
			if abs(dirv.x) > 0.2:
				me_view.facing = 1 if dirv.x > 0 else -1
			me_view.dir = ("down" if dirv.y > 0 else "up") if abs(dirv.y) > abs(dirv.x) else "side"
			if me_view.anim in ["idle", "walk", "gather"] or (me_view.anim in ["atk", "cast"] and me_view.t > 0.45):
				me_view.set_local_anim("walk")
		elif me_view.anim == "walk":
			me_view.set_local_anim("idle")
		elif me_view.anim in ["atk", "cast"] and me_view.t > 0.6:
			me_view.set_local_anim("idle")
		me_view.gather_progress = _gather_progress()
	cam.position = pred_pos
	_need_decos(delta)
	_update_target_mark()
	_update_fade(delta)
	_audio_tick(delta, dirv, dead)


# ------------------------------------------------------------------ âm thanh (Snd)

var _step_t := 0.0
var _gather_t := 0.0
var _boss_t := 0.0
const STEP_EVERY := 0.36
const BOSS_MUSIC_R := 900.0  # nhạc đánh boss khi boss sống trong bán kính này


## Bước chân / vó ngựa / tiếng khai thác của mình + bật nhạc boss khi boss sống ở gần.
func _audio_tick(delta: float, dirv: Vector2, dead: bool) -> void:
	var moving := dirv != Vector2.ZERO and not dead
	var riding: bool = G.me.get("riding", false) == true
	Snd.set_gallop(moving and riding)
	if moving and not riding:
		_step_t -= delta
		if _step_t <= 0.0:
			_step_t = STEP_EVERY
			Snd.footstep(zone_at(pred_pos))
	else:
		_step_t = 0.05
	var g = G.me.get("gathering", null)
	if g is Dictionary and _gather_progress() < 1.0:
		_gather_t -= delta
		if _gather_t <= 0.0:
			_gather_t = 0.9
			var nv = node_views.get(int(g.get("node", -1)))
			if nv:
				Snd.gather(nv.kind)
	else:
		_gather_t = 0.0
	_boss_t -= delta
	if _boss_t <= 0.0:
		_boss_t = 0.5
		var near := false
		for id in entities:
			var ev = entities[id]
			if ev.kind == "m" and ev.anim != "dead" and G.monster_def(ev.info.get("mt", "")).get("boss", false) \
					and ev.position.distance_to(pred_pos) <= BOSS_MUSIC_R:
				near = true
				break
		Snd.set_boss_near(near)


## Cổng thành vẽ đè lên tường: bỏ phần tường nằm sau ảnh cổng (khi cổng mờ đi không lộ tường bên dưới,
## và tường dọc phía nam cổng E/W không vẽ chồng lên mặt cổng).
func _hide_walls_under_gates() -> void:
	var gates: Array = []
	for dv in fade_views:
		if dv.kind in ["gate", "gate_side"]:
			gates.append(Rect2(dv.position + dv.fade_rect.position, dv.fade_rect.size))
	if gates.is_empty():
		return
	for dv in fade_views:
		if dv.wall_kind != "town_wall":
			continue
		var r := Rect2(dv.position + dv.fade_rect.position, dv.fade_rect.size)
		for g in gates:
			if not r.intersects(g):
				continue
			if dv.kind == "wall_v":
				if dv.position.y > g.end.y:
					dv.visible = false  # khúc tường phía nam chân cổng sẽ vẽ đè lên mặt cổng
				else:
					dv.wall_end = false  # đầu tường phía bắc nằm sau cổng: không vẽ mặt tiền đầu tường (lòi lên trên mái)
					dv.queue_redraw()
			elif absf(g.end.y - dv.position.y) < 8.0:
				# tường ngang cùng chân với cổng: chừa khoảng giữa 2 mép cổng (trừ 24 px vát mép ảnh cổng)
				dv.skip_x.append(Vector2(g.position.x + 24.0, g.end.x - 24.0) - Vector2.ONE * dv.position.x)
				dv.queue_redraw()


func _fade_add(dv) -> void:
	if dv.waits_tex():
		_lazy_decos.append(dv)  # (mọi DecoView đi qua đây) ảnh chưa tải → _need_decos tải khi vào gần khung hình
	if dv.tex != null and dv.fade_rect.size.y >= FADE_MIN_H:
		fade_views.append(dv)


## Nhân vật mình, quái hay người chơi khác ở sau vật (y nhỏ hơn chân vật) và thân nằm trong vùng vẽ của vật
## → vật mờ đi để thấy người / quái núp sau tán cây. Chỉ xét vật + entity trong khung hình (rẻ).
func _update_fade(delta: float) -> void:
	if not has_pos:
		return
	var view := Rect2(cam.get_screen_center_position() - get_viewport_rect().size / cam.zoom / 2.0 - Vector2(200, 200),
		get_viewport_rect().size / cam.zoom + Vector2(400, 400))
	var feet: Array = [pred_pos]
	for id in entities:
		var ev = entities[id]
		if is_instance_valid(ev) and ev.visible and view.has_point(ev.position):
			feet.append(ev.position)
	for dv in fade_views:
		if not is_instance_valid(dv) or not view.has_point(dv.position):
			continue
		var fr := Rect2(dv.position + dv.fade_rect.position, dv.fade_rect.size)
		var behind := false
		for f in feet:
			if f.y < dv.position.y and fr.intersects(Rect2(f + Vector2(-18, -90), Vector2(36, 60))):  # thân trên
				behind = true
				break
		var a: float = FADE_ALPHA if behind else 1.0
		if not is_equal_approx(dv.modulate.a, a):
			dv.modulate.a = move_toward(dv.modulate.a, a, delta * 4.0)


func _keyboard_dir() -> Vector2:
	var v := Vector2.ZERO
	if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT):
		v.x -= 1
	if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT):
		v.x += 1
	if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP):
		v.y -= 1
	if Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN):
		v.y += 1
	var f := get_viewport().gui_get_focus_owner()
	if f is LineEdit:
		return Vector2.ZERO
	return v.normalized()


func _input_dir() -> Vector2:
	var k := _keyboard_dir()
	if k != Vector2.ZERO:
		return k
	return joy.limit_length(1.0)


func _speed() -> float:
	var spd := float(G.stats().get("spd", 0))
	if G.me.get("riding", false):
		var mnt = G.equip().get("mount", null)
		if mnt is Dictionary:
			spd += float(G.item_def(mnt.get("item", "")).get("stats", {}).get("spd", 0))
	return BASE_SPEED * (1.0 + spd / 100.0)


func _move(p: Vector2, step: Vector2) -> Vector2:
	var np := p
	if nav != null and step != Vector2.ZERO:
		np = nav.slide(p, step.normalized(), step.length(), PLAYER_R)  # giống nav::slide trên server
	elif step != Vector2.ZERO:
		np.x += step.x
		if _blocked(np):
			np.x = p.x
		np.y += step.y
		if _blocked(np):
			np.y = p.y
	np.x = clamp(np.x, PLAYER_R, map_size.x - PLAYER_R)
	np.y = clamp(np.y, PLAYER_R, map_size.y - PLAYER_R)
	return np


func _blocked(p: Vector2) -> bool:
	if nav != null:
		return nav.blocked(p, PLAYER_R)
	for w in walls:
		if w.grow(PLAYER_R).has_point(p):
			return true
	return false


func _send_dir(dirv: Vector2, delta: float) -> void:
	var q := Vector2(snappedf(dirv.x, 0.05), snappedf(dirv.y, 0.05))
	_resend_t += delta
	if q != _sent_dir or (q != Vector2.ZERO and _resend_t > 1.0):
		_sent_dir = q
		_resend_t = 0.0
		Net.send("input", {"dx": q.x, "dy": q.y})


func _gather_progress() -> float:
	var g = G.me.get("gathering", null)
	if not (g is Dictionary):
		return -1.0
	var total := float(g.get("total", 1))
	var remain := float(g.get("ms", 0)) - float(Time.get_ticks_msec() - G.me_time)
	if total <= 0:
		return -1.0
	return clamp(1.0 - remain / total, 0.0, 1.0)


# ------------------------------------------------------------------ tự đi tới

func _goal_dir() -> Vector2:
	var to := Vector2.ZERO
	var reach := 20.0
	match str(goal.get("kind", "")):
		"npc":
			var n := G.npc_def(goal.id)
			to = Vector2(float(n.get("x", 0)), float(n.get("y", 0)))
			reach = NPC_RANGE - 20
		"node":
			var nv = node_views.get(goal.id)
			if nv == null:
				goal = {}
				return Vector2.ZERO
			to = nv.position
			reach = GATHER_RANGE - 14
		"cast":
			var tp = entity_pos(goal.target)
			if tp == null:
				goal = {}
				return Vector2.ZERO
			to = tp
			reach = max(40.0, float(G.skill_def(goal.skill).get("range", 80)) - 10)
		"pickup":
			to = goal.pos
			reach = PICKUP_RANGE - 30
		"point":
			to = goal.pos
			reach = 6.0
		"auto":
			to = goal.pos
			reach = float(goal.get("reach", 20.0))
	var dist := pred_pos.distance_to(to)
	if dist <= reach:
		_arrive()
		return Vector2.ZERO
	# (tính lại) đường khi chưa có, mục tiêu đã đi xa > REPATH_DIST, hoặc bị kẹt — có hãm tần suất
	var need := path.is_empty() or _path_for.distance_to(to) > REPATH_DIST
	if need and (_repath_cd <= 0.0 or path.is_empty() and _path_for.x < -1e8):
		_plan(to)
	while path.size() > 1 and pred_pos.distance_to(path[0]) < WAYPOINT_R:
		path.pop_front()
	if path.is_empty():
		return Vector2.ZERO
	var wp: Vector2 = path[0]
	if path.size() == 1 and pred_pos.distance_to(wp) < 6.0:
		# hết đường: tới đích đã dời (đích bị chặn) / mục tiêu ngoài tầm
		if str(goal.get("kind", "")) == "point" or pred_pos.distance_to(to) <= reach + 40.0:
			_arrive()
		else:
			_clear_path()
		return Vector2.ZERO
	return (wp - pred_pos).normalized()


func _plan(to: Vector2) -> void:
	_repath_cd = REPATH_MIN_S
	_path_for = to
	if nav == null:
		path = [to]
		path_goal = to
		return
	var t0 := Time.get_ticks_usec()
	var r: Dictionary = nav.find_path(pred_pos, to)
	path_ms = (Time.get_ticks_usec() - t0) / 1000.0
	path = r.pts
	path_goal = r.goal
	path_raw = []
	if int(r.raw) > 0 and nav_debug != null and nav_debug.on:
		# (chỉ khi bật debug) đường A* thô trước khi làm mượt, để vẽ màu vàng
		path_raw = Array(nav.astar.get_point_path(nav.nearest_walkable(nav.cell_of(pred_pos), 6), nav.nearest_walkable(nav.cell_of(to), 16), true))
	if nav_debug != null and str(goal.get("kind", "")) == "point" and not goal.get("marked", false):
		goal["marked"] = true
		nav_debug.mark(r.goal, bool(r.adjusted) or path.is_empty())


func _clear_path() -> void:
	path = []
	path_raw = []
	_path_for = Vector2(-1e9, -1e9)
	_stuck_t = 0.0
	_stuck_n = 0


## Đang tự đi mà gần như không nhích (bị quái / người chặn, trượt mãi ở góc) → tính lại đường; 4 lần liền → bỏ.
func _check_stuck(delta: float) -> void:
	if pred_pos.distance_to(_prog_pos) > 12.0:
		_prog_pos = pred_pos
		_stuck_t = 0.0
		return
	_stuck_t += delta
	if _stuck_t > 0.7:
		_stuck_t = 0.0
		_stuck_n += 1
		_path_for = Vector2(-1e9, -1e9)
		_repath_cd = 0.0
		path = []
		if _stuck_n >= 4:
			var was_auto := str(goal.get("kind", "")) == "auto"
			goal = {}
			_clear_path()
			if G.hud and not was_auto:  # auto_battle tự bỏ quái không tới được, không cần toast
				G.hud.show_toast("Không đi tới được", "info")


func _arrive() -> void:
	var g := goal
	goal = {}
	_clear_path()
	match str(g.get("kind", "")):
		"npc":
			Net.send("npc", {"npc": g.id})
		"node":
			Net.send("gather", {"node": int(g.id)})
		"cast":
			cast(g.skill)
		"pickup":
			Net.send("pickup", {"id": int(g.id)})


## Auto Battle: MỌI di chuyển tự động đi qua đây (auto_battle.gd). Goal kiểu "auto" đi qua A* như chạm-để-đi
## (_goal_dir tự tính lại đường khi quái đi xa > REPATH_DIST); điều khiển tay vẫn huỷ như mọi `goal`.
func auto_move_toward(target_pos: Vector2, stop_range: float) -> void:
	var fresh := str(goal.get("kind", "")) != "auto"
	goal = {"kind": "auto", "pos": target_pos, "reach": maxf(stop_range, 10.0)}
	if fresh:
		_clear_path()
		_prog_pos = pred_pos


## Dừng di chuyển tự động (chỉ huỷ `goal` của auto, không đụng goal người chơi đặt).
func auto_stop() -> void:
	if str(goal.get("kind", "")) == "auto":
		goal = {}


func go_to_npc(npc_id: String) -> void:
	var n := G.npc_def(npc_id)
	if n.is_empty():
		return
	if str(n.get("map", "trac_quan")) != G.map_id():
		if G.hud:
			G.hud.show_toast("%s ở %s" % [str(n.get("name", npc_id)), G.map_name(str(n.get("map", "trac_quan")))], "info")
		return
	if pred_pos.distance_to(Vector2(float(n.get("x", 0)), float(n.get("y", 0)))) <= NPC_RANGE:
		Net.send("npc", {"npc": npc_id})
	else:
		_set_goal({"kind": "npc", "id": npc_id})


## Tự đi tới đích nhiệm vụ Sử Ký (reach / defend / escort): G.sk_goal → {map, pos}.
func go_to_quest_goal(qid: String) -> void:
	var g := G.sk_goal(qid)
	if g.is_empty():
		return
	if str(g.map) != G.map_id():
		if G.hud:
			G.hud.show_toast("Đích ở %s" % G.map_name(str(g.map)), "info")
		return
	minimap_goto(g.pos)


# ------------------------------------------------------------------ chạm

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_F3:
		toggle_nav_debug()
		return
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		# Chỉ tính chạm khi cả lúc nhấn lẫn lúc nhả đều rơi xuống bản đồ: bấm nút trong khung
		# (cường hoá, túi đồ...) có thể dựng lại khung → lúc nhả lọt xuống đây, nhân vật bị kéo đi.
		if event.pressed:
			_press_on_map = not _panel_open()
		elif _press_on_map:
			_press_on_map = false
			if not _panel_open():
				_tap(get_global_mouse_position())


var _press_on_map := false


func _panel_open() -> bool:
	return G.hud != null and G.hud.current_panel != null and is_instance_valid(G.hud.current_panel)


## Chạm trên màn chơi: CHỈ chọn / tương tác, không tự tìm đường (người chơi tự đi bằng joystick / phím).
## Tự tìm đường tới một điểm: chạm lên bản đồ nhỏ (minimap_goto). AUTO và nút "Đi tới" của nhiệm vụ vẫn tự đi.
func _tap(wp: Vector2) -> void:
	# Đồ trên đất: đủ gần thì nhặt, xa thì tự đi tới rồi nhặt
	if ground_items != null:
		var gi = ground_items.pick_at(wp)
		if gi != null:
			var gp := Vector2(float(gi[4]), float(gi[5]))
			if pred_pos.distance_to(gp) <= PICKUP_RANGE:
				Net.send("pickup", {"id": int(gi[0])})
			else:
				_set_goal({"kind": "pickup", "id": int(gi[0]), "pos": gp})
			return
	# NPC: đủ gần thì nói chuyện
	for nid in npc_views:
		var ev = npc_views[nid]
		if Rect2(ev.position - Vector2(30, 100), Vector2(60, 110)).has_point(wp):
			if pred_pos.distance_to(ev.position) <= NPC_RANGE:
				Net.send("npc", {"npc": nid})
			elif G.hud:
				G.hud.show_toast("Lại gần %s để nói chuyện (hoặc chạm bản đồ nhỏ để tự đi)" % str(G.npc_def(nid).get("name", "NPC")), "info")
			return
	# Quái / người chơi: chỉ chọn mục tiêu
	var best = null
	var bd := 60.0
	for id in entities:
		var ev2 = entities[id]
		if id == G.my_id or ev2.anim == "dead" or not ev2.visible:
			continue
		var hit: float = ev2.position.distance_to(wp + Vector2(0, 40 * ev2._size_mul()))
		if hit < bd * ev2._size_mul():
			bd = hit
			best = id
	if best != null:
		set_target(best)
		return
	# Node khai thác: đủ gần thì khai thác
	for nid2 in node_views:
		var nv = node_views[nid2]
		if nv.active and Rect2(nv.position - Vector2(40, 70), Vector2(80, 80)).has_point(wp):
			if pred_pos.distance_to(nv.position) <= GATHER_RANGE:
				Net.send("gather", {"node": int(nid2)})
			elif G.hud:
				G.hud.show_toast("Lại gần để khai thác", "info")
			return
	# Đất trống: không làm gì


## Chạm bản đồ nhỏ → tự đi tới điểm đó (A* + làm mượt; đích bị chặn → ô đi được gần nhất + dấu X đỏ).
func minimap_goto(wp: Vector2) -> void:
	if G.me.get("dead", false):
		return
	wp.x = clamp(wp.x, PLAYER_R, map_size.x - PLAYER_R)
	wp.y = clamp(wp.y, PLAYER_R, map_size.y - PLAYER_R)
	_set_goal({"kind": "point", "pos": wp})


## Điểm đang tự đi tới (để bản đồ nhỏ vẽ cờ); null khi không đi.
func goal_point():
	if str(goal.get("kind", "")) == "point":
		return goal.pos
	return null


func _set_goal(g: Dictionary) -> void:
	goal = g
	_clear_path()
	_prog_pos = pred_pos


func set_target(id: int) -> void:
	target_id = id
	if G.hud:
		G.hud.on_target_changed()


func target_view():
	if target_id == -1:
		return null
	var ev = entities.get(target_id)
	if ev == null or ev.anim == "dead":
		return null
	return ev


func _update_target_mark() -> void:
	for id in entities:
		entities[id].selected = (id == target_id)


## PK: có thể đánh người chơi `id`? (cả hai bật PK và đã hiệu lực, ngoài thành Trác Quận) — server vẫn quyết định.
func pk_can_attack(id: int) -> bool:
	var ev = entities.get(id)
	if ev == null or ev.kind != "p" or id == G.my_id or ev.anim == "dead":
		return false
	return G.pk_active() and ev.info.get("pk", false) == true and not G.in_town()


func _nearest_monster(max_d: float):
	var best = null
	var bd := max_d
	for id in entities:
		var ev = entities[id]
		if ev.kind != "m" or ev.anim == "dead":
			continue
		var d: float = ev.position.distance_to(pred_pos)
		if d < bd:
			bd = d
			best = id
	return best


# ------------------------------------------------------------------ kỹ năng

## Trả về false nếu không ra chiêu được (khoá / hồi chiêu / thiếu nội lực).
func cast(skill_id: String) -> bool:
	var sd := G.skill_def(skill_id)
	if sd.is_empty() or G.me.get("dead", false):
		return false
	if G.skill_lv(skill_id) <= 0 and not sd.get("basic", false):
		return false
	if G.cd_remaining(skill_id) > 0:
		return false
	if float(G.me.get("mp", 0)) < float(sd.get("mp", 0)):
		if G.hud:
			G.hud.show_toast("Không đủ nội lực", "bad")
		return false
	var kind := str(sd.get("kind", "melee"))
	var rng := float(sd.get("range", 80))
	if kind in ["buff", "heal", "aoe_self"]:
		_send_cast({"skill": skill_id})
		_after_cast(skill_id, sd, null)
		return true
	var tv = target_view()
	if tv != null and tv.kind == "p" and not pk_can_attack(target_id):
		# đang chọn người chơi không đánh được (bạn / chưa bật PK / vùng an toàn): đánh quái gần nhất,
		# không có quái thì vẫn gửi để server trả lý do (pvp_off / safe_zone)
		var mid = _nearest_monster(max(rng + 260.0, 420.0))
		if mid != null:
			set_target(mid)
			tv = target_view()
	if tv == null:
		var nid = _nearest_monster(max(rng + 260.0, 420.0))
		if nid != null:
			set_target(nid)
			tv = target_view()
	if tv != null:
		var dist: float = tv.position.distance_to(pred_pos)
		if dist > rng + 10:
			if not (str(goal.get("kind", "")) == "cast" and int(goal.get("target", -1)) == target_id):
				_set_goal({"kind": "cast", "skill": skill_id, "target": target_id})
			else:
				goal["skill"] = skill_id
			return true
		_send_cast({"skill": skill_id, "target": int(target_id), "x": int(tv.position.x), "y": int(tv.position.y)})
		_after_cast(skill_id, sd, tv.position)
		return true
	var fwd := Vector2((me_view.facing if me_view else 1) * rng, 0)
	_send_cast({"skill": skill_id, "x": int(pred_pos.x + fwd.x), "y": int(pred_pos.y)})
	_after_cast(skill_id, sd, null)
	return true


var _cast_req := 0


## Mọi lệnh `cast` kèm `req` → server trả `cast_res` (ok / lý do) — skill_bar.gd xử lý (docs/AUTO_BATTLE.md).
func _send_cast(d: Dictionary) -> void:
	_cast_req += 1
	d["req"] = _cast_req
	Net.send("cast", d)


func _after_cast(skill_id: String, sd: Dictionary, at) -> void:
	# hồi chiêu dự đoán; `me.cds` từ server sẽ ghi đè (game.gd dựng lại cd_end mỗi lần nhận `me`)
	G.cd_end[skill_id] = Time.get_ticks_msec() + int(sd.get("cd", 0))
	if me_view == null:
		return
	if at != null and abs(at.x - pred_pos.x) > 4:
		me_view.facing = 1 if at.x > pred_pos.x else -1
		me_view.dir = "side"
	var basic: bool = sd.get("basic", false)
	var anim := "atk" if basic or str(sd.get("kind", "")) in ["melee", "dash"] or str(sd.get("cls", "")) == "chien" else "cast"
	me_view.set_local_anim(anim)


# ------------------------------------------------------------------ npc

## Bong bóng chat trên đầu nhân vật đang thấy (kênh Gần / Thế giới; tin riêng, bang thì không).
func _on_quest_story(d: Dictionary) -> void:
	var ev = npc_views.get(str(d.get("npc", "")))
	if ev:
		ev.say(str(d.get("text", "")), 200, 10.0)


## Đoàn hộ tống Sử Ký: tạo / cập nhật / xoá theo `quest_escort` (state run | done | fail | stop).
var escort_views: Dictionary = {}
const EscortView := preload("res://scripts/escort_view.gd")


func _on_quest_escort(d: Dictionary) -> void:
	var qid := str(d.get("quest", ""))
	var ev = escort_views.get(qid)
	if str(d.get("state", "")) != "run" or ysort == null:
		if ev != null and is_instance_valid(ev):
			ev.queue_free()
		escort_views.erase(qid)
		return
	if ev == null or not is_instance_valid(ev):
		ev = EscortView.new()
		ev.qid = qid
		ysort.add_child(ev)
		escort_views[qid] = ev
	ev.update(d)


func _on_chat_bubble(m: Dictionary) -> void:
	var c := str(m.get("ch", ""))
	if c != "near" and c != "world":
		return
	var ev = entities.get(int(m.get("eid", -1))) if m.has("eid") else null
	if ev == null:
		var from := str(m.get("from", ""))
		for id in entities:
			var e2 = entities[id]
			if e2.kind == "p" and str(e2.info.get("n", "")) == from:
				ev = e2
				break
	if ev and ev.kind == "p":
		ev.say(str(m.get("text", "")))


func _refresh_npc_markers() -> void:
	for nid in npc_views:
		var mk := ""
		if G.turnin_quests(nid).size() > 0:
			mk = "?"
		elif G.available_quests(nid).size() > 0:
			mk = "!"
		elif G.turnin_quests(nid, false).size() > 0:
			mk = "…"
		npc_views[nid].marker = mk


## Lớp debug tìm đường: lưới xanh/đỏ, đường A* vàng, waypoint xanh dương, hình va chạm, đích, bán kính tránh.
func toggle_nav_debug() -> void:
	G.nav_debug = not G.nav_debug
	if nav_debug != null:
		nav_debug.on = G.nav_debug
		nav_debug.queue_redraw()
	if G.hud:
		G.hud.show_toast("Debug tìm đường: %s" % ("BẬT" if G.nav_debug else "TẮT"), "info")
