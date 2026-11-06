extends CanvasLayer
## HUD điện thoại: khung nhân vật, mục tiêu, bản đồ nhỏ, menu, joystick, cụm kỹ năng, bình thuốc,
## cưỡi ngựa, theo dõi nhiệm vụ, toast, chat, hồi sinh và quản lý cửa sổ.

const Joystick := preload("res://scripts/joystick.gd")
const TouchButton := preload("res://scripts/touch_button.gd")
const InventoryPanel := preload("res://scripts/ui/inventory_panel.gd")
const NpcPanel := preload("res://scripts/ui/npc_panel.gd")
const SkillPanel := preload("res://scripts/ui/skill_panel.gd")
const QuestPanel := preload("res://scripts/ui/quest_panel.gd")
const ChatPanel := preload("res://scripts/ui/chat_panel.gd")
const ChannelPanel := preload("res://scripts/ui/channel_panel.gd")
const WorldMapPanel := preload("res://scripts/ui/world_map_panel.gd")
const TabPanel := preload("res://scripts/ui/tab_panel.gd")
const MarketTab := preload("res://scripts/ui/market_tab.gd")
const GuildTab := preload("res://scripts/ui/guild_tab.gd")
const SkillBar := preload("res://scripts/skill_bar.gd")
const AutoBattle := preload("res://scripts/auto_battle.gd")

var root: Control
var player_frame: Control
var target_frame: Control
var minimap: Control
var menu: GridContainer
var tracker: VBoxContainer
var toasts: VBoxContainer
var ticker: RichTextLabel
var chat_btn: Button
var pm_btn: Button  # hiện dưới khung mục tiêu khi đang chọn người chơi khác
var joystick: Control
var atk_btn: Control
var skill_btns: Array = []  # [TouchButton, skill_id]
var _skill_cls := ""
var hp_btn: Control
var mp_btn: Control
var ride_btn: Control
var respawn_box: PanelContainer
var panel_layer: Control
var current_panel: Control = null
var ping_label: Label
var ch_btn: Button
var pk_btn: Control  # bật/tắt PK (tắt / đếm ngược / bật)
var pk_safe_lbl: Label  # "Vùng an toàn" khi ở thành mà cờ PK đang bật
var killer_lbl: Label  # màn tử trận: ai hạ gục mình
var map_btn: Button
var logout_btn: Button
var music_btn: Button
var _logout_confirm_until := 0

var _atk_held := false
var _atk_t := 0.0
var _skill_ids: Array = []
var skill_bar = null  # skill_bar.gd — ô 1–4, phím tắt, cast_res
var auto = null  # auto_battle.gd
var auto_btn: Control
var skill_tip: PanelContainer  # tooltip khi giữ ô kỹ năng (cảm ứng)
var _hold_t := {}  # ô -> giây đang giữ


