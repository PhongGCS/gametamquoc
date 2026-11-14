extends VBoxContainer
## Lò rèn (docs/CHE_TAO.md): "craft" chế đồ theo công thức · "merge" hợp thành nguyên liệu lên cấp ·
## "refine" nâng phẩm chất bằng đá Ngũ Hợp / luyện lại dòng phụ (khoá dòng bằng Ngọc Huyền Minh) ·
## "socket" đục lỗ + khảm Bảo Thạch · "enhance" cường hóa +1..+max (Đá May Mắn, Bảo Hiểm).

const ItemSlot := preload("res://scripts/ui/item_slot.gd")

var mode := "craft"
var list: VBoxContainer
var info: RichTextLabel
var go_btn: Button
var alt_btn: Button  # refine: luyện lại
var sel = null  # enhance / refine: int (ô túi) hoặc String (ô trang bị)
var pham := 0  # craft: phẩm đang lọc (0 = theo cấp mình); 7 = đồ cũ / thuốc
var filter_row: HBoxContainer
var extra: VBoxContainer  # điều khiển phụ dưới mô tả (ô chọn, lỗ khảm)
var use_luck := false
var use_insure := false
var locks := {}  # refine: chỉ số dòng phụ đang khoá
var _sel_prev = null


func _init(m := "craft") -> void:
	mode = m
	size_flags_vertical = Control.SIZE_EXPAND_FILL


func _ready() -> void:
	if mode == "craft" or mode == "merge":
		if mode == "craft":
			filter_row = UI.hbox(6)
			add_child(filter_row)
		else:
			add_child(UI.label("Hợp 3 / 4 / 5 viên cùng loại cùng cấp → 1 viên cấp trên (thành công 50 / 70 / 100 %, trượt mất nguyên liệu).", 15, Pal.UI_TEXT_DIM))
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
		info = UI.rich("Chọn trang bị.")
		right.add_child(UI.scroll(info))
		extra = UI.vbox(4)
		right.add_child(extra)
		var bh := UI.hbox(8)
		right.add_child(bh)
		var labels := {"enhance": "Cường hóa", "refine": "Nâng phẩm chất", "socket": "Đục lỗ"}
		var acts := {"enhance": _enhance, "refine": _refine.bind(false), "socket": _socket}
		go_btn = UI.btn(labels[mode], acts[mode], 190, 60)
		bh.add_child(go_btn)
		if mode == "refine":
			alt_btn = UI.btn("Luyện lại", _refine.bind(true), 150, 60)
			alt_btn.tooltip_text = "Tung lại cấp phẩm + dòng phụ, giữ phẩm chất (tốn đá của phẩm chất hiện tại)"
			bh.add_child(alt_btn)
	refresh()


func refresh() -> void:
	if list == null:
		return
	match mode:
		"craft":
			_refresh_craft()
		"merge":
			_refresh_merge()
		"refine", "socket":
			_refresh_refine()
		_:
			_refresh_enhance()


# ------------------------------------------------------------------ chế đồ

func _my_pham() -> int:
	var lv := int(G.me.get("lv", 1))
	for p in range(G.PHAM_LV.size() - 1, 0, -1):
		if lv >= int(G.PHAM_LV[p][0]):
			return p
	return 1


## Phẩm của công thức (theo món ra); 7 = đồ cũ / thuốc / thú cưỡi.
func _recipe_pham(r: Dictionary) -> int:
	var d := G.item_def(r.get("out", ""))
	var t := int(d.get("tier", 0))
	return t if t > 0 and G.is_equip_kind(str(d.get("kind", ""))) else 7


