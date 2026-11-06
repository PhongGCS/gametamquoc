extends Control
## Màn hình đăng nhập / tạo nhân vật.

const CFG_PATH := "user://login.cfg"
const WebInputs := preload("res://scripts/web_inputs.gd")
const CLASSES := [
	["chien", "Mãnh Tướng", "Cận chiến, máu thủ cao, đánh lan"],
	["muu", "Quân Sư", "Phép thuật đánh xa, đánh vùng, hồi máu"],
	["cung", "Thần Xạ", "Bắn xa, chí mạng cao, sát thương lớn"],
]

var url_edit: LineEdit
var name_edit: LineEdit
var pass_edit: LineEdit
var status: Label
var go_btn: Button
var cls_btns: Dictionary = {}
var gender_btns: Dictionary = {}
var cls := "chien"
var gender := "nam"
var _t := 0.0
var compact := false  # có logo → khung đăng nhập gọn


func _ready() -> void:
	theme = G.theme
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var cfg := ConfigFile.new()
	cfg.load(CFG_PATH)

	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	# logo (art/ui/ui_logo.png, cắt theo vùng có hình) ở trên khung đăng nhập; có logo thì khung gọn lại cho vừa 720 px
	var logo_tex := UI.ui_tex("ui_logo")
	compact = logo_tex != null
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", -6)
	center.add_child(col)
	if compact:
		var at := AtlasTexture.new()
		at.atlas = logo_tex
		at.region = Rect2(28, 6, 718, 294)
		var logo := TextureRect.new()
		logo.texture = at
		logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		logo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		logo.custom_minimum_size = Vector2(520, 196)
		logo.mouse_filter = Control.MOUSE_FILTER_IGNORE
		col.add_child(logo)
	var panel := PanelContainer.new()
	panel.custom_minimum_size = Vector2(620, 0)
	col.add_child(panel)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6 if compact else 12)
	panel.add_child(v)

	var title := Label.new()
	title.text = "ANH HÙNG TAM QUỐC"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size", 40)
	title.add_theme_color_override("font_color", G.C_GOLD)
	title.add_theme_font_override("font", G.title_font)
	title.add_theme_color_override("font_outline_color", Pal.CHIEN[0])
	title.add_theme_constant_override("outline_size", 8)
	if not compact:
		v.add_child(title)
	var sub := Label.new()
	sub.text = "Năm 184 — Loạn Khăn Vàng, Trác Quận"
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sub.add_theme_color_override("font_color", G.C_DIM)
	if not compact:
		v.add_child(sub)

	url_edit = _field(v, "Máy chủ", str(cfg.get_value("login", "url", Net.default_url())))
	name_edit = _field(v, "Tên nhân vật", str(cfg.get_value("login", "name", "")))
	pass_edit = _field(v, "Mật khẩu", "")
	pass_edit.secret = true
	cls = str(cfg.get_value("login", "cls", "chien"))

	var cl := Label.new()
	cl.text = "Chọn hệ (chỉ dùng khi tạo nhân vật mới):"
	cl.add_theme_color_override("font_color", G.C_DIM)
	v.add_child(cl)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 10)
	v.add_child(h)
	for c in CLASSES:
		var b := Button.new()
		b.toggle_mode = true
		b.text = "%s\n%s" % [c[1], c[2]]
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		b.custom_minimum_size = Vector2(190, 70 if compact else 96)
		b.add_theme_font_size_override("font_size", 15 if compact else 17)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.pressed.connect(_pick.bind(c[0]))
		h.add_child(b)
		cls_btns[c[0]] = b
	_pick(cls)
	var gh := HBoxContainer.new()
	gh.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(gh)
	var gl := Label.new()
	gl.text = "Giới tính:"
	gh.add_child(gl)
	for g in [["nam", "Nam"], ["nu", "Nữ"]]:
		var gb := Button.new()
		gb.toggle_mode = true
		gb.text = g[1]
		gb.custom_minimum_size = Vector2(130, 44 if compact else 52)
		gb.pressed.connect(_pick_gender.bind(g[0]))
		gh.add_child(gb)
		gender_btns[g[0]] = gb
	gender = str(cfg.get_value("login", "gender", "nam"))
	_pick_gender(gender)

	go_btn = Button.new()
	go_btn.text = "VÀO GAME"
	go_btn.custom_minimum_size = Vector2(0, 52 if compact else 64)
	go_btn.add_theme_font_size_override("font_size", 26)
	go_btn.pressed.connect(_go)
	v.add_child(go_btn)
	status = Label.new()
	status.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	status.add_theme_color_override("font_color", G.C_RED)
	v.add_child(status)
	pass_edit.text_submitted.connect(func(_s): _go())
	if WebInputs.wanted():  # điện thoại (web): ô nhập HTML thật để chạm là bật bàn phím
		var wi = WebInputs.new()
		add_child(wi)
		wi.add(url_edit)
		wi.add(name_edit)
		wi.add(pass_edit, true)
		wi.submitted.connect(_go)
	var ver := Label.new()
	ver.text = "Phiên bản " + G.client_ver() + ("  ·  máy chủ " + G.server_ver if G.server_ver != "" else "")
	ver.add_theme_font_size_override("font_size", 14)
	ver.add_theme_color_override("font_color", Color(1, 1, 1, 0.55))
	ver.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	ver.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	ver.grow_vertical = Control.GROW_DIRECTION_BEGIN
	ver.offset_right = -12
	ver.offset_bottom = -8
	ver.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(ver)


