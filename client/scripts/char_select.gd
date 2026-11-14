extends Control
## Màn chọn nhân vật của tài khoản (server `chars`) + màn tạo nhân vật mới (hệ, giới, kiểu tóc, màu tóc).
## Mỗi thẻ vẽ nhân vật đang mặc đồ hiện tại (gear cùng định dạng `ent.gear`) bằng CharPreview.

const CharPreview := preload("res://scripts/ui/char_preview.gd")
const WebInputs := preload("res://scripts/web_inputs.gd")
const LoginScene := preload("res://scripts/login.gd")
const CLASS_NAMES := {"chien": "Mãnh Tướng", "muu": "Quân Sư", "cung": "Thần Xạ"}
const HAIR_NAMES := {
	"bui_to": "Búi tó", "bui_khan": "Búi khăn", "xoa_vai": "Xoã vai", "bui_rau": "Búi + râu",
	"duoi_ngua": "Đuôi ngựa", "bui_lech": "Búi tó", "ngan_roi": "Ngắn rối", "bui_mai": "Búi mái",
	"bui_tram": "Búi trâm", "song_bui": "Song búi", "dai_xoa": "Dài xoã", "duoi_dai": "Đuôi dài",
	"bui_thap": "Búi thấp", "tet_doi": "Tết đôi", "bui_mai_bang": "Búi mái bằng", "buoc_nua": "Buộc nửa"}
const COLOR_NAMES := ["Đen", "Nâu", "Nâu đỏ", "Bạc", "Vàng kim", "Lam"]

signal back

var chars: Array = []
var max_chars := 4
var acc := ""
var selected := 0
var status: Label
var _list_box: Control
var _create_box: Control
var _cards: HBoxContainer
var _enter_btn: Button
# màn tạo
var _name_edit: LineEdit
var _preview
var _cls := "chien"
var _gender := "nam"
var _hs := ""
var _hc := 0
var _cls_btns := {}
var _gender_btns := {}
var _hair_grid: GridContainer
var _color_btns: Array = []
var _create_btn: Button


func _ready() -> void:
	theme = G.theme
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 10)
	center.add_child(col)
	_list_box = _build_list()
	col.add_child(_list_box)
	_create_box = _build_create()
	col.add_child(_create_box)
	status = Label.new()
	status.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	status.add_theme_color_override("font_color", G.C_RED)
	col.add_child(status)
	_show_create(false)


func _title(text: String) -> Label:
	var l := Label.new()
	l.text = text
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", 30)
	l.add_theme_color_override("font_color", G.C_GOLD)
	l.add_theme_font_override("font", G.title_font)
	l.add_theme_color_override("font_outline_color", Pal.CHIEN[0])
	l.add_theme_constant_override("outline_size", 6)
	return l


# ---------------------------------------------------------------- danh sách

func _build_list() -> Control:
	var panel := PanelContainer.new()
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	panel.add_child(v)
	v.add_child(_title("CHỌN NHÂN VẬT"))
	_cards = HBoxContainer.new()
	_cards.alignment = BoxContainer.ALIGNMENT_CENTER
	_cards.add_theme_constant_override("separation", 10)
	v.add_child(_cards)
	var h := HBoxContainer.new()
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_theme_constant_override("separation", 12)
	v.add_child(h)
	var out := Button.new()
	out.text = "Đổi tài khoản"
	out.custom_minimum_size = Vector2(180, 56)
	out.pressed.connect(func():
		Net.last_login = {}
		Net.close()
		back.emit())
	h.add_child(out)
	_enter_btn = Button.new()
	_enter_btn.text = "VÀO GAME"
	_enter_btn.custom_minimum_size = Vector2(260, 56)
	_enter_btn.add_theme_font_size_override("font_size", 24)
	_enter_btn.pressed.connect(_enter)
	h.add_child(_enter_btn)
	return panel


func set_chars(d: Dictionary) -> void:
	chars = d.get("chars", []) if d.get("chars") is Array else []
	max_chars = int(d.get("max", 4))
	acc = str(d.get("acc", acc))
	set_busy(false)
	status.text = ""
	if chars.is_empty():  # tài khoản mới → vào thẳng màn tạo
		_show_create(true)
		return
	# vừa tạo xong → chọn nhân vật mới (cuối danh sách)
	if _create_box.visible:
		selected = chars.size() - 1
	selected = clampi(selected, 0, chars.size() - 1)
	_show_create(false)
	_rebuild_cards()


func _rebuild_cards() -> void:
	for c in _cards.get_children():
		c.queue_free()
	for i in chars.size():
		_cards.add_child(_card(i, chars[i]))
	if chars.size() < max_chars:
		var add := Button.new()
		add.text = "+\nTạo nhân vật"
		add.custom_minimum_size = Vector2(248, 400)
		add.add_theme_font_size_override("font_size", 22)
		add.pressed.connect(func(): _show_create(true))
		_cards.add_child(add)
	_enter_btn.disabled = chars.is_empty()