func setup() -> void:
	layer = 10
	root = Control.new()
	root.theme = G.theme
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)

	player_frame = PlayerFrame.new()
	player_frame.gui_input.connect(_tap_to.bind("inventory"))
	root.add_child(player_frame)
	target_frame = TargetFrame.new()
	root.add_child(target_frame)
	minimap = Minimap.new()
	minimap.gui_input.connect(_minimap_input)  # chạm bản đồ nhỏ = tự đi tới; nút "Bản đồ" mở bản đồ thế giới
	root.add_child(minimap)
	map_btn = UI.btn("Bản đồ", open_panel.bind("worldmap"), 84, 36)
	map_btn.add_theme_font_size_override("font_size", 15)
	root.add_child(map_btn)
	logout_btn = UI.btn("Đăng xuất", _logout, 84, 36)
	logout_btn.add_theme_font_size_override("font_size", 14)
	root.add_child(logout_btn)
	music_btn = UI.btn("", _toggle_music, 84, 36)
	music_btn.add_theme_font_size_override("font_size", 14)
	root.add_child(music_btn)
	_music_label()

	tracker = UI.vbox(2)
	tracker.mouse_filter = Control.MOUSE_FILTER_STOP
	tracker.gui_input.connect(_tap_to.bind("quests"))
	root.add_child(tracker)

	menu = GridContainer.new()
	menu.columns = 3
	root.add_child(menu)
	ch_btn = UI.btn("Kênh 1", open_panel.bind("channels"), 110, 36)
	ch_btn.add_theme_font_size_override("font_size", 15)
	root.add_child(ch_btn)
	G.channels_changed.connect(_update_channel_label)
	G.map_changed.connect(_on_map_changed)
	for m in [["Túi đồ", "inventory"], ["Kỹ năng", "skills"], ["N.vụ", "quests"], ["Bang", "guild"], ["Chợ", "market"], ["Chat", "chat"]]:
		var b := UI.btn(m[0], open_panel.bind(m[1]), 70, 50)
		b.add_theme_font_size_override("font_size", 16)
		menu.add_child(b)
		if m[1] == "chat":
			chat_btn = b
	pm_btn = UI.btn("Nhắn riêng", _pm_target, 120, 40)
	pm_btn.add_theme_font_size_override("font_size", 15)
	pm_btn.visible = false
	root.add_child(pm_btn)

	ping_label = UI.label("", 13, Pal.UI_TEXT_DIM)
	ping_label.autowrap_mode = TextServer.AUTOWRAP_OFF
	ping_label.add_theme_color_override("font_color", Pal.UI_TEXT)
	ping_label.add_theme_color_override("font_outline_color", Pal.OUTLINE)
	ping_label.add_theme_constant_override("outline_size", 4)
	root.add_child(ping_label)

	toasts = UI.vbox(4)
	toasts.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(toasts)

	ticker = RichTextLabel.new()
	ticker.bbcode_enabled = true
	ticker.scroll_active = false
	ticker.mouse_filter = Control.MOUSE_FILTER_STOP
	ticker.add_theme_font_size_override("normal_font_size", 15)
	ticker.gui_input.connect(_tap_to.bind("chat"))
	var tsb := StyleBoxFlat.new()
	tsb.bg_color = Color(Pal.UI_PANEL_SOLID, 0.45)
	tsb.set_corner_radius_all(6)
	tsb.content_margin_left = 8
	tsb.content_margin_top = 4
	ticker.add_theme_stylebox_override("normal", tsb)
	root.add_child(ticker)

	joystick = Joystick.new()
	joystick.changed.connect(_on_joy)
	root.add_child(joystick)

	atk_btn = TouchButton.new()
	atk_btn.text = "Đánh"
	atk_btn.hotkey = "5"
	atk_btn.font_size = 24
	atk_btn.accent = Pal.CHIEN[2]
	atk_btn.pressed_down.connect(_atk_down)
	atk_btn.released.connect(_atk_up)
	root.add_child(atk_btn)
	skill_bar = SkillBar.new()
	add_child(skill_bar)
	auto = AutoBattle.new()
	auto.skill_bar = skill_bar
	add_child(auto)
	auto_btn = TouchButton.new()
	auto_btn.text = "AUTO"
	auto_btn.font_size = 20
	auto_btn.accent = Pal.UI_GOOD
	auto_btn.tooltip_text = "Tự động chiến đấu (phím R)"
	auto_btn.pressed_down.connect(func(): auto.toggle())
	root.add_child(auto_btn)
	skill_tip = PanelContainer.new()
	skill_tip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	skill_tip.add_child(UI.label("", 16))
	skill_tip.visible = false
	root.add_child(skill_tip)
	_build_skill_btns()
	hp_btn = _small_btn("Máu", Pal.UI_HP, _use_potion.bind("hp"))
	mp_btn = _small_btn("N.lực", Pal.UI_MP, _use_potion.bind("mp"))
	ride_btn = _small_btn("Cưỡi", Pal.UI_GOLD, func(): Net.send("ride"))
	pk_btn = _small_btn("PK", Pal.UI_TEXT_DIM, _toggle_pk)
	pk_btn.tooltip_text = "Bật/tắt PK (đánh người chơi cũng bật PK, ngoài thành)"
	pk_safe_lbl = UI.label("Vùng an toàn", 14, Pal.UI_GOOD)
	pk_safe_lbl.autowrap_mode = TextServer.AUTOWRAP_OFF
	pk_safe_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	pk_safe_lbl.add_theme_color_override("font_outline_color", Pal.OUTLINE)
	pk_safe_lbl.add_theme_constant_override("outline_size", 4)
	pk_safe_lbl.visible = false
	root.add_child(pk_safe_lbl)

	respawn_box = PanelContainer.new()
	var rv := UI.vbox(12)
	respawn_box.add_child(rv)
	rv.add_child(UI.title("Bạn đã trọng thương!", 28))
	killer_lbl = UI.label("", 18, Pal.UI_HP)
	killer_lbl.visible = false
	rv.add_child(killer_lbl)
	rv.add_child(UI.label("Mất một phần kinh nghiệm. Hồi sinh tại thành Trác Quận?", 18))
	rv.add_child(UI.btn("Hồi sinh tại thành", func(): Net.send("respawn"), 0, 60))
	respawn_box.visible = false
	root.add_child(respawn_box)

	panel_layer = Control.new()
	panel_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	panel_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(panel_layer)
	root.move_child(toasts, -1)  # thông báo phải nổi trên bảng (Chợ, Cửa hàng…), nếu không lỗi từ server bị che

	G.toast.connect(show_toast)
	G.npc_opened.connect(func(nid): open_panel("npc", nid))
	G.chat_received.connect(func(_m): _refresh_ticker())
	G.chat_received.connect(_on_chat)
	G.me_changed.connect(_on_me)
	root.resized.connect(_layout)
	_layout()
	_on_me()
	_refresh_ticker()


func _on_joy(v: Vector2) -> void:
	if G.world:
		G.world.joy = v


func _atk_down() -> void:
	_atk_held = true
	_atk_t = 0.0


func _atk_up() -> void:
	_atk_held = false


func _toggle_pk() -> void:
	var on: bool = G.pk().get("on", false) == true
	if not on and int(G.me.get("lv", 1)) < G.PK_MIN_LV:
		show_toast("Cần đạt cấp %d để bật PK" % G.PK_MIN_LV, "info")
		return
	Net.send("pk_toggle", {"on": not on})


## Nút PK: TẮT / đếm ngược khi vừa bật / BẬT (cam), đỏ tên = viền đỏ; ở thành hiện "Vùng an toàn".
func _update_pk_btn() -> void:
	var p := G.pk()
	var on: bool = p.get("on", false) == true
	var wait := G.pk_ms("ready_ms") if on and p.get("active", false) != true else 0
	pk_btn.text = "PK"
	pk_btn.sub = ("%ds" % ceili(wait / 1000.0)) if wait > 0 else ("BẬT" if on else "TẮT")
	pk_btn.accent = Color(1.0, 0.24, 0.2) if p.get("red", false) == true else (Color(1.0, 0.62, 0.18) if on else Pal.UI_TEXT_DIM)
	pk_btn.glow = on and wait <= 0
	pk_btn.held = on
	pk_btn.dim = not on and int(G.me.get("lv", 1)) < G.PK_MIN_LV
	var pts := int(p.get("pts", 0))
	pk_btn.badge = str(pts) if pts > 0 else ""
	pk_btn.queue_redraw()
	pk_safe_lbl.visible = on and G.in_town()


func _toggle_music() -> void:
	Snd.unlock()
	Snd.set_music(not Snd.music_on, Snd.music_vol if Snd.music_vol > 0.05 else 0.7)
	_music_label()