func _refresh_craft() -> void:
	if pham == 0:
		pham = _my_pham()
	UI.clear(filter_row)
	for p in range(1, 8):
		var b := UI.btn("P%d" % p if p < 7 else "Khác", func(): pham = p; refresh(), 64, 40)
		b.toggle_mode = true
		b.button_pressed = p == pham
		b.tooltip_text = ("Phẩm %s · cấp %d–%d" % [G.PHAM_NAMES[p], int(G.PHAM_LV[p][0]), int(G.PHAM_LV[p][1])]) if p < 7 else "Đồ cũ, thuốc, thú cưỡi"
		filter_row.add_child(b)
	UI.clear(list)
	var recipes = G.defs.get("recipes", [])
	if not (recipes is Array):
		return
	var lv := int(G.me.get("lv", 1))
	var gold := int(G.me.get("gold", 0))
	var cls := str(G.me.get("cls", ""))
	var rows: Array = []
	for r in recipes:
		if not (r is Dictionary) or _recipe_pham(r) != pham:
			continue
		var c = G.item_def(r.get("out", "")).get("cls", null)
		if c is String and c != "" and c != cls:
			continue  # chỉ hiện đồ hệ mình (+ đồ mọi hệ)
		rows.append(r)
	rows.sort_custom(func(x, y): return int(x.get("lv", 1)) < int(y.get("lv", 1)))
	for r in rows:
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
		var bb := "[b][color=#%s]%s[/color][/b]%s  [color=#B9A27E]cấp %d[/color]\n%s\n[color=#FFD34D]%d vàng[/color]%s" % [
			G.item_color(out).to_html(false), G.item_name(out), (" x%d" % int(r.get("qty", 1))) if int(r.get("qty", 1)) > 1 else "",
			int(r.get("lv", 1)), " · ".join(parts), int(r.get("gold", 0)),
			("  [color=#D9433A]Cần cấp %d[/color]" % int(r.get("lv", 1))) if lv < int(r.get("lv", 1)) else ""]
		h.add_child(UI.rich(bb))
		var rid := str(r.get("id", ""))
		var b := UI.btn("Chế", func(): Net.send("craft", {"recipe": rid}), 110)
		b.disabled = not ok
		h.add_child(b)
		list.add_child(p)
	if rows.is_empty():
		list.add_child(UI.label("Không có công thức.", 18, Pal.UI_TEXT_DIM))


# ------------------------------------------------------------------ hợp thành

func _refresh_merge() -> void:
	UI.clear(list)
	var cr = G.defs.get("craft", {})
	var fams = cr.get("families", []) if cr is Dictionary else []
	var rates: Array = cr.get("merge", [[3, 50], [4, 70], [5, 100]]) if cr is Dictionary else []
	var any := false
	for f in fams:
		var tiers: Array = f.get("tiers", [])
		for t in range(tiers.size() - 1):  # cấp cao nhất không hợp được nữa
			var id := str(tiers[t])
			var have := G.count_item(id)
			if have <= 0:
				continue
			any = true
			var p := UI.row_panel()
			var h := UI.hbox(10)
			p.add_child(h)
			h.add_child(ItemSlot.new({"item": id, "qty": have, "plus": 0}))
			h.add_child(UI.rich("[b]%s[/b] · có %d\n[color=#B9A27E]→ %s[/color]" % [G.item_name(id), have, G.item_name(tiers[t + 1])]))
			for mr in rates:
				var n := int(mr[0])
				var b := UI.btn("Hợp %d (%d%%)" % [n, int(mr[1])], func(): Net.send("merge", {"item": id, "n": n}), 130)
				b.disabled = have < n
				h.add_child(b)
			list.add_child(p)
	if not any:
		list.add_child(UI.label("Chưa có nguyên liệu sơ cấp (Gỗ, Sắt, Vải, Da Mềm, Ngọc) để hợp thành.", 18, Pal.UI_TEXT_DIM))


# ------------------------------------------------------------------ nâng phẩm chất

func _refresh_refine() -> void:
	UI.clear(list)
	var sel_st = null
	var cands := _candidates()
	for c in cands:
		var key = c[0]
		var st: Dictionary = c[1]
		if int(G.item_def(st.get("item", "")).get("tier", 0)) <= 0:
			continue  # đồ cũ không có phẩm → không nâng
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
		h.add_child(UI.rich("[b][color=#%s]%s[/color][/b]\n[color=#B9A27E]%s · %s[/color]" % [
			G.stack_color(st).to_html(false), G.stack_label(st), G.quality_label(st), where]))
		h.add_child(UI.btn("Chọn", func(): sel = key; refresh(), 90))
		list.add_child(p)
	if list.get_child_count() == 0:
		list.add_child(UI.label("Chưa có trang bị chế tạo nào.", 18, Pal.UI_TEXT_DIM))
	if typeof(sel) != typeof(_sel_prev) or sel != _sel_prev:
		locks.clear()
		_sel_prev = sel
	UI.clear(extra)
	if mode == "socket":
		_socket_info(sel_st)
	else:
		_refine_info(sel_st)


