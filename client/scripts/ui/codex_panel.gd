extends "res://scripts/ui/base_panel.gd"
## Sách Sử Ký (T8): dòng thời gian 184–280 (`codex_list`), trang khoá / mở; trang mở → `codex_page`
## (markdown đơn giản) + tranh res://assets/su_ky/sk_<năm>_*.webp.

const SK_DIR := "res://assets/su_ky/"

var years_box: VBoxContainer
var page_box: VBoxContainer
var cur_id := ""


func build() -> void:
	set_title("Sử Ký  ‹184 – 280›")
	var h := UI.hbox(12)
	h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(h)
	years_box = UI.vbox(4)
	var ys := UI.scroll(years_box)
	ys.custom_minimum_size = Vector2(250, 0)
	ys.size_flags_horizontal = Control.SIZE_FILL
	h.add_child(ys)
	var paper := PanelContainer.new()
	paper.add_theme_stylebox_override("panel", G.paper_box())
	paper.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	paper.size_flags_vertical = Control.SIZE_EXPAND_FILL
	h.add_child(paper)
	page_box = UI.vbox(10)
	paper.add_child(UI.scroll(page_box))
	G.codex_changed.connect(refresh)
	G.codex_page.connect(_on_page)
	refresh()
	_placeholder()
	Net.send("codex_list", {})


## Danh sách trang: codex_list nếu đã nhận, không thì mục lục defs.su_ky.codex + me.codex.
func _pages() -> Array:
	if not G.codex_pages.is_empty():
		return G.codex_pages
	var out: Array = []
	var opened = G.me.get("codex", [])
	var cx = G.su_ky().get("codex", [])
	if cx is Array:
		for c in cx:
			if c is Dictionary:
				var d: Dictionary = c.duplicate()
				d["open"] = opened is Array and opened.has(str(c.get("id", "")))
				out.append(d)
	return out


func refresh() -> void:
	if not is_inside_tree() or years_box == null:
		return
	UI.clear(years_box)
	var pages := _pages()
	pages.sort_custom(func(a, b): return int(a.get("year", 0)) < int(b.get("year", 0)))
	var n_open := 0
	for pg in pages:
		var open: bool = pg.get("open", false) == true
		if open:
			n_open += 1
		var id := str(pg.get("id", ""))
		var b := UI.btn("%d  %s" % [int(pg.get("year", 0)), str(pg.get("title", "")) if open else "· · ·"], _open.bind(id), 0, 44)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		b.disabled = not open
		b.tooltip_text = "" if open else "Chưa mở — làm nhiệm vụ năm %d" % int(pg.get("year", 0))
		if id == cur_id:
			b.add_theme_color_override("font_color", Pal.UI_TITLE)
		years_box.add_child(b)
	years_box.add_child(UI.label("Đã mở %d / %d trang" % [n_open, pages.size()], 15, Pal.UI_TEXT_DIM))


func _placeholder() -> void:
	UI.clear(page_box)
	page_box.add_child(UI.rich("[b]Sử Ký[/b]\nMỗi năm một trang. Hoàn thành nhiệm vụ Sử Ký của năm đó để mở trang và tranh minh hoạ.", true))


func _open(id: String) -> void:
	cur_id = id
	Net.send("codex_page", {"id": id})
	refresh()


func _on_page(d: Dictionary) -> void:
	if not is_inside_tree():
		return
	UI.clear(page_box)
	var year := int(d.get("year", 0))
	var t := UI.title("Năm %d — %s" % [year, str(d.get("title", ""))], 26)
	t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	page_box.add_child(t)
	for img in _images(year):
		var tr := TextureRect.new()
		tr.texture = img
		tr.expand_mode = TextureRect.EXPAND_FIT_WIDTH_PROPORTIONAL
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		tr.custom_minimum_size = Vector2(0, 300)
		tr.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		page_box.add_child(tr)
	page_box.add_child(UI.rich(md_to_bb(str(d.get("text", ""))), true))


## Tranh sk_<năm>_*.webp (bản export có thể chỉ còn tên .import / .remap).
func _images(year: int) -> Array:
	var out: Array = []
	if Assets.on():
		# bản web: tranh nằm ngoài pck (scripts/assets.gd) → danh sách lấy từ remote.json, ảnh tải xong tự hiện
		for p in Assets.list(SK_DIR + "sk_%d_" % year):
			if str(p).ends_with(".webp"):
				out.append(Assets.texture(p))
		return out
	var dir := DirAccess.open(SK_DIR)
	if dir == null:
		return out
	var seen := {}
	for f in dir.get_files():
		var n := f.trim_suffix(".import").trim_suffix(".remap")
		if n.begins_with("sk_%d_" % year) and n.ends_with(".webp") and not seen.has(n):
			seen[n] = true
	var names := seen.keys()
	names.sort()
	for n in names:
		var p: String = SK_DIR + n
		if ResourceLoader.exists(p):
			var tx = load(p)
			if tx is Texture2D:
				out.append(tx)
	return out


## Markdown đơn giản → BBCode: #/##/### tiêu đề, **đậm**, *nghiêng*, "- " gạch đầu dòng, > trích dẫn.
static func md_to_bb(md: String) -> String:
	var out: PackedStringArray = []
	var bold := RegEx.create_from_string("\\*\\*(.+?)\\*\\*")
	var ital := RegEx.create_from_string("(?<![*\\w])\\*(?!\\s)(.+?)\\*(?!\\w)")
	for raw in md.split("\n"):
		var l := raw.strip_edges(false, true).replace("[", "[lb]")
		l = bold.sub(l, "[b]$1[/b]", true)
		l = ital.sub(l, "[i]$1[/i]", true)
		if l.begins_with("### "):
			l = "[b]%s[/b]" % l.substr(4)
		elif l.begins_with("## "):
			l = "[font_size=22][b]%s[/b][/font_size]" % l.substr(3)
		elif l.begins_with("# "):
			l = "[font_size=24][b]%s[/b][/font_size]" % l.substr(2)
		elif l.begins_with("- ") or l.begins_with("* "):
			l = "  • " + l.substr(2)
		elif l.begins_with("> "):
			l = "[i]%s[/i]" % l.substr(2)
		out.append(l)
	return "\n".join(out)