func _music_label() -> void:
	music_btn.text = "♪ Nhạc: Bật" if Snd.music_on and Snd.music_vol > 0.001 else "♪ Nhạc: Tắt"


func _small_btn(t: String, accent: Color, cb: Callable) -> Control:
	var b := TouchButton.new()
	b.text = t
	b.font_size = 14
	b.accent = accent
	b.pressed_down.connect(cb)
	root.add_child(b)
	return b


func _minimap_input(event: InputEvent) -> void:
	var pos = null
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		pos = event.position
	elif event is InputEventScreenTouch and event.pressed:
		pos = event.position
	if pos == null or G.world == null:
		return
	var w := float(G.map.get("w", 4800))
	var h := float(G.map.get("h", 3600))
	var sc: float = min(minimap.size.x / w, minimap.size.y / h)
	if sc <= 0.0 or pos.x > w * sc or pos.y > h * sc:
		return
	G.world.minimap_goto(pos / sc)
	minimap.accept_event()


func _tap_to(event: InputEvent, what: String) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		open_panel(what)


# Nút kỹ năng phụ thuộc hệ (me.cls) — `me` tới sau `welcome`, nên dựng lại khi biết hệ.
func _build_skill_btns() -> void:
	# dựng lại khi biết hệ hoặc khi thứ tự ô (me.skill_bar) đổi
	var cls := str(G.me.get("cls", ""))
	if cls == "":
		return
	var ids: Array = skill_bar.slot_skills() if skill_bar else []
	var key := cls + ":" + ",".join(ids)
	if key == _skill_cls:
		return
	_skill_cls = key
	for e in skill_btns:
		e[0].queue_free()
	skill_btns.clear()
	_skill_ids = ids
	for i in min(4, _skill_ids.size()):
		var sb := TouchButton.new()
		sb.font_size = 15
		var sid: String = _skill_ids[i]
		sb.hotkey = str(i + 1)
		sb.pressed_down.connect(func(): skill_bar.press_slot(i))
		root.add_child(sb)
		skill_btns.append([sb, sid])
	# nút tạo sau cùng sẽ vẽ đè lên cửa sổ → đưa hộp hồi sinh + lớp cửa sổ lên trên cùng
	if respawn_box:
		root.move_child(respawn_box, -1)
	if panel_layer:
		root.move_child(panel_layer, -1)
	if is_inside_tree():
		_layout()


func _layout() -> void:
	var vs := root.size
	if vs.x <= 0:
		vs = root.get_viewport_rect().size
	player_frame.position = Vector2(10, 10)
	player_frame.size = Vector2(390, 136)
	tracker.position = Vector2(14, 154)
	tracker.size = Vector2(330, 10)
	target_frame.size = Vector2(320, 84 if UI.ui_tex("ui_panel_dark") != null else 64)
	target_frame.position = Vector2((vs.x - 320) / 2, 10)
	pm_btn.size = Vector2(120, 40)
	pm_btn.position = Vector2((vs.x - 120) / 2, target_frame.position.y + target_frame.size.y + 6)
	minimap.size = Vector2(200, 150)
	minimap.position = Vector2(vs.x - 210, 10)
	map_btn.size = Vector2(84, 36)
	map_btn.position = Vector2(vs.x - 302, 10)
	logout_btn.size = Vector2(84, 36)
	logout_btn.position = Vector2(vs.x - 302, 52)
	music_btn.size = Vector2(84, 36)
	music_btn.position = Vector2(vs.x - 302, 94)
	ch_btn.position = Vector2(vs.x - 210, 166)
	ch_btn.size = Vector2(110, 36)
	var mw := menu.get_combined_minimum_size().x
	menu.position = Vector2(vs.x - maxf(238.0, mw + 8.0), 208)
	ping_label.position = Vector2(vs.x - 94, 166)
	ping_label.size = Vector2(92, 36)
	toasts.position = Vector2(vs.x / 2 - 260, 84)
	toasts.size = Vector2(520, 10)
	ticker.size = Vector2(480, 76)
	ticker.position = Vector2((vs.x - 480) / 2, vs.y - 86)
	joystick.size = Vector2(min(440.0, vs.x * 0.36), 340)
	joystick.position = Vector2(0, vs.y - 340)
	var c := Vector2(vs.x - 110, vs.y - 110)
	atk_btn.size = Vector2(144, 144)
	atk_btn.position = c - atk_btn.size / 2
	# 4 nút kỹ năng trên cung tròn bán kính 180 quanh nút Đánh, cách nhau 40° (dây cung 123 > 100) —
	# nút cuối ở 285° vẫn cách mép phải ≥ 20 px; viewport luôn ≥ 1280×720 (stretch expand) nên không tràn
	for i in skill_btns.size():
		var b: Control = skill_btns[i][0]
		b.size = Vector2(100, 100)
		var ang := deg_to_rad(165.0 + 40.0 * i)
		var bp := c + Vector2.from_angle(ang) * 180.0 - b.size / 2
		bp.x = clampf(bp.x, 4.0, vs.x - b.size.x - 4.0)
		bp.y = clampf(bp.y, 4.0, vs.y - b.size.y - 4.0)
		b.position = bp
	hp_btn.size = Vector2(70, 70)
	mp_btn.size = Vector2(70, 70)
	ride_btn.size = Vector2(70, 70)
	hp_btn.position = c + Vector2(-290, 40) - hp_btn.size / 2
	mp_btn.position = c + Vector2(-290, -50) - mp_btn.size / 2
	ride_btn.position = c + Vector2(-260, -140) - ride_btn.size / 2
	pk_btn.size = Vector2(70, 70)
	pk_btn.position = c + Vector2(-385, -105) - pk_btn.size / 2
	pk_safe_lbl.size = Vector2(120, 20)
	pk_safe_lbl.position = pk_btn.position + Vector2(-25, -24)
	auto_btn.size = Vector2(84, 84)
	auto_btn.position = c + Vector2(-385, -5) - auto_btn.size / 2
	respawn_box.position = (vs - Vector2(460, 200)) / 2
	respawn_box.size = Vector2(460, 200)