func _card(i: int, c: Dictionary) -> Control:
	var b := Button.new()
	b.toggle_mode = true
	b.button_pressed = i == selected
	b.custom_minimum_size = Vector2(248, 400)
	b.pressed.connect(func():
		selected = i
		for k in _cards.get_child_count():
			var cb = _cards.get_child(k)
			if cb is Button and cb.toggle_mode:
				cb.button_pressed = k == i)
	var v := VBoxContainer.new()
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	v.offset_left = 10  # chữ (tên dài cắt "…") cách mép thẻ
	v.offset_right = -10
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(v)
	var pv = CharPreview.new()
	pv.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_child(pv)
	pv.show_gear(str(c.get("cls", "chien")), str(c.get("gender", "nam")), c.get("gear") if c.get("gear") is Dictionary else {})
	for line in [[str(c.get("name", "")), 20, G.C_GOLD],
			["%s · Cấp %d" % [CLASS_NAMES.get(str(c.get("cls", "")), str(c.get("cls", ""))), int(c.get("lv", 1))], 15, Color.WHITE],
			[str(c.get("map", "")), 13, G.C_DIM]]:
		var l := Label.new()
		l.text = line[0]
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.clip_text = true
		l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS  # tên dài: cắt cuối có "…", không cắt 2 đầu
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		l.add_theme_font_size_override("font_size", line[1])
		l.add_theme_color_override("font_color", line[2])
		v.add_child(l)
	b.gui_input.connect(func(e):
		if e is InputEventMouseButton and e.double_click:
			selected = i
			_enter())
	return b


func _enter() -> void:
	if chars.is_empty():
		return
	var n := str(chars[selected].get("name", ""))
	Net.last_login["enter"] = n.to_lower()  # tự kết nối lại → vào thẳng nhân vật này
	set_busy(true)
	Net.send("char_enter", {"name": n})


func set_busy(b: bool) -> void:
	if _enter_btn:
		_enter_btn.disabled = b or chars.is_empty()
		_enter_btn.text = "Đang vào..." if b else "VÀO GAME"
	if _create_btn:
		_create_btn.disabled = b


func set_status(msg: String) -> void:
	set_busy(false)
	status.text = msg


# ---------------------------------------------------------------- tạo nhân vật

