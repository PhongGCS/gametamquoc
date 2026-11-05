extends VBoxContainer
## Lò rèn: "craft" (đúc theo công thức) hoặc "enhance" (cường hóa +1..+max).

const ItemSlot := preload("res://scripts/ui/item_slot.gd")

var mode := "craft"
var list: VBoxContainer
var info: RichTextLabel
var go_btn: Button
var sel = null  # enhance: int (ô túi) hoặc String (ô trang bị)


func _init(m := "craft") -> void:
	mode = m
	size_flags_vertical = Control.SIZE_EXPAND_FILL


func _ready() -> void:
	if mode == "craft":
		list = UI.vbox(6)
		add_child(UI.scroll(list))
	else:
		var h := UI.hbox(12)
		h.size_flags_vertical = Control.SIZE_EXPAND_FILL
		add_child(h)
		list = UI.vbox(6)
		var sc := UI.scroll(list)
		h.add_child(sc)
		var right := UI.vbox()
		right.custom_minimum_size = Vector2(360, 0)
		h.add_child(right)
		info = UI.rich("Chọn trang bị để cường hóa.")
		right.add_child(info)
		go_btn = UI.btn("Cường hóa", _enhance, 200, 60)
		right.add_child(go_btn)
	refresh()


func refresh() -> void:
	if list == null:
		return
	if mode == "craft":
		_refresh_craft()
	else:
		_refresh_enhance()


func _refresh_craft() -> void:
	UI.clear(list)
	var recipes = G.defs.get("recipes", [])
	if not (recipes is Array):
		return
	var lv := int(G.me.get("lv", 1))
	var gold := int(G.me.get("gold", 0))
	for r in recipes:
		if not (r is Dictionary):
			continue
		var p := UI.row_panel()
		var h := UI.hbox(12)
		p.add_child(h)
		var out := str(r.get("out", ""))
		h.add_child(ItemSlot.new({"item": out, "qty": int(r.get("qty", 1)), "plus": 0}))
		var ok := lv >= int(r.get("lv", 1)) and gold >= int(r.get("gold", 0))
		var parts: Array = []
		var need = r.get("need", [])
		if need is Array:
			for n in need:
				if n is Array and n.size() >= 2:
					var have := G.count_item(n[0])
					var enough := have >= int(n[1])
					ok = ok and enough
					parts.append("[color=%s]%s %d/%d[/color]" % ["#5FC95F" if enough else "#D9433A", G.item_name(n[0]), have, int(n[1])])
		var bb := "[b][color=#%s]%s[/color][/b]%s\n%s\n[color=#FFD34D]%d vàng[/color]%s" % [
			G.item_color(out).to_html(false), G.item_name(out), (" x%d" % int(r.get("qty", 1))) if int(r.get("qty", 1)) > 1 else "",
			" · ".join(parts), int(r.get("gold", 0)),
			("  [color=#D9433A]Cần cấp %d[/color]" % int(r.get("lv", 1))) if lv < int(r.get("lv", 1)) else ""]
		h.add_child(UI.rich(bb))
		var rid := str(r.get("id", ""))
		var b := UI.btn("Đúc", func(): Net.send("craft", {"recipe": rid}), 110)
		b.disabled = not ok
		h.add_child(b)
		list.add_child(p)


func _candidates() -> Array:
	var out: Array = []
	var eq := G.equip()
	for s in G.EQUIP_SLOTS:
		if s != "mount" and eq.get(s) is Dictionary:
			out.append([s, eq[s]])
	var b := G.bag()
	for i in b.size():
		var st = b[i]
		if st is Dictionary:
			var k := str(G.item_def(st.get("item", "")).get("kind", ""))
			if G.is_equip_kind(k) and k != "mount":
				out.append([i, st])
	return out


func _refresh_enhance() -> void:
	UI.clear(list)
	var cands := _candidates()
	var sel_st = null
	for c in cands:
		var key = c[0]
		var st: Dictionary = c[1]
		var p := UI.row_panel()
		var h := UI.hbox(10)
		p.add_child(h)
		var sl := ItemSlot.new(st)
		sl.selected = (typeof(sel) == typeof(key) and sel == key)
		if sl.selected:
			sel_st = st
		sl.pressed.connect(func(): sel = key; refresh())
		h.add_child(sl)
		var where := "Đang mặc · " + str(G.EQUIP_NAMES.get(key, "")) if key is String else "Trong túi"
		h.add_child(UI.rich("[b]%s[/b]\n[color=#B9A27E]%s[/color]" % [G.stack_label(st), where]))
		var pick := UI.btn("Chọn", func(): sel = key; refresh(), 90)
		h.add_child(pick)
		list.add_child(p)
	if cands.is_empty():
		list.add_child(UI.label("Không có trang bị nào.", 18, Pal.UI_TEXT_DIM))
	_refresh_info(sel_st)


func _refresh_info(st) -> void:
	if not (st is Dictionary):
		info.text = "Chọn trang bị để cường hóa."
		go_btn.disabled = true
		return
	var en = G.defs.get("enhance", {})
	if not (en is Dictionary):
		en = {}
	var plus := int(st.get("plus", 0))
	var mx := int(en.get("max", 10))
	if plus >= mx:
		info.text = "%s\n\n[color=#FFD34D]Đã đạt cường hóa tối đa +%d.[/color]" % [G.item_detail_text(st), mx]
		go_btn.disabled = true
		return
	var rates = en.get("rates", [])
	var golds = en.get("gold", [])
	var rate := int(rates[plus]) if rates is Array and plus < rates.size() else 0
	var cost := int(golds[plus]) if golds is Array and plus < golds.size() else 0
	var stone := str(en.get("stone", ""))
	if plus >= int(en.get("high_from", 999)) and str(en.get("stone_high", "")) != "":
		stone = str(en.get("stone_high"))
	var have := G.count_item(stone)
	var gold := int(G.me.get("gold", 0))
	var bb := G.item_detail_text(st)
	bb += "\n\n[b]+%d → +%d[/b]" % [plus, plus + 1]
	bb += "\nTỉ lệ thành công: [color=#FFD34D]%d%%[/color]" % rate
	bb += "\nCần: [color=%s]%s %d/1[/color] · [color=%s]%d vàng[/color]" % [
		"#5FC95F" if have >= 1 else "#D9433A", G.item_name(stone), have,
		"#5FC95F" if gold >= cost else "#D9433A", cost]
	if plus >= 5:
		bb += "\n[color=#D9433A]Thất bại sẽ bị giảm 1 cấp cường hóa.[/color]"
	info.text = bb
	go_btn.disabled = have < 1 or gold < cost


func _enhance() -> void:
	if sel == null:
		return
	if sel is String:
		Net.send("enhance", {"slot": sel})
	else:
		Net.send("enhance", {"slot": int(sel)})