# ------------------------------------------------------------------ cập nhật

func _process(delta: float) -> void:
	_build_skill_btns()
	if _atk_held:
		_atk_t -= delta
		if _atk_t <= 0:
			_atk_t = 0.15
			var basic := G.basic_skill()
			if basic != "" and G.world:
				G.world.cast(basic)
	var mp := float(G.me.get("mp", 0))
	var lv := int(G.me.get("lv", 1))
	for e in skill_btns:
		var b = e[0]
		var sid: String = e[1]
		var sd := G.skill_def(sid)
		var slv := G.skill_lv(sid)
		var words := str(sd.get("name", sid)).split(" ", false)
		b.text = " ".join(words.slice(0, 2))
		b.icon = SpriteSheets.skill_icon(sid)
		b.accent = _skill_accent(sd)
		b.locked = slv <= 0 or lv < int(sd.get("unlock", 1))
		b.sub = ("Cấp %d" % int(sd.get("unlock", 1))) if b.locked else ("Lv%d" % slv)
		b.dim = mp < float(sd.get("mp", 0))
		var rem := G.cd_remaining(sid)
		var cd := float(sd.get("cd", 1))
		b.cd_frac = clamp(rem / cd, 0.0, 1.0) if cd > 0 and rem > 0 else 0.0
		b.cd_text = "%.0f" % ceil(rem / 1000.0) if rem > 0 else ""
		b.glow = skill_bar.is_ready(sid)
		b.badge = "A" if auto.enabled and skill_bar.slot_auto(sid) else ""
		b.tooltip_text = skill_bar.tooltip(sid)
		b.queue_redraw()
	_update_skill_tip(delta)
	auto_btn.glow = auto.enabled
	auto_btn.held = auto.enabled
	auto_btn.sub = (auto.status if auto.status != "" else "BẬT") if auto.enabled else "TẮT"
	auto_btn.queue_redraw()
	_update_pk_btn()
	var hp_slot := _potion_slot("hp")
	var mp_slot := _potion_slot("mp")
	var now := Time.get_ticks_msec()
	var hp_wait := int(G.pot_ready.get("hp", 0)) - now
	var mp_wait := int(G.pot_ready.get("mp", 0)) - now
	hp_btn.sub = ("%.1fs" % (hp_wait / 1000.0)) if hp_wait > 0 and hp_slot >= 0 else _potion_count(hp_slot)
	mp_btn.sub = ("%.1fs" % (mp_wait / 1000.0)) if mp_wait > 0 and mp_slot >= 0 else _potion_count(mp_slot)
	hp_btn.dim = hp_slot < 0 or hp_wait > 0
	mp_btn.dim = mp_slot < 0 or mp_wait > 0
	hp_btn.queue_redraw()
	mp_btn.queue_redraw()
	atk_btn.queue_redraw()
	var fps := "FPS %d" % int(Engine.get_frames_per_second())
	ping_label.text = ("Ping %d ms\n%s" % [Net.latency_ms, fps]) if Net.latency_ms >= 0 else fps
	player_frame.queue_redraw()
	_update_pm_btn()
	target_frame.queue_redraw()
	minimap.queue_redraw()


## Giữ ô kỹ năng ≥ 0,5 s (cảm ứng) → hiện tên / mô tả phía trên ô.
func _update_skill_tip(delta: float) -> void:
	var shown := false
	for i in skill_btns.size():
		var b = skill_btns[i][0]
		_hold_t[i] = (float(_hold_t.get(i, 0.0)) + delta) if b.held else 0.0
		if float(_hold_t[i]) >= 0.5:
			var l: Label = skill_tip.get_child(0)
			l.text = skill_bar.tooltip(skill_btns[i][1])
			skill_tip.reset_size()
			var vs := root.size
			skill_tip.position = Vector2(clampf(b.position.x - 120, 8, vs.x - skill_tip.size.x - 8), maxf(8, b.position.y - skill_tip.size.y - 8))
			shown = true
	skill_tip.visible = shown


func _skill_accent(sd: Dictionary) -> Color:
	match str(sd.get("kind", "")):
		"heal":
			return Pal.FX_HEAL[1]
		"buff":
			return Pal.FX_BUFF[1]
		"aoe_target":
			return Pal.FX_ARRAY[1] if float(sd.get("radius", 0)) >= 180 else Pal.FX_FIRE[1]
	match str(sd.get("cls", "")):
		"muu":
			return Pal.FX_LIGHTNING[1]
		"cung":
			return Pal.FX_WIND[1]
	return Pal.FX_PHYS[1]


func _on_me() -> void:
	_update_channel_label()
	atk_btn.icon = SpriteSheets.skill_icon(G.basic_skill())
	var has_mount: bool = G.equip().get("mount", null) is Dictionary
	ride_btn.visible = has_mount
	ride_btn.text = "Xuống" if G.me.get("riding", false) else "Cưỡi"
	ride_btn.queue_redraw()
	respawn_box.visible = G.me.get("dead", false) == true
	var kb = G.pk().get("killed_by", null)
	killer_lbl.visible = kb is String and kb != ""
	killer_lbl.text = "Bạn bị %s hạ gục" % str(kb) if killer_lbl.visible else ""
	_refresh_tracker()


