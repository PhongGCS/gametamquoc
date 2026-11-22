extends Node
## Điều phối màn hình: Login ⇄ World. `-- --smoke` chạy thử headless không cần server.

const LoginScene := preload("res://scripts/login.gd")
const WorldScene := preload("res://scripts/world.gd")
const HudScene := preload("res://scripts/hud.gd")

var login_layer: CanvasLayer
var login = null
var world = null
var hud = null


func _ready() -> void:
	Engine.max_fps = 60  # cũng đặt trong project.godot (application/run/max_fps)
	Net.message.connect(_on_message)
	Net.disconnected.connect(_on_disconnected)
	if "--smoke" in OS.get_cmdline_user_args():
		var smoke = load("res://scripts/smoke.gd").new()
		add_child(smoke)
		smoke.run(self)
		return
	show_login("")
	_pwa_setup()
	_log_setup()
	var web_probe: bool = OS.has_feature("web") and str(JavaScriptBridge.eval("location.search")).contains("nav_probe")
	if "--nav-probe" in OS.get_cmdline_user_args() or web_probe:
		# kiểm thử tìm đường trực tiếp (cần server TEST_CHEATS=1) — docs/PATHFINDING.md
		var np = load("res://scripts/nav_probe.gd").new()
		add_child(np)
		np.run(self)
		return
	if "--login-probe" in OS.get_cmdline_user_args():
		# kiểm tra luồng đăng nhập: tới server ở URL trong ô (mặc định 127.0.0.1:7777)
		if OS.get_environment("PROBE_URL") != "":
			login.url_edit.text = OS.get_environment("PROBE_URL")
		# đăng nhập kiểu cũ theo tên nhân vật (server vẫn nhận `login`) để vào thẳng game
		Net.connect_to(login.url_edit.text)
		Net.send("login", {"name": "probe%d" % (randi() % 10000), "pass": "probe123", "cls": "chien", "gender": "nam"})
		await get_tree().create_timer(3.0).timeout
		print("LOGIN PROBE: world=%s status='%s'" % [world != null, login.status.text])
		var shot := OS.get_environment("PROBE_SHOT")
		if world != null and shot != "":
			print("PROBE: entities=%d npcs=%d nodes=%d pos=%s" % [world.entities.size(), world.npc_views.size(), world.node_views.size(), world.my_pos()])
			get_viewport().get_texture().get_image().save_png(shot + "_town.png")
			world.joy = Vector2(1, 0.15)
			await get_tree().create_timer(4.0).timeout
			world.joy = Vector2.ZERO
			await get_tree().create_timer(1.0).timeout
			print("PROBE: after walk entities=%d pos=%s" % [world.entities.size(), world.my_pos()])
			get_viewport().get_texture().get_image().save_png(shot + "_walk.png")
			# PROBE_TP="map:x:y,map:x:y" (server TEST_CHEATS=1): dịch tới từng chỗ rồi chụp <shot>_<map>_<x>_<y>.png
			Net.send("chat", {"ch": "world", "text": "/lv %s" % (OS.get_environment("PROBE_LV") if OS.get_environment("PROBE_LV") != "" else "99")})
			for spot in OS.get_environment("PROBE_TP").split(",", false):
				if spot.begins_with("/"):
					# lệnh thử (vd "/scene s257_01_2") → chụp <shot>_cmd_<lệnh>.png
					Net.send("chat", {"ch": "world", "text": spot})
					await get_tree().create_timer(6.0).timeout
					get_viewport().get_texture().get_image().save_png("%s_cmd_%s.png" % [shot, spot.substr(1).replace(" ", "_")])
					continue
				var a := spot.split(":")
				if a.size() < 3:
					continue
				Net.send("chat", {"ch": "world", "text": "/tp %s %s %s" % [a[0], a[1], a[2]]})
				await get_tree().create_timer(5.0).timeout
				get_viewport().get_texture().get_image().save_png("%s_%s_%s_%s.png" % [shot, a[0], a[1], a[2]])
		get_tree().quit(0)
		return
	login.auto_login()  # đã lưu mã phiên (Ghi nhớ đăng nhập) → khỏi nhập mật khẩu


## Web chỉ cho phát tiếng sau thao tác đầu tiên của người chơi. Tự đăng nhập thì không bấm nút ĐĂNG NHẬP
## (chỗ gọi Snd.unlock) → mở tiếng ở lần chạm / bấm phím đầu tiên.
func _input(event: InputEvent) -> void:
	if (event is InputEventMouseButton or event is InputEventScreenTouch or event is InputEventKey) and event.is_pressed():
		Snd.unlock()
		set_process_input(false)


func show_login(msg: String) -> void:
	_clear_world()
	if login_layer == null:
		login_layer = CanvasLayer.new()
		add_child(login_layer)
		login = LoginScene.new()
		login_layer.add_child(login)
	login_layer.visible = true
	login.reset_screen()
	login.set_status(msg)
	login.set_busy(false)
	Snd.on_login_screen()
	_wake(false)


