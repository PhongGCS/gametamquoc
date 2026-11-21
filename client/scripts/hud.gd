extends CanvasLayer
## HUD điện thoại: khung nhân vật, mục tiêu, bản đồ nhỏ, menu, joystick, cụm kỹ năng, bình thuốc,
## cưỡi ngựa, theo dõi nhiệm vụ, toast, chat, hồi sinh và quản lý cửa sổ.

const Joystick := preload("res://scripts/joystick.gd")
const TouchButton := preload("res://scripts/touch_button.gd")
const InventoryPanel := preload("res://scripts/ui/inventory_panel.gd")
const NpcPanel := preload("res://scripts/ui/npc_panel.gd")
const SkillPanel := preload("res://scripts/ui/skill_panel.gd")
const QuestPanel := preload("res://scripts/ui/quest_panel.gd")
const StoryPanel := preload("res://scripts/ui/story_panel.gd")
const CodexPanel := preload("res://scripts/ui/codex_panel.gd")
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
var more_box: PanelContainer  # bảng Menu: mọi chức năng (Túi đồ, Kỹ năng, N.vụ, Bang, Chợ, Chat, Bản đồ, Kênh, Nhạc, Đăng xuất)
var more_btn: Button  # nút "☰ Menu" duy nhất thường trực
var talk_btn: Control  # NpcCard: thẻ NPC gần nhất + nút TƯƠNG TÁC
var _talk_npc := ""
var tracker: Control  # QuestCard: thẻ "Nhiệm vụ hiện tại" (gập được)
var toasts: VBoxContainer
var ticker: RichTextLabel
var chat_btn: Button
var scene_btn: Button  # "Rời cảnh" khi đang trong bản sao cảnh Sử Ký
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
	# Bảng Menu (mở/đóng bằng nút ☰): ô icon 3 cột + hàng Nhạc nền / Đăng xuất — gom mọi chức năng
	more_box = PanelContainer.new()
	var msb := StyleBoxFlat.new()
	msb.bg_color = Color(Pal.UI_PANEL_SOLID, 0.94)
	msb.border_color = Pal.UI_GOLD
	msb.set_border_width_all(2)
	msb.set_corner_radius_all(14)
	msb.set_content_margin_all(10)
	msb.shadow_color = Color(0, 0, 0, 0.45)
	msb.shadow_size = 10
	more_box.add_theme_stylebox_override("panel", msb)
	more_box.visible = false
	var mv := UI.vbox(6)
	more_box.add_child(mv)
	var mg := GridContainer.new()
	mg.columns = 3
	mg.add_theme_constant_override("h_separation", 6)
	mg.add_theme_constant_override("v_separation", 6)
	mv.add_child(mg)
	for m in [["Túi đồ", "inventory", "ic_bag"], ["Kỹ năng", "skills", "ic_skill"], ["Nhiệm vụ", "quests", "ic_quest"],
			["Bang hội", "guild", "ic_guild"], ["Chợ", "market", "ic_market"], ["Chat", "chat", "ic_chat"],
			["Bản đồ", "worldmap", "ic_map"], ["Cài đặt", "channels", "ic_gear"], ["Sử Ký", "codex", "ic_quest"]]:
		var b := _tile(m[0], m[2], _more.bind(open_panel.bind(m[1])))
		mg.add_child(b)
		if m[1] == "chat":
			chat_btn = b
		elif m[1] == "worldmap":
			map_btn = b
	music_btn = _row_btn("Nhạc nền", "ic_music", _toggle_music)
	mv.add_child(music_btn)
	_music_label()
	logout_btn = _row_btn("Đăng xuất", "ic_logout", _logout)
	mv.add_child(logout_btn)

	G.quest_story.connect(_on_quest_story)
	tracker = QuestCard.new()
	tracker.open_quests = open_panel.bind("quests")
	root.add_child(tracker)

	ch_btn = UI.btn("Kênh 1", open_panel.bind("channels"), 110, 40)  # giữ cho _update_channel_label; kênh nằm ở header bản đồ nhỏ
	ch_btn.visible = false
	root.add_child(ch_btn)
	G.channels_changed.connect(_update_channel_label)
	G.map_changed.connect(_on_map_changed)
	more_btn = UI.btn("☰ Menu", func(): more_box.visible = not more_box.visible, 96, 48)
	more_btn.add_theme_font_size_override("font_size", 18)
	root.add_child(more_btn)
	menu = GridContainer.new()  # còn giữ biến cho mã cũ, không dùng
	root.add_child(more_box)
	talk_btn = NpcCard.new()
	talk_btn.talk = _talk
	talk_btn.visible = false
	root.add_child(talk_btn)
	pm_btn = UI.btn("Nhắn riêng", _pm_target, 120, 40)
	pm_btn.add_theme_font_size_override("font_size", 15)
	pm_btn.visible = false
	root.add_child(pm_btn)
	scene_btn = UI.btn("Rời cảnh", func(): Net.send("scene_leave", {}), 300, 44)
	scene_btn.add_theme_font_size_override("font_size", 15)
	scene_btn.visible = false
	root.add_child(scene_btn)
	G.scene_changed.connect(_on_scene)

	ping_label = UI.label("", 13, Pal.UI_TEXT_DIM)
	ping_label.autowrap_mode = TextServer.AUTOWRAP_OFF
	ping_label.add_theme_color_override("font_color", Pal.UI_TEXT)
	ping_label.add_theme_color_override("font_outline_color", Pal.OUTLINE)
	ping_label.add_theme_constant_override("outline_size", 4)
	ping_label.visible = false  # ping/FPS vẽ trong header bản đồ nhỏ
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
	auto_btn.font_size = 14
	auto_btn.sub_size = 13
	auto_btn.caption = true
	auto_btn.sub_below = true
	auto_btn.icon = UI.ui_tex("ic_auto")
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
	hp_btn.icon = SpriteSheets.icon("binh_hp")
	mp_btn.icon = SpriteSheets.icon("binh_mp")
	for b in [hp_btn, mp_btn]:
		b.font_size = 14
		b.sub_size = 18
		b.sub_color = Pal.UI_TEXT
		b.caption = true
		b.text = ""
	ride_btn = _small_btn("Cưỡi", Pal.UI_GOLD, func(): Net.send("ride"))
	pk_btn = _small_btn("PK", Pal.UI_TEXT_DIM, _toggle_pk)
	ride_btn.font_size = 14
	pk_btn.font_size = 14
	pk_btn.sub_size = 13
	ride_btn.caption = true
	pk_btn.caption = true
	pk_btn.sub_below = true
	ride_btn.icon = UI.ui_tex("ic_ride")
	pk_btn.icon = UI.ui_tex("ic_pk")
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