func _refine_info(st) -> void:
	go_btn.disabled = true
	alt_btn.disabled = true
	if not (st is Dictionary):
		info.text = "Chọn trang bị để nâng phẩm chất.\n\nTrắng → Xanh: Đá Ngũ Hợp\nXanh → Cam: Đá Ngũ Hợp Cao Cấp\nCam → Hoàn Mỹ: Đá Ngũ Hợp Tinh Khiết\n\nMỗi lần cần số đá bằng phẩm của đồ (P1 = 1 viên … P6 = 6 viên)."
		return
	var cr: Dictionary = G.defs.get("craft", {})
	var q := int(st.get("q", 0))
	var tier := int(G.item_def(st.get("item", "")).get("tier", 1))
	var stones: Array = cr.get("stones", [])
	var rates: Array = cr.get("refine_rates", [])
	var qn: Array = cr.get("qualities", [])
	var bb := ""  # phần hành động (tỉ lệ, chi phí) lên đầu, chi tiết đồ xuống dưới — khung hẹp vẫn thấy ngay
	if q < 3 and q < stones.size():
		var have := G.count_item(stones[q])
		bb += "\n\n[b]%s → %s[/b] · thành công [color=#FFD34D]%d%%[/color]" % [qn[q], qn[q + 1], int(rates[q])]
		bb += "\nCần: [color=%s]%s %d/%d[/color] (trượt chỉ mất đá)" % ["#5FC95F" if have >= tier else "#D9433A", G.item_name(stones[q]), have, tier]
		go_btn.disabled = have < tier
	else:
		bb += "\n\n[color=#FFD34D]Đã đạt phẩm chất cao nhất.[/color]"
	if q >= 1:
		var have2 := G.count_item(stones[q - 1])
		var lg := str(cr.get("lock_gem", "ngoc_huyen_minh"))
		var hl := G.count_item(lg)
		bb += "\nLuyện lại (giữ %s, tung lại dòng phụ): [color=%s]%s %d/%d[/color]" % [
			qn[q], "#5FC95F" if have2 >= tier else "#D9433A", G.item_name(stones[q - 1]), have2, tier]
		var aff_l := G.affix_lines(st)
		if not aff_l.is_empty():
			extra.add_child(UI.label("Khoá dòng khi luyện lại (mỗi dòng 1 %s, có %d):" % [G.item_name(lg), hl], 15, Pal.UI_TEXT_DIM))
			for i in aff_l.size():
				var cb := CheckBox.new()
				cb.text = aff_l[i]
				cb.add_theme_font_size_override("font_size", 15)
				cb.button_pressed = locks.has(i)
				cb.disabled = not locks.has(i) and (locks.size() >= hl or locks.size() >= aff_l.size() - 1)
				var li := i
				cb.toggled.connect(func(on):
					if on:
						locks[li] = true
					else:
						locks.erase(li)
					refresh())
				extra.add_child(cb)
		alt_btn.disabled = have2 < tier or locks.size() > hl
	info.text = bb.strip_edges() + "\n\n" + G.item_detail_text(st)


func _target() -> Dictionary:
	return {"from": "equip", "slot": sel} if sel is String else {"from": "bag", "slot": int(sel)}


func _refine(reroll: bool) -> void:
	if sel == null:
		return
	var m := _target()
	m["reroll"] = reroll
	if reroll and not locks.is_empty():
		m["lock"] = locks.keys()
	Net.send("refine", m)


# ------------------------------------------------------------------ khảm