func _field(parent: Control, label: String, value: String) -> LineEdit:
	var h := HBoxContainer.new()
	parent.add_child(h)
	var l := Label.new()
	l.text = label
	l.custom_minimum_size = Vector2(150, 0)
	h.add_child(l)
	var e := LineEdit.new()
	e.text = value
	e.custom_minimum_size = Vector2(0, 42 if compact else 48)
	e.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(e)
	# Web: khi ô <input> HTML phủ trên nhận focus thì canvas mất focus → Godot ẩn con trỏ.
	# Ép hiện con trỏ ở ô đang chọn, không nhấp nháy.
	e.focus_entered.connect(func():
		e.caret_force_displayed = true
		e.caret_column = e.text.length())
	e.focus_exited.connect(func(): e.caret_force_displayed = false)
	return e


func _pick(c: String) -> void:
	cls = c
	for k in cls_btns:
		cls_btns[k].button_pressed = (k == c)


func _pick_gender(g: String) -> void:
	gender = g
	for k in gender_btns:
		gender_btns[k].button_pressed = (k == g)


func set_status(msg: String) -> void:
	if status:
		status.text = msg


func set_busy(b: bool) -> void:
	if go_btn:
		go_btn.disabled = b
		go_btn.text = "Đang kết nối..." if b else "VÀO GAME"


## Cùng luật với server (world.rs login): tên 2–16 ký tự chữ / số / "_", mật khẩu 6–64 ký tự.
const NAME_MIN := 2
const NAME_MAX := 16
const PASS_MIN := 6
const PASS_MAX := 64
const NAME_MSG := "Tên phải dài 2–16 ký tự, chỉ gồm chữ, số và dấu _"
const PASS_MSG := "Mật khẩu phải dài 6–64 ký tự"


## "" nếu hợp lệ, không thì câu báo lỗi (giống hệt câu server trả về).
static func check_name(n: String) -> String:
	if n.length() < NAME_MIN or n.length() > NAME_MAX:
		return NAME_MSG
	for i in n.length():
		var c := n[i]
		var letter := c.to_lower() != c.to_upper()  # chữ cái có hoa/thường (kể cả tiếng Việt có dấu)
		var digit := c >= "0" and c <= "9"
		if not (letter or digit or c == "_"):
			return NAME_MSG
	return ""


static func check_pass(p: String) -> String:
	if p.length() < PASS_MIN or p.length() > PASS_MAX:
		return PASS_MSG
	return ""


func _go() -> void:
	var n := name_edit.text.strip_edges()
	var err := check_name(n)
	if err == "":
		err = check_pass(pass_edit.text)
	if err != "":
		set_status(err)
		Snd.ui("error")
		return
	var cfg := ConfigFile.new()
	cfg.set_value("login", "url", url_edit.text.strip_edges())
	cfg.set_value("login", "name", n)
	cfg.set_value("login", "cls", cls)
	cfg.set_value("login", "gender", gender)
	cfg.save(CFG_PATH)
	set_status("")
	set_busy(true)
	Snd.unlock()
	Net.connect_to(url_edit.text)
	Net.send("login", {"name": n, "pass": pass_edit.text, "cls": cls, "gender": gender})


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	# Nền: trời hoàng hôn + núi + cờ vàng phấp phới
	var s := size
	var steps := 24
	for i in steps:
		var c := Pal.UI_PANEL_SOLID.lerp(Pal.FX_FIRE[1], float(i) / steps * 0.8)
		draw_rect(Rect2(0, s.y * i / steps, s.x, s.y / steps + 1), c)
	var pts := PackedVector2Array([Vector2(0, s.y)])
	for i in 13:
		var x := s.x * i / 12.0
		pts.append(Vector2(x, s.y * (0.62 + 0.1 * sin(i * 1.7) + 0.05 * cos(i * 3.1))))
	pts.append(Vector2(s.x, s.y))
	draw_colored_polygon(pts, Pal.OUTLINE)
	for k in 5:
		var bx := 80.0 + k * s.x / 5.0
		var by := s.y * 0.7
		draw_line(Vector2(bx, by), Vector2(bx, by - 120), Pal.UI_WOOD, 4)
		var flag := PackedVector2Array()
		for j in 7:
			flag.append(Vector2(bx + j * 10, by - 120 + sin(_t * 4 + j * 0.8 + k) * 4))
		for j in range(6, -1, -1):
			flag.append(Vector2(bx + j * 10, by - 80 + sin(_t * 4 + j * 0.8 + k) * 4))
		draw_colored_polygon(flag, Pal.KHAN_VANG[0])