## Ô chức năng trong Menu: icon trên, chữ dưới.
func _tile(t: String, ic: String, cb: Callable) -> Button:
	var b := UI.btn(t, cb, 78, 80)
	b.icon = UI.ui_tex(ic)
	b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	b.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
	b.expand_icon = true
	b.add_theme_constant_override("icon_max_width", 42)
	b.add_theme_font_size_override("font_size", 15)
	return b


## Hàng ngang trong Menu (Nhạc nền / Đăng xuất): icon trái, chữ trái.
func _row_btn(t: String, ic: String, cb: Callable) -> Button:
	var b := UI.btn(t, cb, 0, 42)
	b.icon = UI.ui_tex(ic)
	b.expand_icon = true
	b.add_theme_constant_override("icon_max_width", 26)
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.add_theme_font_size_override("font_size", 16)
	return b


## Nút chạm (TouchButton) bỏ qua chạm rơi vào Menu đang mở (Menu nằm đè lên cụm kỹ năng).
## Chạm rơi vào menu "Thêm" hoặc khung đang mở (túi đồ…) → nút tròn HUD bên dưới (Đánh, kỹ năng…) KHÔNG nhận,
## nếu không bấm nút trong khung sẽ đánh luôn ("Không có mục tiêu trong tầm").
func blocks_touch(screen_pos: Vector2) -> bool:
	if more_box != null and more_box.visible and more_box.get_global_rect().has_point(screen_pos):
		return true
	return current_panel != null and is_instance_valid(current_panel) and current_panel.is_visible_in_tree() \
		and current_panel.get_global_rect().has_point(screen_pos)


## Nút trong menu "Thêm": làm xong thì đóng menu.
func _more(cb: Callable) -> void:
	more_box.visible = false
	cb.call()


func _toggle_music() -> void:
	Snd.unlock()
	Snd.set_music(not Snd.music_on, Snd.music_vol if Snd.music_vol > 0.05 else 0.7)
	_music_label()


func _music_label() -> void:
	music_btn.text = "Nhạc nền: Bật" if Snd.music_on and Snd.music_vol > 0.001 else "Nhạc nền: Tắt"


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
	if pos.y <= Minimap.HEAD_H:  # header (tên bản đồ · kênh) → Kênh & cài đặt
		open_panel("channels")
		minimap.accept_event()
		return
	if pos.y >= minimap.size.y - Minimap.FOOT_H:  # "Chạm để mở bản đồ" → bản đồ thế giới
		open_panel("worldmap")
		minimap.accept_event()
		return
	var mo: Vector2 = minimap.map_origin()
	pos -= mo
	var w := float(G.map.get("w", 4800))
	var h := float(G.map.get("h", 3600))
	var sc: float = min(minimap.size.x / w, minimap.size.y / h)
	sc = minimap.map_scale()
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


