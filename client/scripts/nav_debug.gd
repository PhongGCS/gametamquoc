extends Node2D
## Đánh dấu đích khi chạm đất (vòng xanh; X đỏ khi đích bị chặn → đã dời sang ô gần nhất) và lớp debug tìm đường:
## ô đi được xanh lá / bị chặn đỏ, hình va chạm (trắng), đường A* thô vàng, waypoint sau làm mượt xanh dương,
## đích tím, bán kính tránh (người chơi cam, quái hồng). Chỉ vẽ phần trong tầm camera.

var world = null
var on := false
var _mark := Vector2.ZERO
var _mark_bad := false
var _mark_t := 0.0
const MARK_S := 2.0
const MON_R := 16.0
var _font: Font = ThemeDB.fallback_font


var _marker: Node2D = null


func _ready() -> void:
	# dấu đích vẽ ở node con riêng (luôn trên cùng, không phụ thuộc lớp debug)
	_marker = Node2D.new()
	_marker.z_index = 1
	add_child(_marker)
	_marker.draw.connect(_draw_mark)


func mark(p: Vector2, bad: bool) -> void:
	_mark = p
	_mark_bad = bad
	_mark_t = MARK_S
	if _marker:
		_marker.queue_redraw()


func _process(delta: float) -> void:
	if _mark_t > 0.0:
		_mark_t -= delta
		if _marker:
			_marker.queue_redraw()
	if on:
		queue_redraw()


func _draw_mark() -> void:
	if _mark_t > 0.0:
		var a := clampf(_mark_t / MARK_S, 0.0, 1.0)
		if _mark_bad:
			var col := Color(0.95, 0.2, 0.15, a)
			_marker.draw_arc(_mark, 18.0, 0, TAU, 24, col, 3.0)
			_marker.draw_line(_mark + Vector2(-14, -14), _mark + Vector2(14, 14), col, 5.0)
			_marker.draw_line(_mark + Vector2(-14, 14), _mark + Vector2(14, -14), col, 5.0)
		else:
			var r := 10.0 + (1.0 - a) * 16.0
			_marker.draw_arc(_mark, r, 0, TAU, 28, Color(0.4, 1.0, 0.5, a), 4.0)
			_marker.draw_circle(_mark, 4.0, Color(0.4, 1.0, 0.5, a))


func _view_rect() -> Rect2:
	var vs := get_viewport_rect().size
	var cam: Camera2D = world.cam
	var z := cam.zoom if cam else Vector2.ONE
	var c := cam.get_screen_center_position() if cam else Vector2.ZERO
	return Rect2(c - vs / z / 2.0, vs / z).grow(64)


func _draw() -> void:
	if not on or world == null or world.nav == null:
		return
	var nav = world.nav
	var view := _view_rect()
	# lưới
	if nav.ok:
		var c0: Vector2i = nav.cell_of(view.position)
		var c1: Vector2i = nav.cell_of(view.end)
		for cy in range(c0.y, c1.y + 1):
			for cx in range(c0.x, c1.x + 1):
				var walk: bool = nav.walkable(Vector2i(cx, cy))
				var col := Color(0.2, 0.9, 0.3, 0.10) if walk else Color(1.0, 0.15, 0.1, 0.28)
				draw_rect(Rect2(cx * nav.cell + 1, cy * nav.cell + 1, nav.cell - 2, nav.cell - 2), col, true)
	# hình va chạm (chân vật)
	for e in nav.obs:
		if not view.intersects(e.bb):
			continue
		match e.t:
			"c":
				draw_arc(e.c, e.r, 0, TAU, 20, Color(1, 1, 1, 0.9), 2.0)
			"b":
				draw_rect(e.rect, Color(1, 1, 1, 0.9), false, 2.0)
			"p":
				var pts: PackedVector2Array = e.pts.duplicate()
				pts.append(pts[0])
				draw_polyline(pts, Color(1, 1, 1, 0.9), 2.0)
	# đường A* thô (vàng), waypoint đã làm mượt (xanh dương), đích (tím)
	var me: Vector2 = world.pred_pos
	if world.path_raw.size() > 1:
		draw_polyline(PackedVector2Array(world.path_raw), Color(1.0, 0.9, 0.1, 0.9), 3.0)
	if not world.path.is_empty():
		var pl := PackedVector2Array([me])
		for p in world.path:
			pl.append(p)
		draw_polyline(pl, Color(0.3, 0.6, 1.0, 0.9), 2.0)
		for p in world.path:
			draw_circle(p, 6.0, Color(0.25, 0.5, 1.0))
		draw_arc(world.path_goal, 14.0, 0, TAU, 24, Color(0.9, 0.3, 1.0), 3.0)
	# bán kính tránh / va chạm động
	draw_arc(me, world.PLAYER_R, 0, TAU, 20, Color(1.0, 0.6, 0.1), 2.0)
	for id in world.entities:
		var ev = world.entities[id]
		if ev.kind == "m" and ev.visible and view.has_point(ev.position):
			draw_arc(ev.position, MON_R, 0, TAU, 16, Color(1.0, 0.4, 0.7, 0.9), 1.5)
			draw_arc(ev.position, MON_R * 2.0, 0, TAU, 20, Color(1.0, 0.4, 0.7, 0.35), 1.0)
	var info := "NAV %dx%d ô %d · vật cản %d · A* %.2f ms · waypoint %d (thô %d)" % [nav.gw, nav.gh, int(nav.cell), nav.obs.size(), world.path_ms, world.path.size(), world.path_raw.size()]
	var vr := view.grow(-64)
	draw_string(_font, Vector2(vr.position.x + vr.size.x * 0.3, vr.end.y - 16), info, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color(1, 1, 0.6))