func _refresh_tracker() -> void:
	UI.clear(tracker)
	var n := 0
	for a in G.active_quests():
		if not (a is Dictionary) or n >= 3:
			continue
		n += 1
		var q := G.quest_def(a.get("id", ""))
		var l := UI.label("", 15)
		l.mouse_filter = Control.MOUSE_FILTER_PASS
		l.add_theme_color_override("font_outline_color", Pal.OUTLINE)
		l.add_theme_constant_override("outline_size", 4)
		if a.get("done", false):
			l.text = "✔ %s — trả nhiệm vụ" % str(q.get("name", ""))
			l.add_theme_color_override("font_color", Pal.UI_GOOD)
		else:
			l.text = "• %s: %s" % [str(q.get("name", "")), G.quest_progress_text(a.get("id", ""))]
			l.add_theme_color_override("font_color", Pal.UI_TEXT)
		tracker.add_child(l)


func _refresh_ticker() -> void:
	var lines: Array = []
	var from: int = max(0, G.chat_log.size() - 3)
	for i in range(from, G.chat_log.size()):
		lines.append(ChatPanel.fmt(G.chat_log[i]))
	ticker.text = "\n".join(lines)
	ticker.visible = lines.size() > 0


# ------------------------------------------------------------------ hành động

func _cast(sid: String) -> void:
	if G.world:
		G.world.cast(sid)


func _potion_count(slot: int) -> String:
	if slot < 0:
		return "hết"
	return "x%d" % G.count_item(G.bag()[slot].get("item", ""))


func _potion_slot(kind: String) -> int:
	var b := G.bag()
	for i in b.size():
		var st = b[i]
		if not (st is Dictionary):
			continue
		var d := G.item_def(st.get("item", ""))
		if str(d.get("kind", "")) != "consumable":
			continue
		if kind == "hp" and (int(d.get("heal_hp", 0)) > 0 or float(d.get("heal_pct", 0)) > 0):
			return i
		if kind == "mp" and int(d.get("heal_mp", 0)) > 0:
			return i
	return -1


func _use_potion(kind: String) -> void:
	var s := _potion_slot(kind)
	if s >= 0:
		Net.send("use", {"slot": s})
	else:
		show_toast("Hết bình %s — mua ở tạp hóa" % ("máu" if kind == "hp" else "nội lực"), "bad")


func on_target_changed() -> void:
	target_frame.queue_redraw()
	_update_pm_btn()


func _target_player_name() -> String:
	var tv = G.world.target_view() if G.world else null
	if tv == null or tv.kind != "p" or tv.is_me:
		return ""
	return str(tv.info.get("n", ""))


func _update_pm_btn() -> void:
	if pm_btn:
		pm_btn.visible = _target_player_name() != ""


func _pm_target() -> void:
	var n := _target_player_name()
	if n != "":
		open_panel("chat", n)


## Tin riêng tới khi khung chat đang đóng → toast + chấm đỏ trên nút Chat.
func _on_chat(m: Dictionary) -> void:
	var chat_open: bool = current_panel != null and is_instance_valid(current_panel) and current_panel is ChatPanel
	if chat_open:
		G.pm_unread = 0
	elif str(m.get("ch", "")) == "pm" and str(m.get("from", "")) != str(G.me.get("name", "")):
		show_toast("Tin riêng từ %s: %s" % [str(m.get("from", "")), str(m.get("text", "")).substr(0, 40)], "info")
	_update_chat_badge()


func _update_chat_badge() -> void:
	if chat_btn:
		chat_btn.text = "Chat" if G.pm_unread <= 0 else "Chat •%d" % G.pm_unread
		if G.pm_unread > 0:
			chat_btn.add_theme_color_override("font_color", Color("#F59BE0"))
		else:
			chat_btn.remove_theme_color_override("font_color")


func show_toast(msg: String, kind := "info") -> void:
	if msg == "":
		return
	var p := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Pal.UI_PANEL
	sb.border_color = {"good": Pal.UI_GOOD, "bad": Pal.UI_BAD}.get(kind, Pal.UI_GOLD)
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(8)
	sb.content_margin_left = 12
	sb.content_margin_right = 12
	sb.content_margin_top = 6
	sb.content_margin_bottom = 6
	p.add_theme_stylebox_override("panel", sb)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var l := UI.label(msg, 18, {"good": Pal.UI_GOOD, "bad": Pal.UI_BAD}.get(kind, Pal.UI_TEXT))
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	p.add_child(l)
	toasts.add_child(p)
	while toasts.get_child_count() > 4:
		var old := toasts.get_child(0)
		toasts.remove_child(old)
		old.queue_free()
	var tw := p.create_tween()
	tw.tween_interval(2.4)
	tw.tween_property(p, "modulate:a", 0.0, 0.4)
	tw.tween_callback(p.queue_free)


func _update_channel_label() -> void:
	if ch_btn:
		ch_btn.text = "Kênh %d" % int(G.channels.get("cur", G.me.get("ch", 1)))
	if minimap:
		minimap.queue_redraw()


func _on_map_changed() -> void:
	# cửa sổ NPC / chợ... không còn hợp lệ ở bản đồ mới
	if current_panel and is_instance_valid(current_panel) and current_panel.get_script() == NpcPanel:
		close_panel()
	_update_channel_label()


func open_panel(what: String, arg = null) -> void:
	if current_panel and is_instance_valid(current_panel):
		current_panel.queue_free()
	current_panel = null
	var p: Control = null
	match what:
		"inventory":
			p = InventoryPanel.new()
		"skills":
			p = SkillPanel.new()
		"quests":
			p = QuestPanel.new()
		"chat":
			p = ChatPanel.new()
			if arg != null:
				p.pm_to = str(arg)
			G.pm_unread = 0
			_update_chat_badge()
		"channels":
			p = ChannelPanel.new()
		"worldmap":
			p = WorldMapPanel.new()
		"npc":
			p = NpcPanel.new()
			p.npc_id = str(arg)
		"market":
			p = TabPanel.new()
			p.title_text = "Chợ giao dịch"
			p.note = "Xem giá ở mọi nơi. Mua bán cần đứng gần Thương nhân Chân."
			p.inner = MarketTab.new()
		"guild":
			p = TabPanel.new()
			p.title_text = "Bang hội"
			p.note = "Lập bang cần gặp Quan bang hội trong thành."
			p.inner = GuildTab.new()
	if p == null:
		return
	if G.world:
		G.world.joy = Vector2.ZERO
	Snd.ui("panel_open")
	panel_layer.add_child(p)
	current_panel = p