## Bố cục điện thoại ngang (viewport logic 1280×720 trở lên, stretch expand; 1 px logic ≈ 0,55 dp trên máy 19,5:9).
## Trái: khung nhân vật · thẻ nhiệm vụ · thẻ NPC gần (TƯƠNG TÁC) · joystick.
## Phải trên: ☰ Menu + bản đồ nhỏ (header tên · kênh · Online, footer FPS · chạm mở bản đồ); Menu mở ngay dưới bản đồ.
## Phải dưới: Đánh to nhất ở góc, 4 kỹ năng trên cung 180°→270°, 2 bình thuốc bên trái cung,
## hàng AUTO · PK · Cưỡi sát đáy bên trái cụm (nhỏ hơn kỹ năng).
const FRAME_K := 1.0
const FRAME_SIZE := Vector2(372, 112)
const UTIL := 76.0
const POT := 78.0
const SKILL := 100.0
const ATK := 140.0
const ARC_R := 196.0


func _layout() -> void:
	var vs := root.size
	if vs.x <= 0:
		vs = root.get_viewport_rect().size
	player_frame.position = Vector2(10, 10)
	player_frame.size = FRAME_SIZE
	player_frame.scale = Vector2.ONE
	tracker.position = Vector2(12, 10 + FRAME_SIZE.y + 10)
	tracker.size = Vector2(270, tracker.call("want_h"))
	talk_btn.size = Vector2(270, 122)
	talk_btn.position = Vector2(12, tracker.position.y + (tracker.size.y + 10 if tracker.visible else 0))
	target_frame.size = Vector2(320, 84 if UI.ui_tex("ui_panel_dark") != null else 64)
	target_frame.position = Vector2((vs.x - 320) / 2, 10)
	pm_btn.size = Vector2(120, 40)
	pm_btn.position = Vector2((vs.x - 120) / 2, target_frame.position.y + target_frame.size.y + 6)
	scene_btn.size = Vector2(300, 44)
	scene_btn.position = Vector2((vs.x - 300) / 2, pm_btn.position.y + 46)
	minimap.size = Vector2(230, 176)
	minimap.position = Vector2(vs.x - 240, 10)
	more_btn.size = Vector2(96, 48)
	more_btn.position = Vector2(minimap.position.x - 106, 10)
	var mbs := more_box.get_combined_minimum_size()
	more_box.size = Vector2(maxf(mbs.x, 240), mbs.y)
	more_box.position = Vector2(vs.x - more_box.size.x - 10, minimap.position.y + minimap.size.y + 8)
	toasts.position = Vector2(vs.x / 2 - 260, 84)
	toasts.size = Vector2(520, 10)
	joystick.size = Vector2(min(400.0, vs.x * 0.3), 300)
	joystick.position = Vector2(0, vs.y - 300)
	var c := Vector2(vs.x - 96, vs.y - 96)
	atk_btn.size = Vector2(ATK, ATK)
	atk_btn.position = c - atk_btn.size / 2
	# 4 kỹ năng trên cung 180°→270° quanh Đánh (dây cung ≈ 101 ≥ 100: không chạm nhau)
	for i in skill_btns.size():
		var b: Control = skill_btns[i][0]
		b.size = Vector2(SKILL, SKILL)
		var ang := deg_to_rad(180.0 + 30.0 * i)
		var bp := c + Vector2.from_angle(ang) * ARC_R - b.size / 2
		bp.x = clampf(bp.x, 4.0, vs.x - b.size.x - 4.0)
		bp.y = clampf(bp.y, 4.0, vs.y - b.size.y - 4.0)
		b.position = bp
	# bình thuốc: bên trái cung kỹ năng, Máu thấp hơn (gần ngón cái)
	hp_btn.size = Vector2(POT, POT)
	mp_btn.size = Vector2(POT, POT)
	hp_btn.position = c + Vector2(-288, -82) - hp_btn.size / 2
	mp_btn.position = c + Vector2(-236, -178) - mp_btn.size / 2
	# hàng AUTO · PK · Cưỡi sát đáy, bên trái cụm kỹ năng
	var uy := vs.y - UTIL - 22
	ride_btn.size = Vector2(UTIL, UTIL)
	pk_btn.size = Vector2(UTIL, UTIL)
	auto_btn.size = Vector2(UTIL, UTIL)
	ride_btn.position = Vector2(c.x - ARC_R - SKILL / 2 - UTIL - 16, uy)
	pk_btn.position = ride_btn.position - Vector2(UTIL + 12, 0)
	auto_btn.position = pk_btn.position - Vector2(UTIL + 12, 0)
	pk_safe_lbl.size = Vector2(120, 20)
	pk_safe_lbl.position = Vector2(pk_btn.position.x + UTIL / 2 - 60, uy - 24)
	# chat cuộn: giữa joystick và hàng AUTO
	var tx0 := joystick.size.x + 10
	var tw := clampf(auto_btn.position.x - 14 - tx0, 200, 460)
	ticker.size = Vector2(tw, 70)
	ticker.position = Vector2(tx0, vs.y - 80)
	respawn_box.position = (vs - Vector2(460, 200)) / 2
	respawn_box.size = Vector2(460, 200)
	root.move_child(more_box, -1)
	if panel_layer:
		root.move_child(panel_layer, -1)
	if toasts:
		root.move_child(toasts, -1)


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
	_update_talk_btn()
	var th: float = tracker.call("want_h")
	if not is_equal_approx(tracker.size.y, th) or not is_equal_approx(talk_btn.position.y, tracker.position.y + (th + 10 if tracker.visible else 0)):
		_layout()
	tracker.queue_redraw()
	_update_pm_btn()
	target_frame.queue_redraw()
	minimap.queue_redraw()


