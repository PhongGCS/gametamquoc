extends "res://scripts/ui/base_panel.gd"
## Túi đồ (60 ô) + trang bị kiểu hình nhân (ô đồ hai bên, nhân vật ở giữa) + chỉ số / Lực chiến.
## Hình giữa có 3 chế độ: Đang mặc · Mặc thử (chọn đồ trong túi là thấy ngay, chưa cần trang bị)
## · Xem cả bộ P1–P6 (◀ ▶; chạm dòng dưới để đổi loại vũ khí). Ghép lớp bằng GearDraw như ngoài map.

const ItemSlot := preload("res://scripts/ui/item_slot.gd")
const CharPreview := preload("res://scripts/ui/char_preview.gd")
## Trái: đồ hiện trên người (+ bao tay, đai lưng); phải: giày, trang sức, thú cưỡi. Ô mới chưa xếp → thêm vào cột phải.
const DOLL_LEFT := ["weapon", "helmet", "armor", "cape", "gloves", "belt"]
const DOLL_RIGHT := ["boots", "ring", "neck", "jade", "mount"]
const SLOT_PX := 56.0
## Mực trên nền giấy (chi tiết vật phẩm): tăng / giảm chỉ số
const INK_UP := "2E7D32"
const INK_DOWN := "B03A2E"

var equip_slots: Dictionary = {}
var bag_grid: GridContainer
var bag_slots: Array = []
var bag_count: Label
var stats_box: RichTextLabel
var detail: RichTextLabel
var actions: HBoxContainer
var preview: Control  # char_preview.gd
var view_title: Label
var view_sub: Button
var sel_kind := ""  # "bag" | "equip"
var sel_key = null
var _confirm_drop := false
## Hình giữa: 0 = theo lựa chọn (đang mặc / mặc thử), 1..6 = xem cả bộ phẩm n
var view_set := 0
var set_wtype := ""  # loại vũ khí khi xem bộ ("" = theo vũ khí đang cầm)


func build() -> void:
	set_title("Túi đồ")
	var h := UI.hbox(16)
	h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(h)
	# trái: hình nhân + chỉ số
	var left := UI.vbox(8)
	h.add_child(left)
	var doll := UI.hbox(6)
	left.add_child(doll)
	doll.add_child(_slot_col(DOLL_LEFT))
	var mid := UI.vbox(4)
	doll.add_child(mid)
	preview = CharPreview.new()
	preview.custom_minimum_size.x = 212  # "Bộ Thiên Tướng" giữa 2 nút ◀ ▶ không bị cắt
	mid.add_child(preview)
	var nav := UI.hbox(4)
	mid.add_child(nav)
	nav.add_child(UI.btn("◀", _cycle_view.bind(-1), 36, 36))
	view_title = UI.field_label("", 16, 0, Pal.UI_TITLE)
	view_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	view_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	view_title.clip_text = true
	nav.add_child(view_title)
	nav.add_child(UI.btn("▶", _cycle_view.bind(1), 36, 36))
	view_sub = Button.new()
	view_sub.flat = true
	view_sub.clip_text = true
	view_sub.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS  # tên đồ dài → "…" thay vì cắt cụt
	view_sub.focus_mode = Control.FOCUS_NONE
	view_sub.add_theme_font_size_override("font_size", 14)
	view_sub.custom_minimum_size = Vector2(0, 28)
	view_sub.pressed.connect(_swap_set_weapon)
	mid.add_child(view_sub)
	var rest: Array = DOLL_RIGHT.duplicate()
	for s in G.EQUIP_SLOTS:
		if not (s in DOLL_LEFT) and not (s in rest):
			rest.append(s)
	doll.add_child(_slot_col(rest))
	stats_box = UI.rich("")
	left.add_child(stats_box)
	# phải: số ô + tự lượm, túi, chi tiết, nút
	var right := UI.vbox(8)
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(right)
	var top := UI.hbox(8)
	right.add_child(top)
	bag_count = UI.field_label("", 16, 0, Pal.UI_TEXT_DIM)
	top.add_child(bag_count)
	top.add_child(UI.spacer())
	var loot_cb := CheckBox.new()
	loot_cb.text = "Tự lượm đồ rớt"
	loot_cb.tooltip_text = "Tắt: đồ quái rớt nằm dưới đất 2 phút, chạm vào để nhặt"
	loot_cb.add_theme_font_size_override("font_size", 16)
	loot_cb.button_pressed = bool(G.me.get("auto_loot", true))
	loot_cb.toggled.connect(func(v): Net.send("auto_loot", {"on": v}))
	top.add_child(loot_cb)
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


