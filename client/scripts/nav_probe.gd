extends Node
## Kiểm thử trực tiếp tìm đường (chỉ khi chạy với `-- --nav-probe` hoặc bản Web có `?nav_probe` trong URL;
## server phải bật TEST_CHEATS=1 để dùng /tp). Đăng nhập, bật debug, chạy lần lượt các kịch bản: dịch chuyển tới điểm
## bắt đầu, chạm đích (world._tap), chờ, ghi kết quả. Bản Web đặt `document.title` = "NAVPROBE <bước>" để script
## CDP bên ngoài chụp màn hình; bản desktop tự lưu PNG vào $PROBE_SHOT_<bước>.png.

var main = null
var log_lines: Array = []


func run(m) -> void:
	main = m
	G.nav_debug = true
	if OS.get_environment("PROBE_URL") != "":
		main.login.url_edit.text = OS.get_environment("PROBE_URL")
	elif OS.has_feature("web"):
		main.login.url_edit.text = Net.default_url()
	# đăng nhập kiểu cũ theo tên nhân vật → vào thẳng game (bỏ màn chọn nhân vật)
	Net.connect_to(main.login.url_edit.text)
	Net.send("login", {"name": "nav%d" % (randi() % 100000), "pass": "probe123", "cls": "chien", "gender": "nam"})
	await _wait(3.0)
	if main.world == null:
		_title("FAIL login")
		return
	var w = main.world
	Net.send("chat", {"ch": "world", "text": "/lv 25"})  # đủ trâu để đứng giữa trại quái khi thử
	await _wait(0.8)
	# --- 1 đất trống
	await _scenario("01_open_ground", "trac_quan", Vector2(3700, 2900), func(): return Vector2(3700, 2900) + Vector2(420, -150))
	# --- 2 sau cây lớn (rung_dong): đứng tây thân cây, chạm phía đông
	await _scenario("02_behind_tree", "rung_dong", Vector2.ZERO, func(): return _obstacle_target(w, "tree", 80.0))
	# --- 3 sau tảng đá
	await _scenario("03_behind_rock", "rung_dong", Vector2.ZERO, func(): return _obstacle_target(w, "rock", 95.0))
	# --- 4 vòng qua nhà (house_1 3100, chân 1600) bắc → nam
	await _scenario("04_around_house", "trac_quan", Vector2(3100, 1470), func(): return Vector2(3100, 1680))
	# --- 5 khu rậm (rừng Đông): đi chéo xuyên rừng
	await _scenario("05_cluttered_forest", "rung_dong", Vector2(2700, 1400), func(): return Vector2(3350, 1050), 7.0)
	# --- 6 qua NPC (Lưu Bị 2290,1740) — NPC là vật cản tròn
	await _scenario("06_past_npc", "trac_quan", Vector2(2290, 1660), func(): return Vector2(2290, 1830))
	# --- 7 đích bị chặn (giữa nhà) → ô đi được gần nhất + X đỏ
	await _scenario("07_blocked_target", "trac_quan", Vector2(2870, 1700), func(): return Vector2(3100, 1555))
	# --- 8 tường thành: chạm ngoài thành phía bắc khi đứng trong thành → đường qua cổng bắc
	await _scenario("08_through_gate", "trac_quan", Vector2(2000, 1150), func(): return Vector2(2000, 850), 8.0)
	# --- 9 chạm quái (mục tiêu di chuyển) → tìm đường + đánh
	await _scenario("09_tap_monster", "rung_dong", Vector2(1050, 1250), func(): return _monster_tap(w), 6.0)
	# --- 10 nhiều quái một chỗ (trại Khăn Vàng) — giãn cách mềm, đuổi quanh rào
	await _scenario("10_crowd_camp", "trai_khan_vang", Vector2(2300, 1250), func(): return _monster_tap(w), 6.0)
	print("NAVPROBE RESULT\n" + "\n".join(log_lines))
	_title("NAVPROBE DONE")


