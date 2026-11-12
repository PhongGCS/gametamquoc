extends "res://scripts/ui/base_panel.gd"
## Hội thoại Sử Ký (T7): nhiều người nói, mỗi câu có chân dung + tên, bấm để sang câu.
## Chế độ "choose": câu hỏi + các lựa chọn (defs.su_ky.choices) → `quest_choose`; sai thì hiện `explain`, chọn lại.

var mode := "story"  # story | choose
var data: Dictionary = {}  # story: gói quest_story; choose: {quest}
var lines: Array = []
var idx := 0
var year := 0

var portrait_rect: TextureRect
var portrait_ph: Label
var name_label: Label
var text_box: RichTextLabel
var step_label: Label
var next_btn: Button
var opts_box: VBoxContainer
var explain_box: RichTextLabel


func _fit() -> void:
	var vs := get_viewport_rect().size
	window.custom_minimum_size = Vector2(min(900.0, vs.x - 40), min(440.0, vs.y - 30))


func build() -> void:
	var qid := str(data.get("quest", ""))
	var q := G.quest_def(qid)
	year = int(q.get("year", 0))
	var tag := ""
	if year > 0:
		tag = "  ‹năm %d · %s›" % [year, str(G.QTYPE_NAMES.get(str(q.get("qtype", "")), ""))]
	set_title(str(q.get("name", "Hội thoại")) + tag)
	var h := UI.hbox(16)
	h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(h)
	# chân dung trong khung giấy
	var frame := PanelContainer.new()
	frame.add_theme_stylebox_override("panel", G.paper_box())
	frame.custom_minimum_size = Vector2(200, 250)
	frame.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	h.add_child(frame)
	var stack := Control.new()
	stack.custom_minimum_size = Vector2(180, 230)
	frame.add_child(stack)
	portrait_rect = TextureRect.new()
	portrait_rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	portrait_rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	portrait_rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	stack.add_child(portrait_rect)
	portrait_ph = UI.title("?", 72)
	portrait_ph.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	portrait_ph.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	portrait_ph.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	stack.add_child(portrait_ph)
	var v := UI.vbox(10)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(v)
	name_label = UI.title("", 24)
	v.add_child(name_label)
	var paper := PanelContainer.new()
	paper.add_theme_stylebox_override("panel", G.paper_box())
	paper.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(paper)
	var pv := UI.vbox(8)
	paper.add_child(pv)
	text_box = UI.rich("", true)
	text_box.add_theme_font_size_override("normal_font_size", 20)
	text_box.add_theme_font_size_override("bold_font_size", 20)
	pv.add_child(text_box)
	explain_box = UI.rich("", true)
	explain_box.visible = false
	pv.add_child(explain_box)
	opts_box = UI.vbox(6)
	v.add_child(opts_box)
	var foot := UI.hbox()
	v.add_child(foot)
	step_label = UI.field_label("", 16, 0, Pal.UI_TEXT_DIM)
	foot.add_child(step_label)
	foot.add_child(UI.spacer())
	next_btn = UI.btn("Tiếp ▸", _next, 140)
	foot.add_child(next_btn)
	for c in [frame, paper, text_box, explain_box]:
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	window.gui_input.connect(_on_window_input)
	if mode == "choose":
		_build_choose(q)
	else:
		lines = _story_lines(data, q)
		idx = 0
		_show()


## Câu mở đầu = lời NPC khi trả nhiệm vụ (`text`, có thể dạng "(Tên) lời"), rồi các câu `lines`.
func _story_lines(d: Dictionary, q: Dictionary) -> Array:
	var out: Array = []
	var txt := str(d.get("text", "")).strip_edges()
	if txt != "":
		var sp := str(d.get("portrait", d.get("npc", "")))
		var nm := str(d.get("name", ""))
		if txt.begins_with("(") and txt.find(")") > 0:
			nm = txt.substr(1, txt.find(")") - 1)
			txt = txt.substr(txt.find(")") + 1).strip_edges()
			sp = _code_by_name(nm, sp)
		out.append({"speaker": sp, "name": nm, "text": txt, "portrait": sp})
	var l = d.get("lines", [])
	if l is Array:
		for x in l:
			if x is Dictionary and str(x.get("text", "")) != "":
				out.append(x)
	return out


func _code_by_name(nm: String, fallback: String) -> String:
	for n in G.npcs():
		if str(n.get("name", "")) == nm:
			return str(n.get("id", fallback))
	return fallback


func _set_speaker(code: String, nm: String) -> void:
	name_label.text = nm
	var tx := G.portrait(code, year)
	portrait_rect.texture = tx
	portrait_ph.visible = tx == null
	portrait_ph.text = nm.left(1) if nm != "" else "?"


func _show() -> void:
	if lines.is_empty():
		close()
		return
	var ln: Dictionary = lines[idx]
	_set_speaker(str(ln.get("portrait", ln.get("speaker", ""))), str(ln.get("name", ln.get("speaker", ""))))
	text_box.text = str(ln.get("text", ""))
	step_label.text = "%d / %d" % [idx + 1, lines.size()]
	next_btn.text = "Tiếp ▸" if idx + 1 < lines.size() else "Đóng"


func _next() -> void:
	if mode == "choose":
		close()
		return
	idx += 1
	if idx >= lines.size():
		close()
	else:
		_show()


func _on_window_input(event: InputEvent) -> void:
	# chạm vùng hội thoại cũng sang câu (chế độ story)
	if mode == "story" and event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		_next()
		window.accept_event()


func _build_choose(q: Dictionary) -> void:
	var ch := G.sk_choice(str(q.get("target", "")))
	var npc_id := str(q.get("npc", ""))
	_set_speaker(npc_id, str(G.npc_def(npc_id).get("name", npc_id)))
	text_box.text = "[b]%s[/b]" % str(ch.get("question", "…"))
	step_label.text = "Chọn câu trả lời"
	next_btn.text = "Để sau"
	var opts = ch.get("options", [])
	if opts is Array:
		for i in opts.size():
			var b := UI.btn("%d. %s" % [i + 1, str(opts[i])], _pick.bind(i), 0, 48)
			b.alignment = HORIZONTAL_ALIGNMENT_LEFT
			b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			opts_box.add_child(b)
	G.quest_choose_res.connect(_on_res)


func _pick(i: int) -> void:
	for b in opts_box.get_children():
		b.disabled = true
	Net.send("quest_choose", {"quest": str(data.get("quest", "")), "pick": i})
	opts_box.set_meta("last", i)


func _on_res(d: Dictionary) -> void:
	if str(d.get("quest", "")) != str(data.get("quest", "")) or not is_inside_tree():
		return
	var last := int(opts_box.get_meta("last", -1))
	if d.get("ok", false):
		G.toast.emit("Trả lời đúng!", "good")
		close()
		return
	explain_box.visible = true
	explain_box.text = "[color=#9B2C1F][b]Chưa đúng.[/b][/color] %s" % str(d.get("explain", ""))
	var bs := opts_box.get_children()
	for k in bs.size():
		bs[k].disabled = k == last