func _slot_col(slots: Array) -> VBoxContainer:
	var v := UI.vbox(4)
	for s in slots:
		var sl := ItemSlot.new(null, G.EQUIP_NAMES.get(s, s))
		sl.custom_minimum_size = Vector2(SLOT_PX, SLOT_PX)
		sl.pressed.connect(_select.bind("equip", s))
		v.add_child(sl)
		equip_slots[s] = sl
	return v


func _select(kind: String, key) -> void:
	sel_kind = kind
	sel_key = key
	_confirm_drop = false
	view_set = 0  # chọn đồ → về chế độ mặc thử / đang mặc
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
	# ô đích của món đang chọn trong túi (viền xanh: "mặc vào sẽ nằm ở đây")
	var target := ""
	var sst = _sel_stack() if sel_kind == "bag" else null
	if sst is Dictionary:
		target = str(G.item_def(sst.get("item", "")).get("kind", ""))
	for s in equip_slots:
		equip_slots[s].set_stack(eq.get(s, null))
		equip_slots[s].selected = (sel_kind == "equip" and sel_key == s)
		equip_slots[s].hint = (s == target)
	var b := G.bag()
	var n: int = max(60, b.size())
	while bag_slots.size() < n:
		var sl := ItemSlot.new()
		sl.pressed.connect(_select.bind("bag", bag_slots.size()))
		bag_grid.add_child(sl)
		bag_slots.append(sl)
	var used := 0
	for i in bag_slots.size():
		var st = b[i] if i < b.size() else null
		if st is Dictionary:
			used += 1
		bag_slots[i].set_stack(st)
		bag_slots[i].selected = (sel_kind == "bag" and int(sel_key if sel_key != null else -1) == i)
		bag_slots[i].queue_redraw()
	for s in equip_slots:
		equip_slots[s].queue_redraw()
	bag_count.text = "Hành trang %d/%d" % [used, n]
	bag_count.add_theme_color_override("font_color", Pal.UI_BAD if used >= n else Pal.UI_TEXT_DIM)
	var st := G.stats()
	var lines: Array = []
	lines.append("[b][color=#FFD34D]Lực chiến: %d[/color][/b]" % int(G.me.get("power", 0)))
	lines.append("Cấp %d · %s" % [int(G.me.get("lv", 1)), str(G.defs.get("classes", {}).get(str(G.me.get("cls", "")), {}).get("name", ""))])
	var cells := ""
	for k in ["atk", "def", "hp", "mp", "crit", "spd"]:
		cells += "[cell]%s: %d    [/cell]" % [G.STAT_NAMES[k], int(st.get(k, 0))]
	lines.append("[table=2]%s[/table]" % cells)
	lines.append("[color=#FFD34D]Vàng: %d[/color]" % int(G.me.get("gold", 0)))
	stats_box.text = "\n".join(lines)
	_update_view()
	_refresh_detail()


# ------------------------------------------------------------------ hình nhân: đang mặc / mặc thử / xem bộ

func _cycle_view(step: int) -> void:
	view_set = posmod(view_set + step, G.PHAM_NAMES.size())
	_update_view()


## Loại vũ khí khi xem bộ: đã chọn ⇄ → theo vũ khí đang cầm (nếu cùng hệ) → loại A của hệ.
func _set_wtype(cls: String) -> String:
	var types: Array = G.WEAPON_TYPES.get(cls, ["dao", "thuong"])
	if set_wtype in types:
		return set_wtype
	var w = G.equip().get("weapon", null)
	if w is Dictionary:
		var wt := str(G.item_def(w.get("item", "")).get("wtype", ""))
		if wt in types:
			return wt
	return str(types[0])


func _swap_set_weapon() -> void:
	if view_set <= 0:
		return
	var cls := str(G.me.get("cls", "chien"))
	var types: Array = G.WEAPON_TYPES.get(cls, ["dao", "thuong"])
	set_wtype = str(types[1]) if _set_wtype(cls) == str(types[0]) else str(types[0])
	_update_view()


func _set_sub(text: String, col: Color, clickable: bool) -> void:
	view_sub.text = text
	view_sub.disabled = not clickable
	view_sub.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND if clickable else Control.CURSOR_ARROW
	for k in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_disabled_color"]:
		view_sub.add_theme_color_override(k, col)