func close_panel() -> void:
	if current_panel and is_instance_valid(current_panel):
		current_panel.close()
	current_panel = null


# ================================================================== widget vẽ tay

class PlayerFrame extends Control:
	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP

	func _bar(r: Rect2, frac: float, col: Color, txt: String) -> void:
		draw_rect(r.grow(2), Pal.OUTLINE)
		draw_rect(r, Pal.UI_PANEL_SOLID)
		draw_rect(Rect2(r.position, Vector2(r.size.x * clamp(frac, 0.0, 1.0), r.size.y)), col)
		draw_rect(Rect2(r.position, Vector2(r.size.x * clamp(frac, 0.0, 1.0), r.size.y * 0.35)), Color(Pal.hi(col), 0.5))
		if txt != "":
			draw_string_outline(G.font, Vector2(r.position.x, r.end.y - 2), txt, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 13, 3, Pal.OUTLINE)
			draw_string(G.font, Vector2(r.position.x, r.end.y - 2), txt, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 13, Pal.UI_TEXT)

	func _draw() -> void:
		var me := G.me
		var panel := UI.ui_box("ui_panel_dark")
		var cls := str(me.get("cls", "chien"))
		var avatar := UI.ui_tex("ui_avatar_" + cls)
		if panel == null or avatar == null:
			_draw_plain(me, cls)
			return
		# bộ ảnh UI: khung gỗ 9-slice 390×136, chân dung hệ 104 px, thanh máu / nội lực / kinh nghiệm có khung
		draw_style_box(panel, Rect2(Vector2.ZERO, size))
		var ac := Vector2(68, 68)
		draw_texture_rect(avatar, Rect2(ac - Vector2(52, 52), Vector2(104, 104)), false)
		draw_circle(Vector2(108, 108), 17, Pal.OUTLINE)
		draw_circle(Vector2(108, 108), 15, Pal.UI_WOOD)
		draw_arc(Vector2(108, 108), 15, 0, TAU, 24, Pal.UI_GOLD, 2)
		draw_string(G.font, Vector2(92, 114), str(int(me.get("lv", 1))), HORIZONTAL_ALIGNMENT_CENTER, 32, 15, Pal.UI_TITLE)
		var x := 132.0
		var bw := size.x - x - 20
		draw_string_outline(G.font, Vector2(x, 36), str(me.get("name", "")), HORIZONTAL_ALIGNMENT_LEFT, 140, 18, 4, Pal.OUTLINE)
		draw_string(G.font, Vector2(x, 36), str(me.get("name", "")), HORIZONTAL_ALIGNMENT_LEFT, 140, 18, Pal.UI_TITLE)
		draw_string(G.font, Vector2(x, 36), "Lực chiến %d" % int(me.get("power", 0)), HORIZONTAL_ALIGNMENT_RIGHT, bw, 14, Pal.FX_FIRE[1])
		var hp := float(me.get("hp", 0))
		var mhp: float = max(1.0, float(me.get("mhp", 1)))
		var mp := float(me.get("mp", 0))
		var mmp: float = max(1.0, float(me.get("mmp", 1)))
		var ex := float(me.get("exp", 0))
		var exn: float = max(1.0, float(me.get("exp_next", 1)))
		var hr := Rect2(x, 42, bw, 24)
		var mr := Rect2(x, 66, bw, 22)
		UI.draw_bar(self, "hp", hr, hp / mhp)
		UI.draw_bar(self, "mp", mr, mp / mmp)
		UI.draw_bar(self, "exp", Rect2(x, 89, bw, 16), ex / exn)
		_txt(Rect2(hr.position + Vector2(12, 4), Vector2(bw - 24, 16)), "%d / %d" % [int(hp), int(mhp)])
		_txt(Rect2(mr.position + Vector2(12, 4), Vector2(bw - 24, 14)), "%d / %d" % [int(mp), int(mmp)])
		draw_string(G.font, Vector2(x, 118), "Vàng %d" % int(me.get("gold", 0)), HORIZONTAL_ALIGNMENT_LEFT, 110, 14, Pal.UI_TITLE)
		draw_string(G.font, Vector2(x + 100, 118), "EXP %.1f%%" % (ex / exn * 100.0), HORIZONTAL_ALIGNMENT_LEFT, 90, 13, Pal.UI_TEXT_DIM)
		var sp := int(me.get("sp", 0))
		if sp > 0:
			draw_string(G.font, Vector2(x + 172, 118), "+%d điểm KN" % sp, HORIZONTAL_ALIGNMENT_LEFT, 90, 13, Pal.UI_GOOD)

	func _txt(r: Rect2, t: String) -> void:
		draw_string_outline(G.font, Vector2(r.position.x, r.end.y - 2), t, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 13, 3, Pal.OUTLINE)
		draw_string(G.font, Vector2(r.position.x, r.end.y - 2), t, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 13, Pal.UI_TEXT)

	## Không có bộ ảnh UI: khung vẽ tay như cũ (giãn theo chiều cao mới).
	func _draw_plain(me: Dictionary, cls: String) -> void:
		var bg := Rect2(Vector2.ZERO, size)
		draw_rect(bg, Pal.UI_PANEL)
		draw_rect(bg, Pal.UI_WOOD, false, 4)
		draw_rect(bg.grow(-4), Pal.UI_GOLD, false, 1)
		var cc: Array = Pal.cls_colors(cls)
		var ac := Vector2(56, 56)
		draw_circle(ac, 46, Pal.OUTLINE)
		draw_circle(ac, 43, Pal.shade(cc[0]))
		draw_circle(ac - Vector2(5, 5), 37, cc[0])
		draw_arc(ac, 44, 0, TAU, 40, Pal.UI_GOLD, 3)
		var cname := str(G.defs.get("classes", {}).get(cls, {}).get("name", cls))
		var initial := cname.substr(0, 1) if cname != "" else "?"
		draw_string_outline(G.title_font, Vector2(ac.x - 40, ac.y + 14), initial, HORIZONTAL_ALIGNMENT_CENTER, 80, 38, 6, Pal.OUTLINE)
		draw_string(G.title_font, Vector2(ac.x - 40, ac.y + 14), initial, HORIZONTAL_ALIGNMENT_CENTER, 80, 38, Pal.UI_TITLE)
		# cấp
		draw_circle(Vector2(92, 92), 16, Pal.OUTLINE)
		draw_circle(Vector2(92, 92), 14, Pal.UI_WOOD)
		draw_string(G.font, Vector2(76, 98), str(int(me.get("lv", 1))), HORIZONTAL_ALIGNMENT_CENTER, 32, 15, Pal.UI_TITLE)
		var x := 116.0
		draw_string_outline(G.font, Vector2(x, 26), str(me.get("name", "")), HORIZONTAL_ALIGNMENT_LEFT, 150, 18, 4, Pal.OUTLINE)
		draw_string(G.font, Vector2(x, 26), str(me.get("name", "")), HORIZONTAL_ALIGNMENT_LEFT, 150, 18, Pal.UI_TITLE)
		var pw := "Lực chiến %d" % int(me.get("power", 0))
		draw_string(G.font, Vector2(x + 140, 26), pw, HORIZONTAL_ALIGNMENT_RIGHT, size.x - x - 150, 15, Pal.FX_FIRE[1])
		var hp := float(me.get("hp", 0))
		var mhp: float = max(1.0, float(me.get("mhp", 1)))
		var mp := float(me.get("mp", 0))
		var mmp: float = max(1.0, float(me.get("mmp", 1)))
		var ex := float(me.get("exp", 0))
		var exn: float = max(1.0, float(me.get("exp_next", 1)))
		var bw := size.x - x - 12
		_bar(Rect2(x, 36, bw, 16), hp / mhp, Pal.UI_HP, "%d / %d" % [int(hp), int(mhp)])
		_bar(Rect2(x, 58, bw, 14), mp / mmp, Pal.UI_MP, "%d / %d" % [int(mp), int(mmp)])
		_bar(Rect2(x, 78, bw, 8), ex / exn, Pal.UI_EXP, "")
		draw_string(G.font, Vector2(x, 106), "Vàng %d" % int(me.get("gold", 0)), HORIZONTAL_ALIGNMENT_LEFT, 140, 15, Pal.UI_TITLE)
		draw_string(G.font, Vector2(x + 120, 106), "EXP %.1f%%" % (ex / exn * 100.0), HORIZONTAL_ALIGNMENT_LEFT, 140, 14, Pal.UI_TEXT_DIM)
		var sp := int(me.get("sp", 0))
		if sp > 0:
			draw_string(G.font, Vector2(x + 210, 106), "+%d điểm KN" % sp, HORIZONTAL_ALIGNMENT_LEFT, 120, 14, Pal.UI_GOOD)