func _build_create() -> Control:
	var panel := PanelContainer.new()
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	panel.add_child(v)
	v.add_child(_title("TẠO NHÂN VẬT"))
	var body := HBoxContainer.new()
	body.add_theme_constant_override("separation", 14)
	v.add_child(body)
	_preview = CharPreview.new()
	_preview.custom_minimum_size = Vector2(240, 300)
	body.add_child(_preview)
	var f := VBoxContainer.new()
	f.add_theme_constant_override("separation", 8)
	f.custom_minimum_size = Vector2(560, 0)
	body.add_child(f)

	var nh := HBoxContainer.new()
	f.add_child(nh)
	var nl := Label.new()
	nl.text = "Tên"
	nl.custom_minimum_size = Vector2(90, 0)
	nh.add_child(nl)
	_name_edit = LineEdit.new()
	_name_edit.placeholder_text = "2–16 ký tự, chữ / số / _"
	_name_edit.custom_minimum_size = Vector2(0, 44)
	_name_edit.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_name_edit.max_length = 16
	_name_edit.text_submitted.connect(func(_s): _create())
	nh.add_child(_name_edit)

	var ch := HBoxContainer.new()
	ch.add_theme_constant_override("separation", 8)
	f.add_child(ch)
	for c in LoginScene.CLASSES:
		var b := Button.new()
		b.toggle_mode = true
		b.text = "%s\n%s" % [c[1], c[2]]
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		b.custom_minimum_size = Vector2(0, 86)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.add_theme_font_size_override("font_size", 14)
		b.pressed.connect(func(): _set_cls(c[0]))
		ch.add_child(b)
		_cls_btns[c[0]] = b

	var gh := HBoxContainer.new()
	gh.add_theme_constant_override("separation", 8)
	f.add_child(gh)
	var gl := Label.new()
	gl.text = "Giới tính"
	gl.custom_minimum_size = Vector2(90, 0)
	gh.add_child(gl)
	for g in [["nam", "Nam"], ["nu", "Nữ"]]:
		var gb := Button.new()
		gb.toggle_mode = true
		gb.text = g[1]
		gb.custom_minimum_size = Vector2(120, 42)
		gb.pressed.connect(func(): _set_gender(g[0]))
		gh.add_child(gb)
		_gender_btns[g[0]] = gb

	var hl := Label.new()
	hl.text = "Kiểu tóc"
	f.add_child(hl)
	_hair_grid = GridContainer.new()
	_hair_grid.columns = 3
	_hair_grid.add_theme_constant_override("h_separation", 6)
	_hair_grid.add_theme_constant_override("v_separation", 6)
	f.add_child(_hair_grid)

	var colh := HBoxContainer.new()
	colh.add_theme_constant_override("separation", 6)
	f.add_child(colh)
	var cl := Label.new()
	cl.text = "Màu tóc"
	cl.custom_minimum_size = Vector2(90, 0)
	colh.add_child(cl)
	for i in GearDraw.HAIR_COLORS.size():
		var sb := Button.new()
		sb.toggle_mode = true
		sb.tooltip_text = COLOR_NAMES[i]
		sb.custom_minimum_size = Vector2(52, 42)
		var st := StyleBoxFlat.new()
		var hc: Color = GearDraw.HAIR_COLORS[i]
		st.bg_color = Color(0.54 * hc.r, 0.54 * hc.g, 0.54 * hc.b)  # màu thật trên tóc xám ~0.54
		st.set_corner_radius_all(6)
		st.set_border_width_all(2)
		st.border_color = Color(1, 1, 1, 0.25)
		var sel := st.duplicate()
		sel.border_color = G.C_GOLD
		sel.set_border_width_all(4)
		sb.add_theme_stylebox_override("normal", st)
		sb.add_theme_stylebox_override("hover", st)
		sb.add_theme_stylebox_override("pressed", sel)
		sb.add_theme_stylebox_override("hover_pressed", sel)
		sb.pressed.connect(func(): _set_color(i))
		colh.add_child(sb)
		_color_btns.append(sb)

	var bh := HBoxContainer.new()
	bh.alignment = BoxContainer.ALIGNMENT_CENTER
	bh.add_theme_constant_override("separation", 12)
	v.add_child(bh)
	var cancel := Button.new()
	cancel.text = "Quay lại"
	cancel.custom_minimum_size = Vector2(160, 54)
	cancel.pressed.connect(func():
		if chars.is_empty():
			Net.last_login = {}
			Net.close()
			back.emit()
		else:
			_show_create(false)
			_rebuild_cards())
	bh.add_child(cancel)
	_create_btn = Button.new()
	_create_btn.text = "TẠO NHÂN VẬT"
	_create_btn.custom_minimum_size = Vector2(260, 54)
	_create_btn.add_theme_font_size_override("font_size", 22)
	_create_btn.pressed.connect(_create)
	bh.add_child(_create_btn)
	_set_gender("nam")
	_set_cls("chien")
	_set_color(0)
	return panel


func _show_create(on: bool) -> void:
	_create_box.visible = on
	_list_box.visible = not on
	status.text = ""
	if on:
		_name_edit.text = ""
		if WebInputs.wanted() and not has_meta("wi"):
			set_meta("wi", true)
			var wi = WebInputs.new()
			add_child(wi)
			wi.add(_name_edit)
			wi.submitted.connect(_create)
		_name_edit.grab_focus.call_deferred()


func _set_cls(c: String) -> void:
	_cls = c
	for k in _cls_btns:
		_cls_btns[k].button_pressed = k == c
	_update_preview()


func _set_gender(g: String) -> void:
	_gender = g
	for k in _gender_btns:
		_gender_btns[k].button_pressed = k == g
	for c in _hair_grid.get_children():
		c.queue_free()
	var styles: Array = GearDraw.HAIR_STYLES[g]
	for s in styles:
		var b := Button.new()
		b.toggle_mode = true
		b.text = HAIR_NAMES.get(s, s)
		b.custom_minimum_size = Vector2(134, 40)
		b.add_theme_font_size_override("font_size", 14)
		b.set_meta("hs", s)
		b.pressed.connect(func(): _set_hair(s))
		_hair_grid.add_child(b)
	_set_hair(styles[0])


func _set_hair(s: String) -> void:
	_hs = s
	for b in _hair_grid.get_children():
		if not b.is_queued_for_deletion():
			b.button_pressed = b.get_meta("hs", "") == s
	_update_preview()


func _set_color(i: int) -> void:
	_hc = i
	for k in _color_btns.size():
		_color_btns[k].button_pressed = k == i
	_update_preview()


func _update_preview() -> void:
	if _preview:
		_preview.show_gear(_cls, _gender, {"s": {}, "hs": _hs, "hc": _hc})


func _create() -> void:
	var n := _name_edit.text.strip_edges()
	var err: String = LoginScene.check_name(n)
	if err != "":
		status.text = err
		Snd.ui("error")
		return
	status.text = ""
	set_busy(true)
	Net.send("char_create", {"name": n, "cls": _cls, "gender": _gender, "hs": _hs, "hc": _hc})

