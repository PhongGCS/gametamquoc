extends "res://scripts/ui/base_panel.gd"
## Cửa sổ bọc 1 tab (Chợ / Bang hội mở từ HUD).

var title_text := ""
var inner: Control = null
var note := ""


func build() -> void:
	set_title(title_text)
	if note != "":
		body.add_child(UI.label(note, 15, Pal.UI_TEXT_DIM))
	if inner:
		inner.size_flags_vertical = Control.SIZE_EXPAND_FILL
		body.add_child(inner)
	G.me_changed.connect(refresh)
	G.market_changed.connect(refresh)
	G.guild_changed.connect(refresh)


func refresh() -> void:
	if is_inside_tree() and inner and inner.has_method("refresh"):
		inner.refresh()
