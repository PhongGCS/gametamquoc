extends VBoxContainer
## Bang hội: lập bang, xin vào, quản lý thành viên, duyệt đơn, góp vàng, rời bang.

const RANK_NAMES := {"leader": "Bang chủ", "officer": "Phó bang", "member": "Thành viên"}

var content: VBoxContainer
var name_edit: LineEdit
var donate_edit: LineEdit
var _leave_confirm := false


func _init() -> void:
	size_flags_vertical = Control.SIZE_EXPAND_FILL


func _ready() -> void:
	content = UI.vbox(8)
	add_child(UI.scroll(content))
	Net.send("guild_query")
	refresh()


func refresh() -> void:
	if content == null:
		return
	UI.clear(content)
	var gname = G.me.get("guild", null)
	if gname is String and gname != "" and G.guild_info is Dictionary:
		_my_guild(G.guild_info)
	elif gname is String and gname != "":
		content.add_child(UI.label("Đang tải thông tin bang «%s»..." % gname, 18, Pal.UI_TEXT_DIM))
	else:
		_no_guild()


func _no_guild() -> void:
	var cfg = G.defs.get("guild", {})
	if not (cfg is Dictionary):
		cfg = {}
	content.add_child(UI.title("Lập bang mới", 22))
	content.add_child(UI.label("Yêu cầu cấp %d và %d vàng. Mỗi cấp bang tăng %d%% công và thủ cho cả bang." % [
		int(cfg.get("create_lv", 5)), int(cfg.get("create_gold", 1000)), int(cfg.get("buff_pct", 2))], 16, Pal.UI_TEXT_DIM))
	var h := UI.hbox()
	name_edit = LineEdit.new()
	name_edit.placeholder_text = "Tên bang (2-12 ký tự)"
	name_edit.max_length = 12
	name_edit.custom_minimum_size = Vector2(320, 48)
	h.add_child(name_edit)
	h.add_child(UI.btn("Lập bang", func(): Net.send("guild_create", {"name": name_edit.text.strip_edges()}), 160))
	content.add_child(h)
	content.add_child(UI.title("Danh sách bang", 22))
	if G.guild_list.is_empty():
		content.add_child(UI.label("Chưa có bang nào.", 18, Pal.UI_TEXT_DIM))
	for g in G.guild_list:
		if not (g is Dictionary):
			continue
		var p := UI.row_panel()
		var row := UI.hbox()
		p.add_child(row)
		var mem = g.get("members", 0)
		var mcount: int = mem.size() if mem is Array else int(mem)
		row.add_child(UI.rich("[b]%s[/b]  Cấp %d\n[color=#B9A27E]Bang chủ: %s · %d thành viên[/color]" % [
			str(g.get("name", "")), int(g.get("lv", 1)), str(g.get("leader", "")), mcount]))
		var gn := str(g.get("name", ""))
		row.add_child(UI.btn("Xin vào", func(): Net.send("guild_apply", {"name": gn}), 130))
		content.add_child(p)


func _my_guild(gi: Dictionary) -> void:
	var me_name := str(G.me.get("name", ""))
	var my_rank := "member"
	var members = gi.get("members", [])
	if members is Array:
		for m in members:
			if m is Dictionary and str(m.get("name", "")) == me_name:
				my_rank = str(m.get("rank", "member"))
	var cfg = G.defs.get("guild", {})
	var buff := int(cfg.get("buff_pct", 2)) * int(gi.get("lv", 1)) if cfg is Dictionary else 0
	content.add_child(UI.title("«%s»  Cấp %d" % [str(gi.get("name", "")), int(gi.get("lv", 1))], 24))
	content.add_child(UI.rich("Bang chủ: [b]%s[/b] · Kinh nghiệm bang: %d/%d · Hiệu ứng: [color=#5FC95F]+%d%% công, thủ[/color]\nChức vụ của bạn: [color=#FFD34D]%s[/color]" % [
		str(gi.get("leader", "")), int(gi.get("exp", 0)), int(gi.get("exp_next", 0)), buff, RANK_NAMES.get(my_rank, my_rank)]))
	if str(gi.get("notice", "")) != "":
		content.add_child(UI.paper("[b]Thông báo:[/b] " + str(gi.get("notice", ""))))
	var dh := UI.hbox()
	dh.add_child(UI.field_label("Góp vàng:"))
	donate_edit = UI.num_edit(100)
	dh.add_child(donate_edit)
	dh.add_child(UI.btn("Góp", func(): Net.send("guild_donate", {"gold": max(1, UI.to_int(donate_edit, 0))}), 100))
	dh.add_child(UI.spacer())
	dh.add_child(UI.btn("Chắc chắn rời?" if _leave_confirm else "Rời bang", _leave, 170))
	content.add_child(dh)
	var apps = gi.get("applicants", [])
	if my_rank in ["leader", "officer"] and apps is Array and apps.size() > 0:
		content.add_child(UI.label("Đơn xin vào bang", 18, Pal.UI_TITLE))
		for a in apps:
			var an := str(a.get("name", "")) if a is Dictionary else str(a)
			var row := UI.hbox()
			row.add_child(UI.field_label(an))
			row.add_child(UI.spacer())
			row.add_child(UI.btn("Duyệt", func(): Net.send("guild_accept", {"name": an}), 100))
			row.add_child(UI.btn("Từ chối", func(): Net.send("guild_reject", {"name": an}), 110))
			content.add_child(row)
	content.add_child(UI.label("Thành viên", 18, Pal.UI_TITLE))
	if members is Array:
		for m in members:
			if not (m is Dictionary):
				continue
			var mn := str(m.get("name", ""))
			var rank := str(m.get("rank", "member"))
			var p := UI.row_panel()
			var row2 := UI.hbox()
			p.add_child(row2)
			var dot := "[color=#5FC95F]●[/color]" if m.get("online", false) else "[color=#6E6A62]●[/color]"
			row2.add_child(UI.rich("%s [b]%s[/b]  Lv%d · %s · Cống hiến %d" % [dot, mn, int(m.get("lv", 0)), RANK_NAMES.get(rank, rank), int(m.get("contrib", 0))]))
			if mn != me_name and rank != "leader":
				if my_rank == "leader":
					row2.add_child(UI.btn("Hạ chức" if rank == "officer" else "Phong phó", func(): Net.send("guild_promote", {"name": mn}), 130))
				if my_rank == "leader" or (my_rank == "officer" and rank == "member"):
					row2.add_child(UI.btn("Đuổi", func(): Net.send("guild_kick", {"name": mn}), 90))
			content.add_child(p)


func _leave() -> void:
	if not _leave_confirm:
		_leave_confirm = true
		refresh()
		return
	_leave_confirm = false
	Net.send("guild_leave")
