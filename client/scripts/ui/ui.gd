class_name UI
extends RefCounted
## Helper dựng giao diện bằng code. Màu lấy từ Pal.


static func btn(text: String, cb: Callable, min_w := 0.0, min_h := 52.0) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(min_w, min_h)
	if cb.is_valid():
		b.pressed.connect(cb)
	return b


static func label(text: String, sz := 18, col: Color = Pal.UI_TEXT) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", sz)
	l.add_theme_color_override("font_color", col)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return l


static func title(text: String, sz := 26) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", G.title_font)
	l.add_theme_font_size_override("font_size", sz)
	l.add_theme_color_override("font_color", Pal.UI_TITLE)
	l.add_theme_color_override("font_outline_color", Pal.OUTLINE)
	l.add_theme_constant_override("outline_size", 6)
	return l


static func rich(bb: String, ink := false) -> RichTextLabel:
	var r := RichTextLabel.new()
	r.bbcode_enabled = true
	r.fit_content = true
	r.scroll_active = false
	r.text = bb
	r.custom_minimum_size = Vector2(200, 0)
	r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if ink:
		r.add_theme_color_override("default_color", Pal.UI_INK)
	return r


## Hộp giấy cổ chứa chữ mực.
static func paper(bb: String) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", G.paper_box())
	p.add_child(rich(bb, true))
	return p


static func hbox(sep := 8) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", sep)
	return h


static func vbox(sep := 8) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", sep)
	return v


static func scroll(child: Control) -> ScrollContainer:
	var s := ScrollContainer.new()
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	child.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.add_child(child)
	return s


static func spacer() -> Control:
	var c := Control.new()
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return c


static func clear(node: Node) -> void:
	for c in node.get_children():
		node.remove_child(c)
		c.queue_free()


static func row_panel() -> PanelContainer:
	var p := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(Pal.UI_WOOD, 0.55)
	sb.border_color = Color(Pal.UI_GOLD, 0.5)
	sb.set_border_width_all(1)
	sb.set_corner_radius_all(6)
	sb.content_margin_left = 10
	sb.content_margin_right = 10
	sb.content_margin_top = 6
	sb.content_margin_bottom = 6
	p.add_theme_stylebox_override("panel", sb)
	return p


static func num_edit(value: int, min_w := 120.0) -> LineEdit:
	var e := LineEdit.new()
	e.text = str(value)
	e.custom_minimum_size = Vector2(min_w, 48)
	e.virtual_keyboard_type = LineEdit.KEYBOARD_TYPE_NUMBER
	return e


static func to_int(e: LineEdit, def := 0) -> int:
	var s := e.text.strip_edges()
	if s.is_valid_int():
		return int(s)
	return def