func start_world() -> void:
	_clear_world()
	if login_layer:
		login_layer.visible = false
	world = WorldScene.new()
	add_child(world)
	hud = HudScene.new()
	add_child(hud)
	G.world = world
	G.hud = hud
	world.setup()
	hud.setup()
	Snd.on_map(G.map_id())
	_wake(true)


func _clear_world() -> void:
	if hud:
		hud.queue_free()
		hud = null
	if world:
		world.queue_free()
		world = null
	G.world = null
	G.hud = null


func _on_message(t: String, d: Dictionary) -> void:
	match t:
		"chars":
			if world == null and login:
				login.show_chars(d)
		"session":
			LoginScene.save_token(str(d.get("token", "")))
		"welcome":
			# trình duyệt tải lại trang (điện thoại dọn tab nền, cập nhật bản web) → tự đăng nhập vào thẳng nhân vật này
			LoginScene.set_resume(str(Net.last_login.get("enter", "")))
			G.server_ver = str(d.get("ver", ""))
			_rc_tries = 0
			_hide_rc()
			start_world()
			WebLog.note("vào game: bản đồ %s (%s)" % [G.map_id(), WebLog.mem_text()])
		"kicked":
			# nhân vật đã vào lại từ kết nối khác (máy khác / tab khác): không tự kết nối lại, kẻo hai bên đá nhau mãi
			WebLog.note("bị đá ra: " + str(d.get("msg", "")))
			Net.last_login = {}
			Net.close()
			LoginScene.clear_resume()
			_rc_tries = 0
			_hide_rc()
			G.reset()
			show_login(str(d.get("msg", "Nhân vật đã vào game từ nơi khác")))
		"err":
			if str(d.get("code", "")) == "token":
				LoginScene.clear_token()  # mã phiên hết hạn / đã đổi mật khẩu → lần sau nhập lại
			if _rc_tries > 0:
				# đang tự kết nối lại: phiên cũ chưa được server dọn → thử tiếp; lỗi khác (sai mật khẩu…) → về đăng nhập
				var msg := str(d.get("msg", "Lỗi"))
				Net.close()
				if msg.contains("đang đăng nhập"):
					_on_disconnected(msg)
				else:
					_rc_tries = RC_MAX
					_on_disconnected(msg)
				return
			if world == null and login:
				login.set_status(str(d.get("msg", "Lỗi")))
				login.set_busy(false)
			elif hud:
				hud.show_toast(str(d.get("msg", "Lỗi")), "bad")


## Mất kết nối khi đang trong game (server restart, rớt mạng): giữ màn chơi, hiện thông báo và tự đăng nhập lại
## mỗi RC_EVERY giây, tối đa RC_MAX lần; hết lượt (hoặc sai mật khẩu…) mới về màn đăng nhập.
const RC_EVERY := 3.0
const RC_MAX := 60
var _rc_tries := 0
var _rc_layer: CanvasLayer = null
var _rc_label: Label = null


func _on_disconnected(reason: String) -> void:
	WebLog.note("mất kết nối: %s (lần thử %d)" % [reason, _rc_tries])
	_pwa_check()  # deploy thường khởi động lại server → hỏi luôn xem có bản client mới không
	if reason != "Đã đăng xuất" and not Net.last_login.is_empty() and (world != null or _rc_tries > 0) and _rc_tries < RC_MAX:
		_rc_tries += 1
		_show_rc("Mất kết nối máy chủ — đang kết nối lại… (lần %d)" % _rc_tries)
		await get_tree().create_timer(RC_EVERY).timeout
		if _rc_tries > 0 and not Net.last_login.is_empty():
			Net.connect_to(Net.url)
			Net.send(Net.last_login_t, Net.last_login)
		return
	if reason == "Đã đăng xuất":
		Net.last_login = {}
		LoginScene.clear_token()
	_rc_tries = 0
	_hide_rc()
	G.reset()
	show_login(reason)


func _show_rc(msg: String) -> void:
	if _rc_layer == null:
		_rc_layer = CanvasLayer.new()
		_rc_layer.layer = 100
		add_child(_rc_layer)
		var bg := ColorRect.new()
		bg.color = Color(0, 0, 0, 0.55)
		bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		bg.mouse_filter = Control.MOUSE_FILTER_STOP
		_rc_layer.add_child(bg)
		_rc_label = Label.new()
		_rc_label.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_rc_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_rc_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		_rc_label.add_theme_font_size_override("font_size", 26)
		_rc_label.add_theme_color_override("font_color", Pal.UI_TITLE)
		_rc_label.add_theme_color_override("font_outline_color", Pal.OUTLINE)
		_rc_label.add_theme_constant_override("outline_size", 6)
		_rc_layer.add_child(_rc_label)
	_rc_layer.visible = true
	_rc_label.text = msg


func _hide_rc() -> void:
	if _rc_layer != null:
		_rc_layer.visible = false


