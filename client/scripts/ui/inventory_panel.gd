extends "res://scripts/ui/base_panel.gd"
## Túi đồ (60 ô) + trang bị + chỉ số / Lực chiến.

const ItemSlot := preload("res://scripts/ui/item_slot.gd")

var equip_slots: Dictionary = {}
var bag_grid: GridContainer
var bag_slots: Array = []
var stats_box: RichTextLabel
var detail: RichTextLabel
var actions: HBoxContainer
var sel_kind := ""  # "bag" | "equip"
var sel_key = null
var _confirm_drop := false


func build() -> void:
	set_title("Túi đồ")
	var h := UI.hbox(16)
	h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(h)
	# trái: trang bị + chỉ số
	var left := UI.vbox(10)
	left.custom_minimum_size = Vector2(300, 0)
	h.add_child(left)
	left.add_child(UI.label("Trang bị", 18, Pal.UI_TITLE))
	var eg := GridContainer.new()
	eg.columns = 4  # 10 ô trang bị + thú cưỡi
	left.add_child(eg)
	for s in G.EQUIP_SLOTS:
		var sl := ItemSlot.new(null, G.EQUIP_NAMES[s])
		sl.custom_minimum_size = Vector2(70, 70)
		sl.pressed.connect(_select.bind("equip", s))
		eg.add_child(sl)
		equip_slots[s] = sl
	stats_box = UI.rich("")
	left.add_child(stats_box)
	var loot_cb := CheckBox.new()
	loot_cb.text = "Tự lượm đồ rớt"
	loot_cb.tooltip_text = "Tắt: đồ quái rớt nằm dưới đất 2 phút, chạm vào để nhặt"
	loot_cb.add_theme_font_size_override("font_size", 16)
	loot_cb.button_pressed = bool(G.me.get("auto_loot", true))
	loot_cb.toggled.connect(func(v): Net.send("auto_loot", {"on": v}))
	left.add_child(loot_cb)
	# phải: túi + chi tiết
	var right := UI.vbox(8)
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(right)
	bag_grid = GridContainer.new()
	bag_grid.columns = 8
	right.add_child(UI.scroll(bag_grid))
	var dp := PanelContainer.new()
	dp.add_theme_stylebox_override("panel", G.paper_box())
	dp.custom_minimum_size = Vector2(0, 130)
	detail = UI.rich("", true)
	dp.add_child(detail)
	right.add_child(dp)
	actions = UI.hbox()
	right.add_child(actions)
	G.me_changed.connect(refresh)
	refresh()


func _select(kind: String, key) -> void:
	sel_kind = kind
	sel_key = key
	_confirm_drop = false
	refresh()


func _sel_stack():
	if sel_kind == "bag":
		var b := G.bag()
		if int(sel_key) < b.size():
			return b[int(sel_key)]
	elif sel_kind == "equip":
		return G.equip().get(sel_key, null)
	return null


func refresh() -> void:
	if not is_inside_tree():
		return
	var eq := G.equip()
	for s in equip_slots:
		equip_slots[s].set_stack(eq.get(s, null))
		equip_slots[s].selected = (sel_kind == "equip" and sel_key == s)
	var b := G.bag()
	var n: int = max(60, b.size())
	while bag_slots.size() < n:
		var sl := ItemSlot.new()
		sl.pressed.connect(_select.bind("bag", bag_slots.size()))
		bag_grid.add_child(sl)
		bag_slots.append(sl)
	for i in bag_slots.size():
		bag_slots[i].set_stack(b[i] if i < b.size() else null)
		bag_slots[i].selected = (sel_kind == "bag" and int(sel_key if sel_key != null else -1) == i)
		bag_slots[i].queue_redraw()
	for s in equip_slots:
		equip_slots[s].queue_redraw()
	var st := G.stats()
	var lines: Array = []
	lines.append("[b][color=#FFD34D]Lực chiến: %d[/color][/b]" % int(G.me.get("power", 0)))
	lines.append("Cấp %d · %s" % [int(G.me.get("lv", 1)), str(G.defs.get("classes", {}).get(str(G.me.get("cls", "")), {}).get("name", ""))])
	for k in ["atk", "def", "hp", "mp", "crit", "spd"]:
		lines.append("%s: %d" % [G.STAT_NAMES[k], int(st.get(k, 0))])
	lines.append("[color=#FFD34D]Vàng: %d[/color]" % int(G.me.get("gold", 0)))
	stats_box.text = "\n".join(lines)
	_refresh_detail()


func _refresh_detail() -> void:
	UI.clear(actions)
	var stck = _sel_stack()
	if not (stck is Dictionary):
		detail.text = "[color=#5A3A22]Chọn một vật phẩm để xem chi tiết.[/color]"
		if G.equip().get("mount", null) is Dictionary:
			actions.add_child(UI.btn("Xuống ngựa" if G.me.get("riding", false) else "Cưỡi ngựa", func(): Net.send("ride")))
		return
	var txt := G.item_detail_text(stck).replace("#B9A27E", "#5A3A22").replace("#FFD34D", "#8A5A34")
	# nền giấy sáng: màu độ hiếm nhạt (Thường = trắng ngà) không đọc được → đổi tên sang nâu đậm
	var nc := G.item_color(str(stck.get("item", "")))
	if nc.get_luminance() > 0.7:
		txt = txt.replace("[color=#%s]" % nc.to_html(false), "[color=#3A2A1A]")
	detail.text = txt
	var d := G.item_def(stck.get("item", ""))
	var kind := str(d.get("kind", ""))
	if sel_kind == "bag":
		var slot := int(sel_key)
		if kind == "consumable":
			actions.add_child(UI.btn("Dùng", func(): Net.send("use", {"slot": slot}), 140))
		elif kind == "box":
			actions.add_child(UI.btn("Mở rương", func(): Net.send("use", {"slot": slot}), 140))
		elif G.is_equip_kind(kind):
			actions.add_child(UI.btn("Trang bị", func(): Net.send("use", {"slot": slot}), 140))
		actions.add_child(UI.spacer())
		if kind != "quest":
			actions.add_child(UI.btn("Vứt xuống đất", func(): _drop_ground(slot), 160))
		var drop := UI.btn("Chắc chắn huỷ?" if _confirm_drop else "Huỷ", _drop, 140)
		actions.add_child(drop)
	else:
		var s := str(sel_key)
		if s == "weapon":
			# nhãn tự xuống dòng trong HBox phải giãn ngang, nếu không bị bóp còn 1 ký tự / dòng
			var note := UI.label("Vũ khí chỉ đổi được bằng cách trang bị vũ khí khác", 14, Color("5A3A22"))
			note.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			actions.add_child(note)
		else:
			actions.add_child(UI.btn("Tháo", func(): Net.send("unequip", {"slot": s}), 140))
		if s == "mount":
			actions.add_child(UI.btn("Xuống ngựa" if G.me.get("riding", false) else "Cưỡi ngựa", func(): Net.send("ride"), 160))


func _drop_ground(slot: int) -> void:
	var st = _sel_stack()
	if st is Dictionary:
		Net.send("drop_ground", {"slot": slot, "qty": int(st.get("qty", 1))})
	sel_kind = ""
	sel_key = null
	_confirm_drop = false


func _drop() -> void:
	if not _confirm_drop:
		_confirm_drop = true
		_refresh_detail()
		return
	var st = _sel_stack()
	if st is Dictionary:
		Net.send("drop", {"slot": int(sel_key), "qty": int(st.get("qty", 1))})
	_confirm_drop = false
	sel_kind = ""
	sel_key = null