class TargetFrame extends Control:
	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		if G.world == null:
			return
		var tv = G.world.target_view()
		if tv == null:
			return
		var inf: Dictionary = tv.info
		var r := Rect2(Vector2.ZERO, size)
		var panel := UI.ui_box("ui_panel_dark")
		if panel != null:
			draw_style_box(panel, r)
		else:
			draw_rect(r, Pal.UI_PANEL)
			draw_rect(r, Pal.UI_WOOD, false, 3)
		var boss: bool = tv.kind == "m" and G.monster_def(inf.get("mt", "")).get("boss", false)
		var nm := "%s  Lv%d" % [str(inf.get("n", "")), int(inf.get("lv", 0))]
		var ny := 24.0 if panel == null else 38.0
		var ncol: Color = Pal.FX_FIRE[1] if boss else Pal.UI_TEXT
		if tv.kind == "p":
			# PK: đỏ tên / bật PK (cam) + có đánh được không
			if inf.get("red", false) == true:
				ncol = Color(1.0, 0.24, 0.2)
				nm += "  [Đỏ tên]"
			elif inf.get("pk", false) == true:
				ncol = Color(1.0, 0.62, 0.18)
				nm += "  [PK]"
			if G.world.pk_can_attack(tv.id):
				ncol = ncol.lightened(0.15)
				nm = "» " + nm + " «"
		draw_string_outline(G.font, Vector2(0, ny), nm, HORIZONTAL_ALIGNMENT_CENTER, size.x, 17, 4, Pal.OUTLINE)
		draw_string(G.font, Vector2(0, ny), nm, HORIZONTAL_ALIGNMENT_CENTER, size.x, 17, ncol)
		var hp := float(inf.get("hp", 0))
		var mhp: float = max(1.0, float(inf.get("mhp", 1)))
		var br := Rect2(12, 36, size.x - 24, 16)
		if UI.draw_bar(self, "hp", Rect2(18, 44, size.x - 36, 24), hp / mhp):
			br = Rect2(30, 48, size.x - 60, 16)
		else:
			draw_rect(br.grow(2), Pal.OUTLINE)
			draw_rect(br, Pal.UI_PANEL_SOLID)
			draw_rect(Rect2(br.position, Vector2(br.size.x * clamp(hp / mhp, 0.0, 1.0), br.size.y)), Pal.UI_HP)
		var t := "%d / %d" % [int(hp), int(mhp)]
		draw_string(G.font, Vector2(br.position.x, br.end.y - 2), t, HORIZONTAL_ALIGNMENT_CENTER, br.size.x, 13, Pal.UI_TEXT)