func _update_view() -> void:
	if preview == null:
		return
	var cls := str(G.me.get("cls", "chien"))
	var gender := str(G.me.get("gender", "nam"))
	var eq := G.equip()
	var cur := G.visual_gear(eq)
	view_title.add_theme_color_override("font_color", Pal.UI_TITLE)
	if view_set > 0:
		var p := view_set
		var wt := _set_wtype(cls)
		preview.show_gear(cls, gender, {"w": "%s_p%d" % [wt, p], "a": p, "h": p, "c": p})
		view_title.text = "Bộ %s" % G.PHAM_NAMES[p]
		var lv: Array = G.PHAM_LV[p]
		var ok := int(G.me.get("lv", 1)) >= int(lv[0])
		_set_sub("Cấp %d–%d · %s ⇄" % [int(lv[0]), int(lv[1]), str(G.WEAPON_TYPE_NAMES.get(wt, wt))],
			Pal.UI_TEXT if ok else Pal.UI_BAD, true)
		return
	var st = _sel_stack() if sel_kind == "bag" else null
	var d := G.item_def(st.get("item", "")) if st is Dictionary else {}
	var kind := str(d.get("kind", ""))
	if not (st is Dictionary) or not G.is_equip_kind(kind):
		view_title.text = "Đang mặc"
		preview.show_gear(cls, gender, cur)
		_set_sub("Chạm hình để xoay", Pal.UI_TEXT_DIM, false)
		return
	view_title.text = "Mặc thử"
	var iname := G.item_name(st.get("item", ""))
	if d.get("cls") is String and str(d.cls) != "" and str(d.cls) != cls:
		preview.show_gear(cls, gender, cur)
		_set_sub("Khác hệ, không mặc được", Pal.UI_BAD, false)
		return
	var eq2 := eq.duplicate()
	eq2[kind] = st
	var g2 := G.visual_gear(eq2)
	preview.show_gear(cls, gender, g2)
	if not (kind in G.VISUAL_SLOTS):
		_set_sub("%s · không hiện trên người" % str(G.EQUIP_NAMES.get(kind, kind)), Pal.UI_TEXT_DIM, false)
	elif int(d.get("tier", 0)) <= 0:
		_set_sub("Đồ thường · không đổi hình", Pal.UI_TEXT_DIM, false)
	elif int(g2.get("a", 0)) <= 0:
		# GearDraw chỉ ghép lớp khi đang mặc giáp phẩm; chưa có thì mũ / vũ khí / áo choàng chưa hiện
		_set_sub("Mặc giáp phẩm mới thấy món này", Pal.UI_TEXT_DIM, false)
	else:
		_set_sub(iname, G.item_color(st.get("item", "")), false)


## "So với đang mặc": chênh lệch chỉ số (đã tính cường hoá) giữa món trong túi và món cùng ô đang mặc.
func _compare_text(st, kind: String) -> String:
	var cur = G.equip().get(kind, null)
	var head := "So với đang mặc" if cur is Dictionary else "Ô %s đang trống" % str(G.EQUIP_NAMES.get(kind, kind))
	var a := G.stack_stats(st)
	var b := G.stack_stats(cur)  # ô trống → {} → mọi chỉ số đều là cộng thêm
	var parts: Array = []
	for k in G.STAT_NAMES:
		var dv := float(a.get(k, 0)) - float(b.get(k, 0))
		if absf(dv) < 0.05:
			continue
		var v := ("%.1f" % absf(dv)) if k == "crit" else str(int(round(absf(dv))))
		parts.append("[color=#%s]%s %s%s[/color]" % [INK_UP if dv > 0 else INK_DOWN, G.STAT_NAMES[k], "+" if dv > 0 else "−", v])
	if parts.is_empty():
		return head + ": chỉ số như nhau"
	return head + ": " + " · ".join(parts)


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
	var d := G.item_def(stck.get("item", ""))
	var kind := str(d.get("kind", ""))
	if sel_kind == "bag" and G.is_equip_kind(kind):
		txt += "\n" + _compare_text(stck, kind)
	detail.text = txt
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
			# dòng này nằm dưới khung giấy, trên nền gỗ tối → chữ sáng (nâu đậm gần như không đọc được)
			var note := UI.label("Vũ khí chỉ đổi được bằng cách trang bị vũ khí khác", 14, Pal.UI_TEXT_DIM)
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