func _socket_info(st) -> void:
	go_btn.disabled = true
	if not (st is Dictionary):
		info.text = "Chọn trang bị để đục lỗ và khảm Bảo Thạch.\n\nLỗ 1: Đục Cấp 4 · Lỗ 2: Đục Cấp 5 · Lỗ 3: Đục Cấp 6\nBảo Thạch cộng chỉ số × phẩm của đồ. Khảm đè lên lỗ có ngọc thì ngọc cũ vỡ."
		return
	var cr: Dictionary = G.defs.get("craft", {})
	var sock: Array = st.get("sock", []) if st.get("sock", []) is Array else []
	var chis: Array = cr.get("chisels", [])
	var tier := int(G.item_def(st.get("item", "")).get("tier", 1))
	var bb := ""  # phần hành động (tỉ lệ, chi phí) lên đầu, chi tiết đồ xuống dưới — khung hẹp vẫn thấy ngay
	if sock.size() < chis.size():
		var c := str(chis[sock.size()])
		var have := G.count_item(c)
		bb += "\n\nĐục lỗ thứ %d: [color=%s]%s %d/1[/color]" % [sock.size() + 1, "#5FC95F" if have >= 1 else "#D9433A", G.item_name(c), have]
		go_btn.disabled = have < 1
	else:
		bb += "\n\n[color=#FFD34D]Đã đủ 3 lỗ khảm.[/color]"
	info.text = bb.strip_edges() + "\n\n" + G.item_detail_text(st)
	var gems: Array = cr.get("gems", [])
	for i in sock.size():
		var row := UI.hbox(4)
		row.add_child(UI.field_label("Lỗ %d:" % (i + 1), 15, 52))
		var cur := str(sock[i])
		row.add_child(UI.field_label(G.gem_text(cur, tier) if cur != "" else "trống", 15, 0, Pal.UI_TITLE if cur != "" else Pal.UI_TEXT_DIM))
		extra.add_child(row)
		var gr := HFlowContainer.new()  # nhiều loại ngọc: xuống hàng thay vì kéo giãn cột phải ra ngoài cửa sổ
		gr.add_theme_constant_override("h_separation", 4)
		gr.add_theme_constant_override("v_separation", 4)
		for g in gems:
			var gid := str(g[0])
			var n := G.count_item(gid)
			if n <= 0:
				continue
			var idx := i
			var b := UI.btn("%s (%d)" % [G.item_name(gid).trim_prefix("Bảo Thạch "), n], func():
				var m := _target()
				m["idx"] = idx
				m["gem"] = gid
				Net.send("gem", m), 0, 36)
			b.tooltip_text = G.gem_text(gid, tier)
			gr.add_child(b)
		if gr.get_child_count() > 0:
			extra.add_child(gr)


func _socket() -> void:
	if sel != null:
		Net.send("socket", _target())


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
	UI.clear(extra)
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
	var bb := ""  # phần hành động (tỉ lệ, chi phí) lên đầu, chi tiết đồ xuống dưới — khung hẹp vẫn thấy ngay
	bb += "\n\n[b]+%d → +%d[/b]" % [plus, plus + 1]
	bb += "\nTỉ lệ thành công: [color=#FFD34D]%d%%[/color]" % rate
	bb += "\nCần: [color=%s]%s %d/1[/color] · [color=%s]%d vàng[/color]" % [
		"#5FC95F" if have >= 1 else "#D9433A", G.item_name(stone), have,
		"#5FC95F" if gold >= cost else "#D9433A", cost]
	var cr = G.defs.get("craft", {})
	if cr is Dictionary and cr.has("luck"):
		var ls := str(cr.luck[0])
		var nl := G.count_item(ls)
		var cb := CheckBox.new()
		cb.text = "Dùng %s (+%d%%) · có %d" % [G.item_name(ls), int(cr.luck[1]), nl]
		cb.button_pressed = use_luck and nl > 0
		cb.disabled = nl <= 0
		cb.toggled.connect(func(on): use_luck = on; refresh())
		extra.add_child(cb)
		if use_luck and nl > 0:
			rate = mini(100, rate + int(cr.luck[1]))
			bb = bb.replace("Tỉ lệ thành công: [color=#FFD34D]%d%%" % int(rates[plus]), "Tỉ lệ thành công: [color=#FFD34D]%d%%" % rate)
		if plus >= 5:
			var ins := str(cr.get("insurance", "bao_hiem"))
			var ni := G.count_item(ins)
			var cb2 := CheckBox.new()
			cb2.text = "Dùng %s (thất bại không tụt cấp) · có %d" % [G.item_name(ins), ni]
			cb2.button_pressed = use_insure and ni > 0
			cb2.disabled = ni <= 0
			cb2.toggled.connect(func(on): use_insure = on; refresh())
			extra.add_child(cb2)
	if plus >= 5 and not (use_insure and plus > 5):
		bb += "\n[color=#D9433A]Thất bại sẽ bị giảm 1 cấp cường hóa.[/color]"
	info.text = bb.strip_edges() + "\n\n" + G.item_detail_text(st)
	go_btn.disabled = have < 1 or gold < cost


func _enhance() -> void:
	if sel == null:
		return
	var m := {"slot": sel if sel is String else int(sel)}
	if use_luck:
		m["luck"] = true
	if use_insure:
		m["insure"] = true
	Net.send("enhance", m)