class Minimap extends Control:
	## Bản đồ hiện tại thu nhỏ: vùng, suối, đường, thành, cổng, NPC, quái/người chơi trong tầm nhìn, vị trí mình;
	## dải tên bản đồ + kênh ở trên. Chạm để tự đi tới điểm đó (cờ đích vẽ trên bản đồ nhỏ).
	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP

	func _poly(v, sc: float, w: float, col: Color) -> void:
		if not (v is Array):
			return
		for r in v:
			if not (r is Dictionary):
				continue
			var pts := PackedVector2Array()
			for p in r.get("pts", []):
				if p is Array and p.size() >= 2:
					pts.append(Vector2(float(p[0]), float(p[1])) * sc)
			if pts.size() >= 2:
				draw_polyline(pts, col, max(w, float(r.get("w", 128)) * sc), true)

	func _rc(a, sc: float) -> Rect2:
		if a is Array and a.size() >= 4:
			return Rect2(Vector2(float(a[0]), float(a[1])) * sc, Vector2(float(a[2]), float(a[3])) * sc)
		return Rect2()

	func _draw() -> void:
		var m := G.map
		var w := float(m.get("w", 4800))
		var h := float(m.get("h", 3600))
		var sc: float = min(size.x / w, size.y / h)
		var r := Rect2(Vector2.ZERO, Vector2(w, h) * sc)
		draw_rect(r.grow(3), Pal.UI_WOOD)
		draw_rect(r, Pal.GRASS[1])
		var MR = preload("res://scripts/map_renderer.gd")
		var zs = m.get("zones", [])
		if zs is Array:
			for z in zs:
				if not (z is Dictionary):
					continue
				var col: Color = Pal.shade(MR.ground_color(str(z.get("ground", "grass"))))
				var poly = z.get("poly")
				if poly is Array and poly.size() >= 3:
					var pts := PackedVector2Array()
					for q in poly:
						if q is Array and q.size() >= 2:
							pts.append(Vector2(float(q[0]), float(q[1])) * sc)
					if pts.size() >= 3:
						draw_colored_polygon(pts, col)
				else:
					draw_rect(_rc(z.get("rect"), sc), col)
		_poly(m.get("water", []), sc, 2.0, Pal.WATER)
		_poly(m.get("roads", []), sc, 1.5, Pal.DIRT)
		var sr := _rc(m.get("safe", null), sc)
		if sr.size.x > 0:
			draw_rect(sr, Pal.PAVING)
			draw_rect(sr, Pal.EARTH_WALL.darkened(0.4), false, 1.5)
		# cổng sang bản đồ khác
		var pulse := 0.6 + 0.4 * sin(Time.get_ticks_msec() / 300.0)
		for p in m.get("portals", []):
			if p is Dictionary:
				var pr := _rc(p.get("rect"), sc).grow(2)
				draw_rect(pr, Color(Pal.FX_WIND[1], pulse))
				draw_rect(pr, Pal.FX_WIND[2], false, 1)
		for n in G.npcs_here():
			draw_circle(Vector2(float(n.get("x", 0)), float(n.get("y", 0))) * sc, 1.5, Pal.UI_TITLE)
		if G.world:
			for id in G.world.entities:
				var ev = G.world.entities[id]
				if id == G.my_id or not ev.visible:
					continue
				draw_circle(ev.position * sc, 1.5, Pal.UI_HP if ev.kind == "m" else Pal.UI_INFO)
			var gp = G.world.goal_point()
			if gp != null:  # cờ đích khi đang tự đi (chạm bản đồ nhỏ)
				var g: Vector2 = gp * sc
				draw_line(g, g + Vector2(0, -9), Pal.UI_TITLE, 1.5)
				draw_colored_polygon(PackedVector2Array([g + Vector2(0, -9), g + Vector2(6, -7), g + Vector2(0, -5)]), Pal.UI_HP)
			var me_p: Vector2 = G.world.my_pos() * sc
			# khung tầm nhìn
			var view: Vector2 = G.world.get_viewport_rect().size * sc
			draw_rect(Rect2(me_p - view / 2, view), Color(Pal.UI_PAPER, 0.6), false, 1)
			draw_circle(me_p, 4, Pal.OUTLINE)
			draw_circle(me_p, 3, Pal.UI_PAPER)
		draw_rect(r, Pal.UI_GOLD, false, 2)
		# tên bản đồ + kênh
		var title := "%s · Kênh %d" % [str(m.get("name", "")), int(G.channels.get("cur", G.me.get("ch", 1)))]
		draw_rect(Rect2(0, 0, r.size.x, 20), Color(Pal.UI_PANEL_SOLID, 0.75))
		draw_string_outline(G.font, Vector2(0, 15), title, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 13, 3, Pal.OUTLINE)
		draw_string(G.font, Vector2(0, 15), title, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 13, Pal.UI_TITLE)


## Bấm 2 lần trong 3 giây để đăng xuất (tránh chạm nhầm). Server tự lưu khi ngắt kết nối.
func _logout() -> void:
	var now := Time.get_ticks_msec()
	if now > _logout_confirm_until:
		_logout_confirm_until = now + 3000
		logout_btn.text = "Chắc chắn?"
		get_tree().create_timer(3.0).timeout.connect(func():
			if is_instance_valid(logout_btn) and Time.get_ticks_msec() >= _logout_confirm_until:
				logout_btn.text = "Đăng xuất")
		return
	Net.close()
	Net.disconnected.emit("Đã đăng xuất")