# ------------------------------------------------------------------ cập nhật bản web (PWA)
## Bản web là PWA (export_presets progressive_web_app): service worker giữ index.pck / index.wasm trong Cache Storage,
## lần sau mở game không tải lại. Deploy bản mới → trình duyệt cài service worker mới nhưng để CHỜ, trang vẫn chạy bản
## cũ trong cache → Godot phát pwa_update_available → kích hoạt bản mới + tải lại trang: ngay nếu đang ở màn đăng nhập
## / đang kết nối lại, sau PWA_INGAME_DELAY giây nếu đang chơi. Tab mở lâu: hỏi lại mỗi PWA_CHECK_SECS và khi mất kết nối.
const PWA_CHECK_SECS := 300.0
const PWA_INGAME_DELAY := 8.0
var _pwa_updating := false


func _pwa_setup() -> void:
	if not OS.has_feature("web"):
		return
	JavaScriptBridge.pwa_update_available.connect(_on_pwa_update)
	if JavaScriptBridge.pwa_needs_update():
		_on_pwa_update()
	var t := Timer.new()
	t.wait_time = PWA_CHECK_SECS
	t.autostart = true
	t.timeout.connect(_pwa_check)
	add_child(t)


## Bảo trình duyệt tải lại file service worker; khác bản đang chạy → cài bản mới → pwa_update_available.
func _pwa_check() -> void:
	if not OS.has_feature("web") or _pwa_updating:
		return
	JavaScriptBridge.eval("navigator.serviceWorker && navigator.serviceWorker.getRegistration().then(function (r) { if (r) r.update(); })", true)


func _on_pwa_update() -> void:
	if _pwa_updating:
		return
	_pwa_updating = true
	WebLog.note("có phiên bản web mới → tải lại trang")
	LoginScene.set_resume(str(Net.last_login.get("enter", "")))  # tải lại xong vào thẳng nhân vật đang chơi
	if world != null and hud != null and _rc_tries == 0:
		hud.show_toast("Có phiên bản mới — game tự tải lại sau %d giây" % int(PWA_INGAME_DELAY))
		await get_tree().create_timer(PWA_INGAME_DELAY).timeout
	elif login:
		login.set_status("Đang cập nhật phiên bản mới…")
	if JavaScriptBridge.pwa_update() != OK:
		_pwa_updating = false


# ------------------------------------------------------------------ nhật ký lỗi (web)
## scripts/web_log.gd + deploy/web/tq-log.js: 2 s một lần gửi trạng thái (bản đồ, bộ nhớ, fps, số ảnh nạp…) để nếu
## điện thoại giết tab thì nhật ký lần mở sau còn số đo ngay trước lúc tắt.
func _log_setup() -> void:
	if not WebLog.on():
		return
	WebLog.note("client %s khởi động (%s%s%s)" % [G.client_ver(), "ảnh tải theo nhu cầu" if Assets.on() else "ảnh trong pck",
		", điện thoại" if G.phone else "", ", ảnh nhẹ" if G.low_tex else ""])
	var t := Timer.new()
	t.wait_time = 2.0
	t.autostart = true
	t.timeout.connect(_log_tick)
	add_child(t)


func _log_tick() -> void:
	var d := WebLog.mem()
	d["fps"] = int(Engine.get_frames_per_second())
	d["vram_mb"] = int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576)
	d["sheets"] = SpriteSheets._cache.size()
	d["nodes"] = int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
	d["ver"] = G.client_ver()
	if Assets.on():
		d["assets"] = "%s, chờ %d%s" % [Assets.stats_text(), Assets.pending(), ", ảnh nhẹ" if Assets.low else ""]
	if world != null:
		d["map"] = G.map_id()
		d["ents"] = world.entities.size()
	else:
		d["map"] = "(đăng nhập)"
	WebLog.state(d)


# ------------------------------------------------------------------ giữ màn hình sáng (web)
## Screen Wake Lock API (Chrome Android, Safari iOS ≥ 16.4): đang trong game thì điện thoại không tự khoá màn hình khi
## treo máy / tự đánh không chạm → trang không bị đóng băng, không rớt kết nối. Trình duyệt tự nhả khoá khi trang bị ẩn
## (bấm nút nguồn, chuyển app) → xin lại khi trang hiện lại và ở mỗi lần chạm (có thao tác người dùng). Ra màn đăng nhập → nhả.
const WAKE_JS := """
if (!window.__tqWake) {
	var w = window.__tqWake = {want: false, lock: null, busy: false};
	w.get = function () {
		if (!w.want || w.lock || w.busy || !('wakeLock' in navigator) || document.visibilityState !== 'visible') return;
		w.busy = true;
		navigator.wakeLock.request('screen').then(function (l) {
			w.busy = false;
			w.lock = l;
			l.addEventListener('release', function () { w.lock = null; });
			if (!w.want) l.release();
		}).catch(function () { w.busy = false; });
	};
	w.set = function (on) {
		w.want = on;
		if (on) w.get(); else if (w.lock) w.lock.release();
	};
	document.addEventListener('visibilitychange', w.get);
	['pointerdown', 'touchend', 'keydown'].forEach(function (t) { document.addEventListener(t, w.get, true); });
}
"""


func _wake(on: bool) -> void:
	if OS.has_feature("web"):
		JavaScriptBridge.eval(WAKE_JS + "window.__tqWake.set(%s);" % ("true" if on else "false"), true)
