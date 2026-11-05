extends "res://scripts/ui/base_panel.gd"
## Kênh (nhiều bản sao của bản đồ hiện tại) + cài đặt hiển thị.

var list: VBoxContainer
var hide_cb: CheckBox


func build() -> void:
	set_title("Kênh & cài đặt")
	body.add_child(UI.label("Mỗi kênh là một bản sao của %s với quái và điểm khai thác riêng; qua cổng sang vùng khác vẫn giữ số kênh. Bang hội, chợ, chat thế giới dùng chung. Không đổi kênh được khi đang chiến đấu." % G.map_name(), 16, Pal.UI_TEXT_DIM))
	list = UI.vbox(6)
	body.add_child(UI.scroll(list))
	var h := UI.hbox(12)
	body.add_child(h)
	h.add_child(UI.btn("Làm mới", func(): Net.send("channel_list"), 160))
	h.add_child(UI.spacer())
	hide_cb = CheckBox.new()
	hide_cb.text = "Ẩn người chơi khác"
	hide_cb.add_theme_font_size_override("font_size", 20)
	hide_cb.button_pressed = G.hide_others
	hide_cb.toggled.connect(func(v): G.set_hide_others(v))
	h.add_child(hide_cb)
	G.channels_changed.connect(refresh)
	Net.send("channel_list")
	refresh()


func refresh() -> void:
	if not is_inside_tree():
		return
	UI.clear(list)
	var cur := int(G.channels.get("cur", G.me.get("ch", 1)))
	var l = G.channels.get("list", [])
	if not (l is Array) or l.is_empty():
		list.add_child(UI.label("Đang tải danh sách kênh…", 18))
		return
	for c in l:
		if not (c is Dictionary):
			continue
		var id := int(c.get("id", 1))
		var n := int(c.get("count", 0))
		var cap: int = max(1, int(c.get("cap", 150)))
		var p := UI.row_panel()
		var h := UI.hbox(12)
		p.add_child(h)
		var ratio := float(n) / cap
		var state := "[color=#5FC95F]Vắng[/color]" if ratio < 0.5 else ("[color=#FFD34D]Đông[/color]" if ratio < 0.9 else "[color=#D9433A]Đầy[/color]")
		h.add_child(UI.rich("[b]Kênh %d[/b]%s\n%d / %d người · %s" % [id, "  [color=#FFD34D](đang ở)[/color]" if id == cur else "", n, cap, state]))
		var b := UI.btn("Vào", func(): Net.send("channel_switch", {"ch": id}), 120, 56)
		b.disabled = id == cur or n >= cap
		h.add_child(b)
		list.add_child(p)
