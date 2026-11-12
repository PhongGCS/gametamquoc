extends VBoxContainer
## Danh sách nhiệm vụ tại 1 NPC: trả nhiệm vụ / đang làm / nhận mới.

const QuestPanel := preload("res://scripts/ui/quest_panel.gd")

var npc_id := ""
var list: VBoxContainer


func _init(nid := "") -> void:
	npc_id = nid
	size_flags_vertical = Control.SIZE_EXPAND_FILL


func _ready() -> void:
	list = UI.vbox(8)
	add_child(UI.scroll(list))
	refresh()


func refresh() -> void:
	if list == null:
		return
	UI.clear(list)
	var any := false
	for qid in G.turnin_quests(npc_id):
		any = true
		_row(qid, "turnin")
	for qid in G.turnin_quests(npc_id, false):
		if not G.active_entry(qid).get("done", false):
			any = true
			_row(qid, "active")
	for qid in G.available_quests(npc_id):
		any = true
		_row(qid, "new")
	if not any:
		list.add_child(UI.label("Hiện chưa có nhiệm vụ nào cho ngươi.", 18, Pal.UI_TEXT_DIM))


func _row(qid: String, mode: String) -> void:
	var q := G.quest_def(qid)
	var p := UI.row_panel()
	var h := UI.hbox(12)
	p.add_child(h)
	var v := UI.vbox(4)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(v)
	var tag: String = {"turnin": "[color=#5FC95F]✔ Hoàn thành[/color]", "active": "[color=#8FD3FF]Đang làm[/color]", "new": "[color=#FFD34D]! Mới[/color]"}[mode]
	var rep := " [color=#B9A27E](lặp lại)[/color]" if q.get("repeat", false) else ""
	var bb := "%s[b]%s[/b]%s  %s\n%s" % [QuestPanel.tag_bb(q), str(q.get("name", qid)), rep, tag, str(q.get("desc", ""))]
	if mode != "new":
		bb += "\n[color=#8FD3FF]%s[/color]" % G.quest_progress_text(qid)
	else:
		bb += "\n[color=#B9A27E]Mục tiêu: %s[/color]" % G.quest_goal_text(q)
	bb += "\n[color=#FFD34D]Thưởng: %s[/color]" % G.reward_text(q)
	v.add_child(UI.rich(bb))
	match mode:
		"turnin":
			h.add_child(UI.btn("Trả nhiệm vụ", func(): Net.send("quest_turnin", {"quest": qid}), 170))
		"new":
			h.add_child(UI.btn("Nhận", func(): Net.send("quest_accept", {"quest": qid}), 120))
		"active":
			if str(q.get("kind", "")) == "choose" and G.hud:
				h.add_child(UI.btn("Trả lời", func(): G.hud.open_panel("choose", {"quest": qid}), 110))
			h.add_child(UI.btn("Huỷ", func(): Net.send("quest_abandon", {"quest": qid}), 100))
	list.add_child(p)
