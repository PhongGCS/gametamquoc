extends "res://scripts/ui/base_panel.gd"
## Bảng kỹ năng của hệ: cấp, cấp mở, mô tả, nâng cấp bằng điểm kỹ năng.

var list: VBoxContainer
var sp_label: Label


func build() -> void:
	set_title("Kỹ năng")
	sp_label = UI.label("", 20, Pal.UI_TITLE)
	body.add_child(sp_label)
	list = UI.vbox(6)
	body.add_child(UI.scroll(list))
	G.me_changed.connect(refresh)
	refresh()


func refresh() -> void:
	if not is_inside_tree():
		return
	var sp := int(G.me.get("sp", 0))
	sp_label.text = "Điểm kỹ năng: %d" % sp
	UI.clear(list)
	var lv := int(G.me.get("lv", 1))
	for id in G.class_skills(str(G.me.get("cls", ""))):
		var sd := G.skill_def(id)
		var slv := G.skill_lv(id)
		var p := UI.row_panel()
		var h := UI.hbox(12)
		p.add_child(h)
		var locked := lv < int(sd.get("unlock", 1))
		var ic := SpriteSheets.skill_icon(id)
		if ic != null:
			var tr := TextureRect.new()
			tr.texture = ic
			tr.custom_minimum_size = Vector2(72, 72)
			tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			if locked:
				tr.modulate = Color(0.45, 0.45, 0.45)
			h.add_child(tr)
		var head := "[b]%s[/b]" % str(sd.get("name", id))
		if sd.get("basic", false):
			head += "  [color=#B9A27E](đánh thường)[/color]"
		elif locked:
			head += "  [color=#D9433A]Mở ở cấp %d[/color]" % int(sd.get("unlock", 1))
		else:
			head += "  [color=#FFD34D]Cấp %d[/color]" % slv
		var meta := "Nội lực %d · Hồi %.1fs · Tầm %d" % [int(sd.get("mp", 0)), float(sd.get("cd", 0)) / 1000.0, int(sd.get("range", 0))]
		if float(sd.get("radius", 0)) > 0:
			meta += " · Bán kính %d" % int(sd.get("radius", 0))
		if float(sd.get("mult", 0)) > 0:
			meta += " · Sát thương x%.1f" % float(sd.get("mult", 0))
		h.add_child(UI.rich("%s\n%s\n[color=#B9A27E]%s[/color]" % [head, str(sd.get("desc", "")), meta]))
		if not sd.get("basic", false):
			var b := UI.btn("+", func(): Net.send("skill_up", {"skill": id}), 64, 64)
			b.disabled = sp <= 0 or locked or slv >= 10
			h.add_child(b)
		list.add_child(p)
