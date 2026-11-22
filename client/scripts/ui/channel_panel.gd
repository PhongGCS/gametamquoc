extends "res://scripts/ui/base_panel.gd"
## Kênh (nhiều bản sao của bản đồ hiện tại) + cài đặt hiển thị và âm thanh.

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
	var loot_cb := CheckBox.new()
	loot_cb.text = "Tự lượm đồ rớt"
	loot_cb.tooltip_text = "Tắt: đồ quái rớt nằm dưới đất 2 phút, chạm vào để nhặt (30 giây đầu chỉ bạn nhặt được)"
	loot_cb.add_theme_font_size_override("font_size", 20)
	loot_cb.button_pressed = bool(G.me.get("auto_loot", true))
	loot_cb.toggled.connect(func(v): Net.send("auto_loot", {"on": v}))
	h.add_child(loot_cb)
	# nhẹ bộ nhớ (mặc định bật trên điện thoại — G._is_phone)
	var vh := UI.hbox(12)
	body.add_child(vh)
	if Assets.on():
		var low_cb := CheckBox.new()
		low_cb.text = "Ảnh nhẹ (đỡ tốn bộ nhớ)"
		low_cb.tooltip_text = "Hiệu ứng chiêu, nhà cửa, cây cối, chân dung dùng ảnh nhỏ hơn và chỉ vẽ đủ đồ cho ít người hơn. Máy hay bị tắt ngang thì bật. Áp dụng cho ảnh tải sau (qua cổng / mở lại game)."
		low_cb.add_theme_font_size_override("font_size", 20)
		low_cb.button_pressed = G.low_tex
		low_cb.toggled.connect(func(v): G.set_low_tex(v))
		vh.add_child(low_cb)
	var fx_cb := CheckBox.new()
	fx_cb.text = "Ẩn hiệu ứng chiêu người khác"
	fx_cb.add_theme_font_size_override("font_size", 20)
	fx_cb.button_pressed = G.hide_fx
	fx_cb.toggled.connect(func(v): G.set_hide_fx(v))
	vh.add_child(fx_cb)
	# âm thanh: bật/tắt + âm lượng (Snd lưu vào user://settings.cfg)
	body.add_child(_audio_row("Nhạc nền", Snd.music_on, Snd.music_vol, func(on, v): Snd.set_music(on, v)))
	body.add_child(_audio_row("Hiệu ứng âm thanh", Snd.sfx_on, Snd.sfx_vol, func(on, v): Snd.set_sfx(on, v)))
	if WebLog.available():
		# bản web: xem / sao chép nhật ký (cả lần game bị tắt ngang gần nhất) để gửi người phát triển
		var lh := UI.hbox(12)
		body.add_child(lh)
		var ll := UI.label("Game bị tắt ngang / lỗi? Mở nhật ký, bấm Sao chép rồi gửi.", 16, Pal.UI_TEXT_DIM)
		ll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		lh.add_child(ll)
		lh.add_child(UI.btn("Nhật ký lỗi", func(): WebLog.show(), 180))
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


## 1 dòng: ô bật/tắt + thanh âm lượng 0–100%.
func _audio_row(text: String, on: bool, vol: float, apply: Callable) -> Control:
	var h := UI.hbox(12)
	var cb := CheckBox.new()
	cb.text = text
	cb.custom_minimum_size = Vector2(260, 44)
	cb.add_theme_font_size_override("font_size", 20)
	cb.button_pressed = on
	h.add_child(cb)
	var sl := HSlider.new()
	sl.min_value = 0
	sl.max_value = 100
	sl.step = 5
	sl.value = round(vol * 100.0)
	sl.custom_minimum_size = Vector2(320, 44)
	sl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sl.editable = on
	h.add_child(sl)
	var pct := UI.label("%d%%" % int(sl.value), 18, Pal.UI_TEXT_DIM)
	pct.custom_minimum_size = Vector2(64, 0)
	h.add_child(pct)
	cb.toggled.connect(func(v):
		sl.editable = v
		apply.call(v, sl.value / 100.0))
	sl.value_changed.connect(func(v):
		pct.text = "%d%%" % int(v)
		apply.call(cb.button_pressed, v / 100.0))
	return h