func _talk() -> void:
	if G.world and _talk_npc != "":
		G.world.go_to_npc(_talk_npc)


## Nút "Nói chuyện" khi đứng gần NPC (bán kính 220), ẩn khi đang mở cửa sổ.
func _update_talk_btn() -> void:
	var best := ""
	var bd := 220.0
	if G.world and current_panel == null and not G.me.get("dead", false):
		var mp: Vector2 = G.world.my_pos()
		for n in G.npcs_here():
			var d := mp.distance_to(Vector2(float(n.get("x", 0)), float(n.get("y", 0))))
			if d < bd:
				bd = d
				best = str(n.get("id", ""))
	if best != _talk_npc:
		_talk_npc = best
		talk_btn.npc = best
		talk_btn.queue_redraw()
	talk_btn.visible = _talk_npc != ""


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
	tracker.visible = G.active_quests().size() > 0
	tracker.queue_redraw()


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


func _on_scene() -> void:
	scene_btn.visible = not G.scene.is_empty()
	if scene_btn.visible:
		scene_btn.text = "Cảnh: %s  ·  Rời cảnh" % str(G.scene.get("name", ""))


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
		if more_btn:  # tin riêng chưa đọc: hiện cả trên nút "Thêm" vì Chat nằm trong menu gập
			more_btn.text = "☰ Menu" if G.pm_unread <= 0 else "☰ Menu •%d" % G.pm_unread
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
		"story", "choose":
			p = StoryPanel.new()
			p.mode = what
			p.data = arg if arg is Dictionary else {"quest": str(arg)}
		"codex":
			p = CodexPanel.new()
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


## Trả nhiệm vụ Sử Ký (có năm hoặc có `lines`) → hộp thoại nhiều người; nhiệm vụ cũ vẫn chỉ hiện bong bóng.
func _on_quest_story(d: Dictionary) -> void:
	var l = d.get("lines", [])
	if (l is Array and not l.is_empty()) or int(G.quest_def(str(d.get("quest", ""))).get("year", 0)) > 0:
		open_panel("story", d)


func close_panel() -> void:
	if current_panel and is_instance_valid(current_panel):
		current_panel.close()
	current_panel = null


# ================================================================== widget vẽ tay

