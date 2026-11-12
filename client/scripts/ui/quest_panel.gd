extends "res://scripts/ui/base_panel.gd"
## Sổ nhiệm vụ: nhiệm vụ đang làm và tiến độ. Nhiệm vụ Sử Ký có nhãn năm + loại (Chính sử / Thân binh / Dã sử),
## lọc theo năm và loại (T10); reach / defend / escort có nút "Đi tới" đích, choose có nút "Trả lời".

var list: VBoxContainer
var year_opt: OptionButton
var type_opt: OptionButton
var f_year := 0  # 0 = mọi năm
var f_type := ""  # "" = mọi loại


func build() -> void:
	set_title("Nhiệm vụ")
	var bar := UI.hbox(10)
	body.add_child(bar)
	bar.add_child(UI.field_label("Năm:", 16))
	year_opt = OptionButton.new()
	year_opt.custom_minimum_size = Vector2(150, 44)
	year_opt.item_selected.connect(func(i): f_year = int(year_opt.get_item_metadata(i)); refresh())
	bar.add_child(year_opt)
	bar.add_child(UI.field_label("Loại:", 16))
	type_opt = OptionButton.new()
	type_opt.custom_minimum_size = Vector2(170, 44)
	for k in ["", "chinh_su", "than_binh", "da_su"]:
		type_opt.add_item("Tất cả" if k == "" else str(G.QTYPE_NAMES[k]))
		type_opt.set_item_metadata(type_opt.item_count - 1, k)
	type_opt.item_selected.connect(func(i): f_type = str(type_opt.get_item_metadata(i)); refresh())
	bar.add_child(type_opt)
	list = UI.vbox(6)
	body.add_child(UI.scroll(list))
	G.me_changed.connect(refresh)
	G.quest_escort.connect(func(_d): refresh())
	refresh()


func _fill_years() -> void:
	var years := {}
	for a in G.active_quests():
		if a is Dictionary:
			var y := int(G.quest_def(str(a.get("id", ""))).get("year", 0))
			if y > 0:
				years[y] = true
	var ks := years.keys()
	ks.sort()
	year_opt.clear()
	year_opt.add_item("Tất cả")
	year_opt.set_item_metadata(0, 0)
	for y in ks:
		year_opt.add_item("Năm %d" % y)
		year_opt.set_item_metadata(year_opt.item_count - 1, y)
	if f_year != 0 and not years.has(f_year):
		f_year = 0
	for i in year_opt.item_count:
		if int(year_opt.get_item_metadata(i)) == f_year:
			year_opt.select(i)


func refresh() -> void:
	if not is_inside_tree():
		return
	_fill_years()
	UI.clear(list)
	var rows: Array = []
	for a in G.active_quests():
		if not (a is Dictionary):
			continue
		var q := G.quest_def(str(a.get("id", "")))
		if f_year != 0 and int(q.get("year", 0)) != f_year:
			continue
		if f_type != "" and str(q.get("qtype", "")) != f_type:
			continue
		rows.append(a)
	# Sử Ký theo năm rồi mã; nhiệm vụ cũ (year 0) cuối
	rows.sort_custom(func(x, y):
		var yx := int(G.quest_def(str(x.get("id", ""))).get("year", 0))
		var yy := int(G.quest_def(str(y.get("id", ""))).get("year", 0))
		if yx != yy:
			return (yx if yx > 0 else 9999) < (yy if yy > 0 else 9999)
		return str(x.get("id", "")) < str(y.get("id", "")))
	for a in rows:
		_row(a)
	if list.get_child_count() == 0:
		var msg := "Chưa nhận nhiệm vụ nào. Tìm NPC có dấu \"!\" trên đầu." if G.active_quests().is_empty() else "Không có nhiệm vụ khớp bộ lọc."
		list.add_child(UI.label(msg, 18, Pal.UI_TEXT_DIM))
	var done := G.done_quests()
	if done.size() > 0:
		list.add_child(UI.label("Đã hoàn thành: %d nhiệm vụ" % done.size(), 16, Pal.UI_TEXT_DIM))


func _row(a: Dictionary) -> void:
	var qid := str(a.get("id", ""))
	var q := G.quest_def(qid)
	var npc_id := str(q.get("npc", ""))
	var kind := str(q.get("kind", ""))
	var done: bool = a.get("done", false) == true
	var p := UI.row_panel()
	var h := UI.hbox()
	p.add_child(h)
	var status := "[color=#5FC95F]✔ Đã xong — về gặp %s[/color]" % str(G.npc_def(npc_id).get("name", npc_id)) if done else "[color=#8FD3FF]%s[/color]" % G.quest_progress_text(qid)
	h.add_child(UI.rich("%s[b]%s[/b]\n%s\n%s\n[color=#FFD34D]Thưởng: %s[/color]" % [tag_bb(q), str(q.get("name", qid)), str(q.get("desc", "")), status, G.reward_text(q)]))
	var bv := UI.vbox(6)
	h.add_child(bv)
	if not done and kind == "choose":
		bv.add_child(UI.btn("Trả lời", _choose.bind(qid), 110))
	if not done and kind in ["reach", "defend", "escort"] and not G.sk_goal(qid).is_empty():
		bv.add_child(UI.btn("Đi tới", _goto_goal.bind(qid), 110))
	else:
		var target_npc := npc_id
		if kind == "talk" and not done:
			target_npc = str(q.get("target", npc_id))
		if target_npc != "" and not G.npc_def(target_npc).is_empty():
			bv.add_child(UI.btn("Đi tới", _goto.bind(target_npc), 110))
	list.add_child(p)


## Nhãn "[năm 184 · Chính sử]" (BBCode) cho nhiệm vụ Sử Ký; rỗng với nhiệm vụ cũ.
static func tag_bb(q: Dictionary) -> String:
	var y := int(q.get("year", 0))
	if y <= 0:
		return ""
	var t := str(q.get("qtype", ""))
	var s := "[color=#B9A27E]Năm %d[/color]" % y
	if G.QTYPE_NAMES.has(t):
		s += " · [color=%s]%s[/color]" % [G.QTYPE_COLORS[t], G.QTYPE_NAMES[t]]
	return s + "  "


func _goto(npc_id: String) -> void:
	if G.world:
		G.world.go_to_npc(npc_id)
	close()


func _goto_goal(qid: String) -> void:
	if G.world:
		G.world.go_to_quest_goal(qid)
	close()


func _choose(qid: String) -> void:
	if G.hud:
		G.hud.open_panel("choose", {"quest": qid})
