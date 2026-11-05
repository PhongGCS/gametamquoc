extends "res://scripts/ui/base_panel.gd"
## Sổ nhiệm vụ: nhiệm vụ đang làm và tiến độ.

var list: VBoxContainer


func build() -> void:
	set_title("Nhiệm vụ")
	list = UI.vbox(6)
	body.add_child(UI.scroll(list))
	G.me_changed.connect(refresh)
	refresh()


func refresh() -> void:
	if not is_inside_tree():
		return
	UI.clear(list)
	for a in G.active_quests():
		if not (a is Dictionary):
			continue
		var qid := str(a.get("id", ""))
		var q := G.quest_def(qid)
		var npc_id := str(q.get("npc", ""))
		var p := UI.row_panel()
		var h := UI.hbox()
		p.add_child(h)
		var status := "[color=#5FC95F]✔ Đã xong — về gặp %s[/color]" % str(G.npc_def(npc_id).get("name", npc_id)) if a.get("done", false) else "[color=#8FD3FF]%s[/color]" % G.quest_progress_text(qid)
		h.add_child(UI.rich("[b]%s[/b]\n%s\n%s\n[color=#FFD34D]Thưởng: %s[/color]" % [str(q.get("name", qid)), str(q.get("desc", "")), status, G.reward_text(q)]))
		var target_npc := npc_id
		if str(q.get("kind", "")) == "talk" and not a.get("done", false):
			target_npc = str(q.get("target", npc_id))
		if target_npc != "" and not G.npc_def(target_npc).is_empty():
			h.add_child(UI.btn("Đi tới", _goto.bind(target_npc), 110))
		list.add_child(p)
	if list.get_child_count() == 0:
		list.add_child(UI.label("Chưa nhận nhiệm vụ nào. Tìm NPC có dấu \"!\" trên đầu.", 18, Pal.UI_TEXT_DIM))
	var done := G.done_quests()
	if done.size() > 0:
		list.add_child(UI.label("Đã hoàn thành: %d nhiệm vụ" % done.size(), 16, Pal.UI_TEXT_DIM))


func _goto(npc_id: String) -> void:
	if G.world:
		G.world.go_to_npc(npc_id)
	close()