class PlayerFrame extends Control:
	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP

	func _bar(r: Rect2, frac: float, col: Color, txt: String, fs := 13) -> void:
		draw_rect(r.grow(2), Pal.OUTLINE)
		draw_rect(r, Pal.UI_PANEL_SOLID)
		draw_rect(Rect2(r.position, Vector2(r.size.x * clamp(frac, 0.0, 1.0), r.size.y)), col)
		draw_rect(Rect2(r.position, Vector2(r.size.x * clamp(frac, 0.0, 1.0), r.size.y * 0.35)), Color(Pal.hi(col), 0.5))
		if txt != "":
			draw_string_outline(G.font, Vector2(r.position.x, r.end.y - 2), txt, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, fs, 3, Pal.OUTLINE)
			draw_string(G.font, Vector2(r.position.x, r.end.y - 2), txt, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, fs, Pal.UI_TEXT)

	## Khung gọn 340×112: chân dung tròn 92 + vòng cấp · tên + ⚔ lực chiến · thanh HP / MP có nhãn
	## · dòng phụ vàng (đồng xu) / EXP / điểm KN. Chạm → Túi đồ (chi tiết nhân vật).
	func _draw() -> void:
		var me := G.me
		var cls := str(me.get("cls", "chien"))
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(Pal.UI_PANEL_SOLID, 0.78)
		sb.border_color = Pal.UI_GOLD
		sb.set_border_width_all(2)
		sb.set_corner_radius_all(14)
		draw_style_box(sb, Rect2(Vector2(40, 6), size - Vector2(40, 12)))
		var ac := Vector2(54, 54)
		var avatar := UI.ui_tex("ui_avatar_" + cls)
		draw_circle(ac, 50, Pal.OUTLINE)
		draw_circle(ac, 47, Pal.UI_WOOD)
		if avatar != null:
			draw_texture_rect(avatar, Rect2(ac - Vector2(44, 44), Vector2(88, 88)), false)
		else:
			draw_circle(ac, 44, Pal.cls_colors(cls)[0])
		draw_arc(ac, 47, 0, TAU, 48, Pal.UI_GOLD, 3)
		var lc := Vector2(84, 90)
		draw_circle(lc, 17, Pal.OUTLINE)
		draw_circle(lc, 15, Pal.UI_WOOD)
		draw_arc(lc, 15, 0, TAU, 24, Pal.UI_GOLD, 2)
		draw_string(G.font, lc + Vector2(-16, 6), str(int(me.get("lv", 1))), HORIZONTAL_ALIGNMENT_CENTER, 32, 17, Pal.UI_TITLE)
		var x := 112.0
		var bw := size.x - x - 14
		var nm := str(me.get("name", ""))
		draw_string_outline(G.font, Vector2(x, 32), nm, HORIZONTAL_ALIGNMENT_LEFT, bw - 90, 19, 4, Pal.OUTLINE)
		draw_string(G.font, Vector2(x, 32), nm, HORIZONTAL_ALIGNMENT_LEFT, bw - 90, 19, Pal.UI_TITLE)
		var lct := "⚔ LC %d" % int(me.get("power", 0))
		draw_string_outline(G.font, Vector2(x, 31), lct, HORIZONTAL_ALIGNMENT_RIGHT, bw, 14, 3, Pal.OUTLINE)
		draw_string(G.font, Vector2(x, 31), lct, HORIZONTAL_ALIGNMENT_RIGHT, bw, 14, Pal.UI_TITLE)
		var hp := float(me.get("hp", 0))
		var mhp: float = max(1.0, float(me.get("mhp", 1)))
		var mp := float(me.get("mp", 0))
		var mmp: float = max(1.0, float(me.get("mmp", 1)))
		var ex := float(me.get("exp", 0))
		var exn: float = max(1.0, float(me.get("exp_next", 1)))
		_lbar(Rect2(x, 40, bw, 20), hp / mhp, Pal.UI_HP, "HP", "%d / %d" % [int(hp), int(mhp)])
		_lbar(Rect2(x, 65, bw, 18), mp / mmp, Pal.UI_MP, "MP", "%d / %d" % [int(mp), int(mmp)])
		var coin := UI.ui_tex("ic_coin")
		var gx := x
		if coin != null:
			draw_texture_rect(coin, Rect2(x, 89, 16, 16), false)
			gx += 19
		var gt := "Vàng %d   EXP %.0f%%" % [int(me.get("gold", 0)), ex / exn * 100.0]
		draw_string_outline(G.font, Vector2(gx, 102), gt, HORIZONTAL_ALIGNMENT_LEFT, bw, 13, 3, Pal.OUTLINE)
		draw_string(G.font, Vector2(gx, 102), gt, HORIZONTAL_ALIGNMENT_LEFT, bw, 13, Pal.UI_TEXT)
		var sp := int(me.get("sp", 0))
		if sp > 0:
			draw_string_outline(G.font, Vector2(x, 102), "+%d điểm KN" % sp, HORIZONTAL_ALIGNMENT_RIGHT, bw, 13, 3, Pal.OUTLINE)
			draw_string(G.font, Vector2(x, 102), "+%d điểm KN" % sp, HORIZONTAL_ALIGNMENT_RIGHT, bw, 13, Pal.UI_GOOD)

	## Thanh có nhãn trái (HP / MP) + số ở giữa.
	func _lbar(r: Rect2, frac: float, col: Color, tag: String, txt: String) -> void:
		var rr := Rect2(r.position, r.size)
		var bg := StyleBoxFlat.new()
		bg.bg_color = Color(0, 0, 0, 0.55)
		bg.border_color = Color(Pal.UI_GOLD, 0.8)
		bg.set_border_width_all(1)
		bg.set_corner_radius_all(int(r.size.y / 2))
		draw_style_box(bg, rr)
		var fw := maxf(r.size.y, (r.size.x - 2) * clampf(frac, 0, 1))
		if frac > 0.0:
			var fl := StyleBoxFlat.new()
			fl.bg_color = col
			fl.set_corner_radius_all(int(r.size.y / 2) - 1)
			draw_style_box(fl, Rect2(r.position + Vector2(1, 1), Vector2(fw, r.size.y - 2)))
			var hl := StyleBoxFlat.new()
			hl.bg_color = Color(1, 1, 1, 0.18)
			hl.set_corner_radius_all(int(r.size.y / 4))
			draw_style_box(hl, Rect2(r.position + Vector2(4, 2), Vector2(maxf(0, fw - 6), r.size.y * 0.32)))
		var fs := int(r.size.y * 0.68)
		draw_string_outline(G.font, Vector2(r.position.x + 8, r.end.y - r.size.y * 0.24), tag, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 3, Pal.OUTLINE)
		draw_string(G.font, Vector2(r.position.x + 8, r.end.y - r.size.y * 0.24), tag, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Pal.UI_TEXT)
		draw_string_outline(G.font, Vector2(r.position.x, r.end.y - r.size.y * 0.24), txt, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, fs, 3, Pal.OUTLINE)
		draw_string(G.font, Vector2(r.position.x, r.end.y - r.size.y * 0.24), txt, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, fs, Pal.UI_TEXT)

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
	const HEAD_H := 28.0
	const FOOT_H := 22.0

	func map_scale() -> float:
		var w := float(G.map.get("w", 4800))
		var h := float(G.map.get("h", 3600))
		return min((size.x - 8) / w, (size.y - HEAD_H - FOOT_H) / h)

	## Góc trên-trái vùng bản đồ (căn giữa ngang giữa header và footer).
	func map_origin() -> Vector2:
		var w := float(G.map.get("w", 4800))
		return Vector2((size.x - w * map_scale()) / 2, HEAD_H)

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
		var sc := map_scale()
		var r := Rect2(Vector2.ZERO, Vector2(w, h) * sc)
		var bgsb := StyleBoxFlat.new()
		bgsb.bg_color = Color(Pal.UI_PANEL_SOLID, 0.85)
		bgsb.border_color = Pal.UI_GOLD
		bgsb.set_border_width_all(2)
		bgsb.set_corner_radius_all(12)
		draw_style_box(bgsb, Rect2(Vector2.ZERO, size))
		_header(size.x)
		draw_set_transform(map_origin())
		draw_rect(r.grow(2), Pal.UI_WOOD)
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
		# bãi quái (spawn zone): vùng đỏ mờ theo bán kính bãi, quái quá cấp mình 5+ thì đậm hơn; boss = chấm tròn viền vàng
		var my_lv := int(G.me.get("lv", 1))
		for cp in m.get("camps", []):
			if not (cp is Dictionary):
				continue
			var cc := Vector2(float(cp.get("x", 0)), float(cp.get("y", 0))) * sc
			var md := G.monster_def(str(cp.get("mon", "")))
			if float(cp.get("r", 0)) <= 0.0 or md.get("boss", false):
				draw_circle(cc, 4.5, Pal.OUTLINE)
				draw_circle(cc, 3.5, Pal.FX_FIRE[1])
				continue
			var hard: bool = int(md.get("lv", 1)) >= my_lv + 5
			var cr := maxf(4.0, float(cp.get("r", 0)) * sc)
			draw_circle(cc, cr, Color(Pal.UI_HP, 0.32 if hard else 0.18))
			draw_arc(cc, cr, 0, TAU, 20, Color(Pal.UI_HP, 0.55), 1.0)
		for n in G.npcs_here():
			draw_circle(Vector2(float(n.get("x", 0)), float(n.get("y", 0))) * sc, 1.5, Pal.UI_TITLE)
		# đích nhiệm vụ Sử Ký (reach / defend / escort) trên bản đồ này: vòng vàng nhấp nháy
		for a in G.active_quests():
			if not (a is Dictionary) or a.get("done", false):
				continue
			var sg := G.sk_goal(str(a.get("id", "")))
			if sg.is_empty() or str(sg.map) != G.map_id():
				continue
			var gc: Vector2 = sg.pos * sc
			draw_circle(gc, 5.0, Color(Pal.UI_TITLE, 0.35 + 0.35 * pulse))
			draw_arc(gc, 5.0, 0, TAU, 14, Pal.UI_TITLE, 1.5)
		for qk in G.escorts:
			var es: Dictionary = G.escorts[qk]
			draw_circle(Vector2(float(es.get("x", 0)), float(es.get("y", 0))) * sc, 3.0, Pal.UI_GOOD)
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
		draw_set_transform(Vector2.ZERO)
		# footer: FPS (ping) | Chạm để mở bản đồ
		var fy := size.y - 7
		var fps := "FPS: %d" % int(Engine.get_frames_per_second())
		if Net.latency_ms >= 0:
			fps += " · %dms" % Net.latency_ms
		draw_string(G.font, Vector2(10, fy), fps, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Pal.UI_GOOD)
		draw_string(G.font, Vector2(0, fy), "Chạm để mở bản đồ", HORIZONTAL_ALIGNMENT_RIGHT, size.x - 10, 12, Pal.UI_TEXT_DIM)
		# bộ nhớ (đo thật trên điện thoại): góc dưới-trái khung bản đồ
		var mt := _mem_text()
		if mt != "":
			var my := size.y - FOOT_H - 5
			draw_string_outline(G.font, Vector2(10, my), mt, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, 3, Pal.OUTLINE)
			draw_string(G.font, Vector2(10, my), mt, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Pal.UI_PAPER)

	var _mem_t := -100000
	var _mem_txt := ""

	## "Ảnh N MB · WASM M MB", cập nhật mỗi giây. Ảnh = texture đang nằm trên GPU (ảnh giải nén RGBA); WASM = bộ nhớ
	## của bản web (chỉ tăng, không bao giờ co lại). Chưa tính file game .pck nằm sẵn trong RAM (~290 MB, cố định).
	## Điện thoại: tab trình duyệt vượt khoảng 1–1,5 GB tổng là bị giết.
	func _mem_text() -> String:
		var now := Time.get_ticks_msec()
		if now - _mem_t < 1000:
			return _mem_txt
		_mem_t = now
		var tex_mb := int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576)
		_mem_txt = "Ảnh %d MB" % tex_mb
		if OS.has_feature("web"):
			var heap = JavaScriptBridge.eval("(function () { try { return engine.rtenv.HEAPU8.length; } catch (e) { return 0; } })()", true)
			if (heap is int or heap is float) and heap > 0:
				_mem_txt += " · WASM %d MB" % int(heap / 1048576)
		return _mem_txt

	## Header: "Tên bản đồ · Kênh N" + chấm Online (chạm → Kênh & cài đặt).
	func _header(w: float) -> void:
		var ch := int(G.channels.get("cur", G.me.get("ch", 1)))
		var t := "%s · Kênh %d" % [str(G.map.get("name", "")), ch]
		draw_string_outline(G.font, Vector2(10, 21), t, HORIZONTAL_ALIGNMENT_LEFT, w - 92, 15, 3, Pal.OUTLINE)
		draw_string(G.font, Vector2(10, 21), t, HORIZONTAL_ALIGNMENT_LEFT, w - 92, 15, Pal.UI_TITLE)
		var on := Net.latency_ms >= 0 or G.my_id >= 0
		var pr := Rect2(w - 78, 6, 70, 19)
		var psb := StyleBoxFlat.new()
		psb.bg_color = Color(0, 0, 0, 0.45)
		psb.set_corner_radius_all(9)
		draw_style_box(psb, pr)
		draw_circle(pr.position + Vector2(11, 9.5), 4.5, Pal.UI_GOOD if on else Pal.UI_HP)
		draw_string(G.font, pr.position + Vector2(19, 14.5), "Online" if on else "Offline", HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Pal.UI_TEXT)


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


