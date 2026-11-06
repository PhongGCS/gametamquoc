extends VBoxContainer
## Trạm dịch: đi nhanh tới map trung tâm của các vùng (defs.travel: [{map, name, min_lv, need_quest}]).
## Vùng chưa mở (thiếu cấp / chưa xong nhiệm vụ) vẫn hiện, nút mờ kèm lý do.

var list: VBoxContainer


func _init() -> void:
	size_flags_vertical = Control.SIZE_EXPAND_FILL


func _ready() -> void:
	list = UI.vbox(8)
	add_child(UI.scroll(list))
	refresh()


func refresh() -> void:
	if list == null:
		return
	for c in list.get_children():
		c.queue_free()
	var lv := int(G.me.get("lv", 1))
	var done := G.done_quests()
	for t in G.defs.get("travel", []):
		if not (t is Dictionary):
			continue
		var to := str(t.get("map", ""))
		var row := UI.hbox(12)
		var name_l := UI.field_label(str(t.get("name", to)), 18)
		name_l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(name_l)
		var why := ""
		if lv < int(t.get("min_lv", 0)):
			why = "Cần cấp %d" % int(t.get("min_lv", 0))
		var q = t.get("need_quest", null)
		if why == "" and q != null and not done.has(str(q)):
			why = "Cần xong \"%s\"" % str(G.defs.get("quests", {}).get(str(q), {}).get("name", q))
		if to == G.map_id():
			why = "Đang ở đây"
		if why != "":
			row.add_child(UI.field_label(why, 16, 0.0, Pal.UI_TEXT_DIM))
		else:
			row.add_child(UI.btn("Đi", func(): Net.send("travel", {"to": to}), 110, 52))
		list.add_child(row)
