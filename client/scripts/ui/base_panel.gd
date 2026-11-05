extends Control
## Cửa sổ chung: nền mờ chặn chạm, khung gỗ viền vàng, tiêu đề + nút đóng, vùng nội dung.

signal closed

var window: PanelContainer
var title_label: Label
var body: VBoxContainer
var panel_key := ""


func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP


func _ready() -> void:
	theme = G.theme
	var dim := ColorRect.new()
	dim.color = Color(Pal.OUTLINE, 0.45)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(dim)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)
	window = PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Pal.UI_PANEL
	sb.border_color = Pal.UI_WOOD
	sb.set_border_width_all(8)
	sb.set_corner_radius_all(12)
	sb.content_margin_left = 16
	sb.content_margin_right = 16
	sb.content_margin_top = 10
	sb.content_margin_bottom = 14
	sb.expand_margin_left = 2
	sb.shadow_color = Color(Pal.OUTLINE, 0.6)
	sb.shadow_size = 8
	var tex_sb := UI.ui_box("ui_panel_dark", 24)  # khung gỗ 9-slice (art/ui), không có thì khung vẽ tay
	window.add_theme_stylebox_override("panel", tex_sb if tex_sb != null else sb)
	center.add_child(window)
	var v := UI.vbox(10)
	window.add_child(v)
	var head := UI.hbox()
	v.add_child(head)
	title_label = UI.title("")
	head.add_child(title_label)
	head.add_child(UI.spacer())
	var x := UI.btn("×", close, 56, 48)
	head.add_child(x)
	var line := ColorRect.new()
	line.color = Pal.UI_GOLD
	line.custom_minimum_size = Vector2(0, 2)
	v.add_child(line)
	body = UI.vbox(8)
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(body)
	_fit()
	get_viewport().size_changed.connect(_fit)
	build()


func _fit() -> void:
	var vs := get_viewport_rect().size
	window.custom_minimum_size = Vector2(min(1120.0, vs.x - 40), min(650.0, vs.y - 30))


func set_title(t: String) -> void:
	title_label.text = t


## Lớp con override: dựng nội dung vào `body`.
func build() -> void:
	pass


## Lớp con override: cập nhật theo dữ liệu mới.
func refresh() -> void:
	pass


func close() -> void:
	closed.emit()
	queue_free()