## Thẻ "Nhiệm vụ hiện tại": tiêu đề (dấu !) + mũi tên gập · tên nhiệm vụ · thanh tiến độ "2 / 5" · gợi ý chạm.
## Chạm mũi tên → gập/mở; chạm chỗ khác → bảng Nhiệm vụ.
class QuestCard extends Control:
	var open_quests: Callable
	var collapsed := false

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP

	func want_h() -> float:
		return 40.0 if collapsed else 112.0

	func _quest() -> Dictionary:
		var best := {}
		for a in G.active_quests():
			if a is Dictionary:
				if best.is_empty() or (a.get("done", false) and not best.get("done", false)):
					best = a
		return best

	func _gui_input(event: InputEvent) -> void:
		if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			if event.position.x >= size.x - 44 and event.position.y <= 40:
				collapsed = not collapsed
				queue_redraw()
			elif open_quests.is_valid():
				open_quests.call()
			accept_event()

	func _draw() -> void:
		var qs := G.active_quests()
		if qs.is_empty():
			return
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(Pal.UI_PANEL_SOLID, 0.78)
		sb.border_color = Pal.UI_GOLD
		sb.set_border_width_all(2)
		sb.set_corner_radius_all(12)
		draw_style_box(sb, Rect2(Vector2.ZERO, size))
		var ic := UI.ui_tex("ic_alert")
		if ic != null:
			draw_texture_rect(ic, Rect2(8, 8, 24, 24), false)
		var hd := "Nhiệm vụ hiện tại" + ("  (%d)" % qs.size() if qs.size() > 1 else "")
		draw_string_outline(G.font, Vector2(38, 26), hd, HORIZONTAL_ALIGNMENT_LEFT, size.x - 80, 16, 3, Pal.OUTLINE)
		draw_string(G.font, Vector2(38, 26), hd, HORIZONTAL_ALIGNMENT_LEFT, size.x - 80, 16, Pal.UI_TITLE)
		draw_string(G.font, Vector2(size.x - 34, 26), "▸" if collapsed else "▾", HORIZONTAL_ALIGNMENT_CENTER, 24, 18, Pal.UI_GOLD)
		if collapsed:
			return
		var a := _quest()
		var q := G.quest_def(a.get("id", ""))
		var done: bool = a.get("done", false) == true
		var nm := str(q.get("name", ""))
		draw_string_outline(G.font, Vector2(12, 54), nm, HORIZONTAL_ALIGNMENT_LEFT, size.x - 24, 16, 3, Pal.OUTLINE)
		draw_string(G.font, Vector2(12, 54), nm, HORIZONTAL_ALIGNMENT_LEFT, size.x - 24, 16, Pal.UI_GOOD if done else Pal.UI_TEXT)
		var cnt := maxi(1, int(q.get("count", 1)))
		var prog := cnt if done else int(a.get("prog", 0))
		if str(q.get("kind", "")) == "collect" and not done:
			prog = G.count_item(str(q.get("target", "")))
		var pt := "Trả nhiệm vụ" if done else ("%d / %d" % [mini(prog, cnt), cnt])
		var br := Rect2(12, 63, size.x - 24, 16)
		draw_rect(br, Color(0, 0, 0, 0.55))
		draw_rect(Rect2(br.position, Vector2(br.size.x * clampf(float(prog) / cnt, 0, 1), br.size.y)), Pal.UI_GOOD if done else Pal.UI_TITLE.darkened(0.1))
		draw_rect(br, Color(Pal.UI_GOLD, 0.7), false, 1)
		draw_string_outline(G.font, Vector2(br.position.x, br.end.y - 3), pt, HORIZONTAL_ALIGNMENT_CENTER, br.size.x, 13, 3, Pal.OUTLINE)
		draw_string(G.font, Vector2(br.position.x, br.end.y - 3), pt, HORIZONTAL_ALIGNMENT_CENTER, br.size.x, 13, Pal.UI_TEXT)
		draw_string(G.font, Vector2(12, 100), "Chạm để xem chi tiết", HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Pal.UI_TEXT_DIM)


