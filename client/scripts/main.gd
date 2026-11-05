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
		login.name_edit.text = "probe%d" % (randi() % 10000)
		login.pass_edit.text = "probe123"
		login._go()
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
		get_tree().quit(0)


func show_login(msg: String) -> void:
	_clear_world()
	if login_layer == null:
		login_layer = CanvasLayer.new()
		add_child(login_layer)
		login = LoginScene.new()
		login_layer.add_child(login)
	login_layer.visible = true
	login.set_status(msg)
	login.set_busy(false)
	Snd.on_login_screen()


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
		"welcome":
			G.server_ver = str(d.get("ver", ""))
			start_world()
		"err":
			if world == null and login:
				login.set_status(str(d.get("msg", "Lỗi")))
				login.set_busy(false)
			elif hud:
				hud.show_toast(str(d.get("msg", "Lỗi")), "bad")


func _on_disconnected(reason: String) -> void:
	G.reset()
	show_login(reason)
