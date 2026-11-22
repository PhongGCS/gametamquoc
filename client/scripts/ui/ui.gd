class_name UI
extends RefCounted
## Helper dựng giao diện bằng code. Màu lấy từ Pal.


static func btn(text: String, cb: Callable, min_w := 0.0, min_h := 52.0) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(min_w, min_h)
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER  # trong hàng (HBox) không bị kéo cao theo nội dung bên cạnh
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


## Nhãn đứng cạnh ô nhập trong HBox: không xuống dòng (label autowrap trong HBox bị co về 0 → mỗi chữ một dòng).
static func field_label(text: String, sz := 18, min_w := 0.0, col: Color = Pal.UI_TEXT) -> Label:
	var l := label(text, sz, col)
	l.autowrap_mode = TextServer.AUTOWRAP_OFF
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	if min_w > 0:
		l.custom_minimum_size = Vector2(min_w, 0)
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


## BBCode chi tiết vật phẩm (màu cho nền gỗ tối) → màu mực đọc được trên nền giấy sáng.
## `light` = màu tên / dòng phụ quá nhạt (vd Thường trắng ngà) → nâu đậm.
static func ink_bb(bb: String, light: Color = Color.TRANSPARENT) -> String:
	const MAP := {"#B9A27E": "#5A3A22", "#FFD34D": "#8A5A34", "#5FC95F": "#2E7D32", "#D9433A": "#B03A2E", "#E5735C": "#B03A2E"}
	for k in MAP:
		bb = bb.replace(k, MAP[k])
	if light.a > 0 and light.get_luminance() > 0.7:
		bb = bb.replace("[color=#%s]" % light.to_html(false), "[color=#3A2A1A]")
	return bb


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
	drag_scroll(s)
	return s


## Kéo để cuộn ở bất kỳ đâu trong vùng (cả trên nút), có quán tính — ui/drag_scroll.gd. Cho ScrollContainer / RichTextLabel.
static func drag_scroll(c: Control) -> void:
	c.add_child(preload("res://scripts/ui/drag_scroll.gd").new(c))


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
	e.size_flags_vertical = Control.SIZE_SHRINK_CENTER  # không bị kéo cao theo hàng
	e.virtual_keyboard_type = LineEdit.KEYBOARD_TYPE_NUMBER
	return e


static func to_int(e: LineEdit, def := 0) -> int:
	var s := e.text.strip_edges()
	if s.is_valid_int():
		return int(s)
	return def


# ------------------------------------------------------------------ bộ ảnh UI (assets/ui, art/ui/notes.md)
# Không có ảnh → trả null / false, nơi gọi tự vẽ procedural như cũ.

const UI_DIR := "res://assets/ui/"
## Lề 9-slice / 3-slice theo art/ui/notes.md: [trái, trên, phải, dưới].
const SLICE := {
	"ui_panel": [32, 32, 32, 32], "ui_panel_dark": [32, 32, 32, 32],
	"ui_button_normal": [24, 24, 24, 24], "ui_button_pressed": [24, 24, 24, 24], "ui_button_disabled": [24, 24, 24, 24],
	"ui_bar_hp_frame": [12, 0, 12, 0], "ui_bar_mp_frame": [12, 0, 12, 0], "ui_bar_exp_frame": [8, 0, 8, 0],
}
## Thanh: vùng trong của khung (máng) = [lề trái, lề trên, lề phải, cao].
const BAR_INNER := {"hp": [12, 4, 12, 16], "mp": [12, 4, 12, 14], "exp": [4, 4, 4, 8]}

static var _ui_tex: Dictionary = {}
static var _ui_box: Dictionary = {}


static func ui_tex(name: String) -> Texture2D:
	if _ui_tex.has(name):
		return _ui_tex[name]
	var p := UI_DIR + name + ".png"
	var t: Texture2D = load(p) as Texture2D if ResourceLoader.exists(p) else null
	_ui_tex[name] = t
	return t


## StyleBoxTexture 9-slice (cache theo tên + lề nội dung + màu nhân). null nếu thiếu ảnh.
static func ui_box(name: String, content := -1.0, mod := Color.WHITE) -> StyleBoxTexture:
	var key := "%s|%s|%s" % [name, content, mod.to_html()]
	if _ui_box.has(key):
		return _ui_box[key]
	var t := ui_tex(name)
	var sb: StyleBoxTexture = null
	if t != null:
		sb = StyleBoxTexture.new()
		sb.texture = t
		var m: Array = SLICE.get(name, [0, 0, 0, 0])
		sb.texture_margin_left = m[0]
		sb.texture_margin_top = m[1]
		sb.texture_margin_right = m[2]
		sb.texture_margin_bottom = m[3]
		if content >= 0:
			sb.set_content_margin_all(content)
		sb.modulate_color = mod
	_ui_box[key] = sb
	return sb


## Vẽ thanh hp | mp | exp có khung ảnh: khung 3-slice cao đúng ảnh, phần đổ giãn ngang trong máng.
## Trả false nếu thiếu ảnh. `r` = toàn bộ khung (cao lấy theo ảnh).
static func draw_bar(ci: CanvasItem, kind: String, r: Rect2, frac: float) -> bool:
	var fr := ui_box("ui_bar_%s_frame" % kind)
	var fill := ui_tex("ui_bar_%s_fill" % kind)
	if fr == null or fill == null:
		return false
	var inner: Array = BAR_INNER[kind]
	ci.draw_style_box(fr, r)
	var w: float = (r.size.x - float(inner[0]) - float(inner[2])) * clampf(frac, 0.0, 1.0)
	if w > 0.5:
		ci.draw_texture_rect(fill, Rect2(r.position + Vector2(float(inner[0]), float(inner[1])), Vector2(w, float(inner[3]))), false)
	return true