func _scenario(name: String, map_id: String, start: Vector2, target: Callable, wait_s := 5.0) -> void:
	var w = main.world
	if G.me.get("dead", false):
		Net.send("respawn", {})
		await _wait(1.5)
	if start == Vector2.ZERO:
		# điểm bắt đầu do target() chọn quanh vật cản; tp trước tới bản đồ
		Net.send("chat", {"ch": "world", "text": "/tp %s 2400 1800" % map_id})
		await _wait(1.6)
		w = main.world
		var t0: Array = target.call()
		if t0.is_empty():
			log_lines.append("%s: không tìm thấy vật cản phù hợp" % name)
			return
		start = t0[0]
		Net.send("chat", {"ch": "world", "text": "/tp %s %d %d" % [map_id, int(start.x), int(start.y)]})
		await _wait(1.6)
		await _go(name, t0[1], wait_s)
		return
	Net.send("chat", {"ch": "world", "text": "/tp %s %d %d" % [map_id, int(start.x), int(start.y)]})
	await _wait(1.8)
	var t = target.call()
	var tp: Vector2 = t[1] if t is Array else t
	await _go(name, tp, wait_s)


func _go(name: String, tp: Vector2, wait_s: float) -> void:
	var w = main.world
	var from: Vector2 = w.pred_pos
	w.minimap_goto(tp)  # tự tìm đường giờ chỉ qua bản đồ nhỏ
	await _wait(0.35)
	_title("NAVPROBE " + name + "_a")
	_shot(name + "_a")
	await _wait(0.6)
	var min_clear := INF
	var t := 0.0
	while t < wait_s:
		await get_tree().process_frame
		t += get_process_delta_time()
		var i: int = w.nav.first_hit(w.server_pos, 0.0)
		if i >= 0:
			min_clear = 0.0
	_title("NAVPROBE " + name + "_b")
	_shot(name + "_b")
	await _wait(0.5)
	var line := "%s: %s → tap %s | cuối %s (server %s) | còn cách %.0f | waypoint %d | A* %.2f ms | trong vật cản: %s | đích dời: %s" % [
		name, from.round(), tp.round(), w.pred_pos.round(), w.server_pos.round(), w.server_pos.distance_to(tp),
		w.path.size(), w.path_ms, "CÓ" if min_clear == 0.0 else "không", str(w.path_goal.round())]
	log_lines.append(line)
	print("NAVPROBE ", line)


## [điểm bắt đầu, đích] hai bên vật cản `kind` gần giữa bản đồ (cả hai phía đều đi được).
func _obstacle_target(w, kind: String, side: float) -> Array:
	var best = null
	var bd := INF
	for e in w.nav.obs:
		if e.k != kind:
			continue
		var c: Vector2 = e.bb.get_center()
		var a := c - Vector2(side, 0)
		var b := c + Vector2(side, 0)
		if w.nav.blocked(a, 18.0) or w.nav.blocked(b, 18.0):
			continue
		var d := c.distance_to(Vector2(1300, 1800))
		if d < bd:
			bd = d
			best = [a, b]
	return best if best != null else []


func _monster_tap(w) -> Vector2:
	var best = null
	var bd := INF
	for id in w.entities:
		var ev = w.entities[id]
		if ev.kind == "m" and ev.anim != "dead":
			var d: float = ev.position.distance_to(w.pred_pos)
			if d < bd and d > 150:
				bd = d
				best = ev.position
	return (best - Vector2(0, 40)) if best != null else w.pred_pos + Vector2(300, 0)


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _title(t: String) -> void:
	print(t)
	if OS.has_feature("web"):
		JavaScriptBridge.eval("document.title = %s" % JSON.stringify(t))


func _shot(n: String) -> void:
	var base := OS.get_environment("PROBE_SHOT")
	if base != "" and not OS.has_feature("web"):
		get_viewport().get_texture().get_image().save_png("%s_%s.png" % [base, n])
