extends "res://scripts/ui/base_panel.gd"
## Bảng kỹ năng của hệ: cấp, cấp mở, mô tả, nâng cấp bằng điểm kỹ năng.

const SkillBarScript := preload("res://scripts/skill_bar.gd")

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
	_build_slots()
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


## Thanh kỹ năng: thứ tự ô 1–4 (▲ đưa lên trước), AUTO từng ô, chế độ chọn mục tiêu — lưu trên server (`skill_bar_set`).
func _build_slots() -> void:
	var bar = G.hud.skill_bar if G.hud else null
	if bar == null:
		return
	list.add_child(UI.title("Thanh kỹ năng · Tự động (AUTO: phím R)", 22))
	var order: Array = bar.slot_skills()
	var auto := {}
	for id in order:
		auto[id] = bar.slot_auto(id)
	for i in order.size():
		var sid: String = order[i]
		var h := UI.hbox(10)
		var nl := UI.label("Ô %d (phím %d): %s" % [i + 1, i + 1, str(G.skill_def(sid).get("name", sid))], 18)
		nl.autowrap_mode = TextServer.AUTOWRAP_OFF
		nl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(nl)
		var up := UI.btn("Lên", func():
			var o := order.duplicate()
			o[i] = o[i - 1]
			o[i - 1] = sid
			bar.set_config(o, auto, bar.mode()), 64, 48)
		up.disabled = i == 0
		h.add_child(up)
		var on: bool = auto[sid]
		h.add_child(UI.btn("AUTO: %s" % ("Bật" if on else "Tắt"), func():
			var a := auto.duplicate()
			a[sid] = not on
			bar.set_config(order, a, bar.mode()), 150, 48))
		list.add_child(h)
	var mh := UI.hbox(6)
	var ml := UI.label("Chọn quái:", 18)
	ml.autowrap_mode = TextServer.AUTOWRAP_OFF
	mh.add_child(ml)
	for m in SkillBarScript.MODE_NAMES:
		var b := UI.btn(("» " if bar.mode() == m else "") + str(SkillBarScript.MODE_NAMES[m]), func(): bar.set_config(order, auto, m), 0, 48)
		mh.add_child(b)
	list.add_child(mh)
	list.add_child(UI.title("Kỹ năng", 22))
