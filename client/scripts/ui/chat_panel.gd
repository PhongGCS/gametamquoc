extends "res://scripts/ui/base_panel.gd"
## Chat: kênh gần / thế giới / bang / riêng (nhắn riêng), 50 tin gần nhất.
## Lệnh: `/w <tên> <nội dung>` nhắn riêng, `/r <nội dung>` trả lời người vừa nhắn mình.
## Chạm tên trong dòng chat → nhắn riêng người đó.

const PM_COLOR := "#F59BE0"

var log_box: RichTextLabel
var input: LineEdit
var to_input: LineEdit
var ch := "near"
var ch_btns: Dictionary = {}
var pm_to := ""  # hud.open_panel("chat", tên) → mở sẵn tab Riêng tới người này


func build() -> void:
	set_title("Trò chuyện")
	var th := UI.hbox()
	body.add_child(th)
	for c in [["near", "Gần"], ["world", "Thế giới"], ["guild", "Bang hội"], ["pm", "Riêng"]]:
		var b := UI.btn(c[1], _set_ch.bind(c[0]), 110)
		b.toggle_mode = true
		th.add_child(b)
		ch_btns[c[0]] = b
	log_box = RichTextLabel.new()
	log_box.bbcode_enabled = true
	log_box.scroll_following = true
	log_box.meta_underlined = false
	log_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	log_box.meta_clicked.connect(func(meta): start_pm(str(meta)))
	body.add_child(log_box)
	UI.drag_scroll(log_box)
	var h := UI.hbox()
	body.add_child(h)
	to_input = LineEdit.new()
	to_input.max_length = 24
	to_input.placeholder_text = "Gửi tới..."
	to_input.custom_minimum_size = Vector2(150, 52)
	h.add_child(to_input)
	input = LineEdit.new()
	input.max_length = 120
	input.placeholder_text = "Nhập tin nhắn... (/w tên nội dung, /r trả lời)"
	input.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	input.custom_minimum_size = Vector2(0, 52)
	input.text_submitted.connect(func(_s): _send())
	h.add_child(input)
	h.add_child(UI.btn("Gửi", _send, 110))
	G.chat_received.connect(func(_m): refresh())
	G.pm_unread = 0
	if pm_to != "":
		start_pm(pm_to)
	else:
		_set_ch("near")


func _set_ch(c: String) -> void:
	ch = c
	for k in ch_btns:
		ch_btns[k].button_pressed = k == c
	if to_input:
		to_input.visible = c == "pm"
		if c == "pm" and to_input.text == "" and G.last_pm_from != "":
			to_input.text = G.last_pm_from
	refresh()


## Mở tab Riêng tới `who` (chạm tên trong chat / nút "Nhắn riêng").
func start_pm(who: String) -> void:
	if who == "" or who == str(G.me.get("name", "")):
		return
	_set_ch("pm")
	to_input.text = who
	input.grab_focus()


static func _esc(s: String) -> String:
	return s.replace("[", "(").replace("]", ")")


static func fmt(m: Dictionary, link := false) -> String:
	var c := str(m.get("ch", "world"))
	var from := str(m.get("from", ""))
	var txt := _esc(str(m.get("text", "")))
	if c == "pm":
		var mine := from == str(G.me.get("name", ""))
		var who := str(m.get("to", "")) if mine else from
		var wl := ("[url=%s]%s[/url]" % [_esc(who), _esc(who)]) if link else _esc(who)
		if mine:
			return "[color=%s][Riêng] Bạn » %s: %s[/color]" % [PM_COLOR, wl, txt]
		return "[color=%s][Riêng] %s: %s[/color]" % [PM_COLOR, wl, txt]
	var tag := "[color=#EAD9B5][Thế giới][/color]"
	match c:
		"guild":
			tag = "[color=#8FD3FF][Bang][/color]"
		"system":
			tag = "[color=#FFD34D][Hệ thống][/color]"
		"near":
			tag = "[color=#B8F08A][Gần][/color]"
	if from == "":
		return "%s %s" % [tag, txt]
	var fl := _esc(from)
	if link and from != "Hệ thống" and from != str(G.me.get("name", "")):
		fl = "[url=%s]%s[/url]" % [fl, fl]
	return "%s [color=#FFD34D]%s[/color]: %s" % [tag, fl, txt]


func refresh() -> void:
	if log_box == null:
		return
	var lines: Array = []
	for m in G.chat_log:
		if not m is Dictionary:
			continue
		var mc := str(m.get("ch", ""))
		# Gần / Thế giới: xem mọi tin; Bang / Riêng: chỉ kênh đó
		if ch == "near" or ch == "world" or mc == ch:
			lines.append(fmt(m, true))
	log_box.text = "\n".join(lines)


func _send() -> void:
	var t := input.text.strip_edges()
	if t == "":
		return
	if t == "/nav" and G.world:
		G.world.toggle_nav_debug()  # lệnh debug tìm đường, chỉ ở client (không gửi server)
		input.text = ""
		return
	var low := t.to_lower()
	if low.begins_with("/w ") or low.begins_with("/r "):
		var who := ""
		var msg := ""
		if low.begins_with("/w "):
			var rest := t.substr(3).strip_edges()
			var sp := rest.find(" ")
			who = rest if sp < 0 else rest.substr(0, sp)
			msg = "" if sp < 0 else rest.substr(sp + 1).strip_edges()
		else:
			who = G.last_pm_from
			msg = t.substr(3).strip_edges()
			if who == "":
				G.toast.emit("Chưa có ai nhắn riêng cho bạn", "info")
				return
		start_pm(who)
		input.text = msg
		if msg == "":
			return
		t = msg
	if ch == "pm":
		var to := to_input.text.strip_edges()
		if to == "":
			G.toast.emit("Nhập tên người nhận", "info")
			to_input.grab_focus()
			return
		Net.send("chat", {"ch": "pm", "to": to, "text": t.substr(0, 120)})
	else:
		Net.send("chat", {"ch": ch, "text": t.substr(0, 120)})
	input.text = ""
