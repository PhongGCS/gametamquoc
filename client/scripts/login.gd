extends Control
## Màn hình đăng nhập tài khoản → màn chọn / tạo nhân vật (char_select.gd, server `chars`).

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
var remember_chk: CheckBox
var status: Label
var go_btn: Button
var center: CenterContainer
var chars_screen = null
var _t := 0.0
var compact := false  # có logo → khung đăng nhập gọn


func _ready() -> void:
	theme = G.theme
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var cfg := ConfigFile.new()
	cfg.load(CFG_PATH)

	center = CenterContainer.new()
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

	url_edit = _field(v, "Địa chỉ", str(cfg.get_value("login", "url", Net.default_url())))
	# người chơi chỉ thấy TÊN máy chủ; ô địa chỉ ws:// thô ẩn đi, bấm "Đổi" mới hiện (thử máy khác)
	var url_row := url_edit.get_parent() as Control
	url_row.visible = false
	var sh := HBoxContainer.new()
	v.add_child(sh)
	v.move_child(sh, url_row.get_index())
	var sl := Label.new()
	sl.text = "Máy chủ"
	sl.custom_minimum_size = Vector2(150, 0)
	sh.add_child(sl)
	var sname := Label.new()
	sname.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sname.add_theme_color_override("font_color", G.C_GOLD)
	sh.add_child(sname)
	var upd := func(): sname.text = server_name(url_edit.text)
	upd.call()
	url_edit.text_changed.connect(func(_t): upd.call())
	var chg := Button.new()
	chg.text = "Đổi"
	chg.custom_minimum_size = Vector2(80, 40)
	chg.pressed.connect(func(): url_row.visible = not url_row.visible)
	sh.add_child(chg)
	name_edit = _field(v, "Tài khoản", str(cfg.get_value("login", "name", "")))
	pass_edit = _field(v, "Mật khẩu", "")
	pass_edit.secret = true
	remember_chk = CheckBox.new()
	remember_chk.text = "Ghi nhớ đăng nhập trên máy này"
	remember_chk.button_pressed = cfg.get_value("login", "remember", true) == true
	remember_chk.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(remember_chk)
	var hint := Label.new()
	hint.text = "Tài khoản chưa có sẽ được tạo mới. Một tài khoản có nhiều nhân vật."
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	hint.add_theme_font_size_override("font_size", 14)
	hint.add_theme_color_override("font_color", G.C_DIM)
	v.add_child(hint)

	go_btn = Button.new()
	go_btn.text = "ĐĂNG NHẬP"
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


## Tên máy chủ hiển thị theo địa chỉ ws (không lộ địa chỉ thô).
const SERVER_NAMES := {"dichuaonline.site": "Đào Viên"}


static func server_name(url: String) -> String:
	var host := url.strip_edges().trim_prefix("wss://").trim_prefix("ws://").get_slice("/", 0).get_slice(":", 0)
	if SERVER_NAMES.has(host):
		return SERVER_NAMES[host]
	if host in ["127.0.0.1", "localhost", ""]:
		return "Máy thử (local)"
	return host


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


## Server gửi danh sách nhân vật của tài khoản → hiện màn chọn / tạo nhân vật trên cùng nền.
func show_chars(d: Dictionary) -> void:
	if chars_screen == null:
		chars_screen = load("res://scripts/char_select.gd").new()
		add_child(chars_screen)
		chars_screen.back.connect(func():
			chars_screen.visible = false
			center.visible = true
			set_busy(false))
	center.visible = false
	chars_screen.visible = true
	chars_screen.set_chars(d)


## Về màn đăng nhập (đăng xuất / mất kết nối hẳn): ẩn màn chọn nhân vật.
func reset_screen() -> void:
	if chars_screen != null:
		chars_screen.visible = false
	center.visible = true


func chars_open() -> bool:
	return chars_screen != null and chars_screen.visible


func set_status(msg: String) -> void:
	if chars_open():
		chars_screen.set_status(msg)
		return
	if status:
		status.text = msg


func set_busy(b: bool) -> void:
	if go_btn:
		go_btn.disabled = b
		go_btn.text = "Đang kết nối..." if b else "ĐĂNG NHẬP"


## Cùng luật với server (world.rs login, account.rs): tên 2–16 ký tự chữ / số / "_", mật khẩu 6–64 ký tự.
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
	var cfg := _cfg()
	cfg.set_value("login", "url", url_edit.text.strip_edges())
	cfg.set_value("login", "name", n)
	cfg.set_value("login", "remember", remember_chk.button_pressed)
	if not remember_chk.button_pressed and cfg.has_section_key("login", "token"):
		cfg.erase_section_key("login", "token")
	cfg.save(CFG_PATH)
	set_status("")
	set_busy(true)
	Snd.unlock()
	Net.connect_to(url_edit.text)
	Net.send("acc_login", {"user": n, "pass": pass_edit.text})


# ------------------------------------------------------------------ ghi nhớ đăng nhập
## Server gửi `session {token}` sau mỗi lần đăng nhập đúng (mã ký, hạn 30 ngày, đổi mật khẩu là mất hiệu lực —
## server/src/auth.rs token_*) → lưu vào login.cfg (web: IndexedDB). Mở game lần sau gửi `acc_token` thay mật khẩu.
## Không lưu mật khẩu. Đăng xuất / Đổi tài khoản / mã hết hạn → xoá mã.

static func _cfg() -> ConfigFile:
	var c := ConfigFile.new()
	c.load(CFG_PATH)
	return c


static func save_token(tok: String) -> void:
	var c := _cfg()
	if tok == "" or c.get_value("login", "remember", true) != true:
		return
	c.set_value("login", "token", tok)
	c.save(CFG_PATH)


static func clear_token() -> void:
	var c := _cfg()
	for k in ["token", "resume"]:
		if c.has_section_key("login", k):
			c.erase_section_key("login", k)
	c.save(CFG_PATH)


## Tải lại trang giữa chừng (cập nhật bản web) → lần mở sau vào thẳng nhân vật đang chơi (dùng 1 lần).
static func set_resume(char_name: String) -> void:
	var c := _cfg()
	if char_name == "" or str(c.get_value("login", "token", "")) == "":
		return
	c.set_value("login", "resume", char_name)
	c.save(CFG_PATH)


static func clear_resume() -> void:
	var c := _cfg()
	if c.has_section_key("login", "resume"):
		c.erase_section_key("login", "resume")
		c.save(CFG_PATH)


## Có mã đã lưu → tự đăng nhập (màn chọn nhân vật, hoặc vào thẳng nhân vật nếu có "resume"). false = phải nhập mật khẩu.
func auto_login() -> bool:
	var c := _cfg()
	var tok := str(c.get_value("login", "token", ""))
	if tok == "" or c.get_value("login", "remember", true) != true:
		return false
	var d := {"token": tok}
	var resume := str(c.get_value("login", "resume", ""))
	if resume != "":
		d["enter"] = resume
		c.erase_section_key("login", "resume")
		c.save(CFG_PATH)
	set_status("")
	set_busy(true)
	Net.connect_to(url_edit.text)
	Net.send("acc_token", d)
	return true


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