## Thẻ NPC gần nhất: chân dung · tên · nhãn chức năng · lời gợi ý · nút TƯƠNG TÁC (đi tới / mở NPC).
class NpcCard extends Control:
	var npc := ""
	var talk: Callable
	var _btn := Rect2()

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP

	func _gui_input(event: InputEvent) -> void:
		if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			if talk.is_valid():
				talk.call()
			accept_event()

	func _draw() -> void:
		if npc == "":
			return
		var d := G.npc_def(npc)
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(Pal.UI_PANEL_SOLID, 0.82)
		sb.border_color = Pal.UI_GOLD
		sb.set_border_width_all(2)
		sb.set_corner_radius_all(12)
		draw_style_box(sb, Rect2(Vector2.ZERO, size))
		# chân dung: khung đầu-vai lấy từ khung hình đứng đầu tiên của sheet NPC
		var pr := Rect2(8, 8, 64, 64)
		draw_rect(pr, Color(0, 0, 0, 0.35))
		var spr := str(d.get("sprite", npc))
		var tex := SpriteSheets.tex("npc_" + spr + "_down") if not spr.begins_with("prop:") else null
		if tex == null:
			tex = SpriteSheets.tex("npc_" + npc + "_down")
		if tex != null:
			SpriteSheets.draw_cell(self, tex, pr, Rect2(28, 18, 68, 68))
		draw_rect(pr, Color(Pal.UI_GOLD, 0.8), false, 1.5)
		var nm := str(d.get("name", npc))
		draw_string_outline(G.font, Vector2(80, 28), nm, HORIZONTAL_ALIGNMENT_LEFT, size.x - 170, 18, 4, Pal.OUTLINE)
		draw_string(G.font, Vector2(80, 28), nm, HORIZONTAL_ALIGNMENT_LEFT, size.x - 170, 18, Pal.UI_TEXT)
		var tag := str(d.get("title", ""))
		var hint := "Bấm để trò chuyện"
		if G.turnin_quests(npc).size() > 0:
			tag = "Nhiệm vụ"
			hint = "Trả nhiệm vụ!"
		elif G.available_quests(npc).size() > 0:
			tag = "Nhiệm vụ"
			hint = "Tham gia nhiệm vụ mới!"
		if tag != "":
			var tw := G.font.get_string_size(tag, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x + 16
			var trc := Rect2(size.x - tw - 8, 10, tw, 22)
			var tsb := StyleBoxFlat.new()
			tsb.bg_color = Color(Pal.UI_GOLD, 0.9)
			tsb.set_corner_radius_all(11)
			draw_style_box(tsb, trc)
			draw_string(G.font, Vector2(trc.position.x, trc.end.y - 6), tag, HORIZONTAL_ALIGNMENT_CENTER, tw, 13, Pal.OUTLINE)
		draw_string(G.font, Vector2(80, 56), hint, HORIZONTAL_ALIGNMENT_LEFT, size.x - 88, 14, Pal.UI_TEXT_DIM)
		# nút TƯƠNG TÁC
		_btn = Rect2(20, size.y - 46, size.x - 40, 38)
		var bsb := StyleBoxFlat.new()
		bsb.bg_color = Pal.FX_FIRE[1].darkened(0.15)
		bsb.border_color = Pal.UI_TITLE
		bsb.set_border_width_all(2)
		bsb.set_corner_radius_all(19)
		draw_style_box(bsb, _btn)
		var ic := UI.ui_tex("ic_chat")
		var lbl := "TƯƠNG TÁC"
		var lw := G.font.get_string_size(lbl, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x
		var x0 := _btn.get_center().x - (lw + 32) / 2
		if ic != null:
			draw_texture_rect(ic, Rect2(x0, _btn.position.y + 6, 26, 26), false)
		draw_string_outline(G.font, Vector2(x0 + 32, _btn.end.y - 12), lbl, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, 4, Pal.OUTLINE)
		draw_string(G.font, Vector2(x0 + 32, _btn.end.y - 12), lbl, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Pal.UI_PAPER)
