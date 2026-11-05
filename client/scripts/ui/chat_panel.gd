extends "res://scripts/ui/base_panel.gd"
## Chat: kênh thế giới / bang, 50 tin gần nhất.

var log_box: RichTextLabel
var input: LineEdit
var ch := "world"
var ch_btns: Dictionary = {}


func build() -> void:
	set_title("Trò chuyện")
	var th := UI.hbox()
	body.add_child(th)
	for c in [["world", "Thế giới"], ["guild", "Bang hội"]]:
		var b := UI.btn(c[1], _set_ch.bind(c[0]), 140)
		b.toggle_mode = true
		th.add_child(b)
		ch_btns[c[0]] = b
	log_box = RichTextLabel.new()
	log_box.bbcode_enabled = true
	log_box.scroll_following = true
	log_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(log_box)
	var h := UI.hbox()
	body.add_child(h)
	input = LineEdit.new()
	input.max_length = 120
	input.placeholder_text = "Nhập tin nhắn..."
	input.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	input.custom_minimum_size = Vector2(0, 52)
	input.text_submitted.connect(func(_s): _send())
	h.add_child(input)
	h.add_child(UI.btn("Gửi", _send, 110))
	G.chat_received.connect(func(_m): refresh())
	_set_ch("world")


func _set_ch(c: String) -> void:
	ch = c
	for k in ch_btns:
		ch_btns[k].button_pressed = k == c
	refresh()


static func fmt(m: Dictionary) -> String:
	var c := str(m.get("ch", "world"))
	var tag := "[color=#8FD3FF][Bang][/color]" if c == "guild" else ("[color=#FFD34D][Hệ thống][/color]" if c == "system" else "[color=#EAD9B5][Thế giới][/color]")
	var from := str(m.get("from", ""))
	var txt := str(m.get("text", "")).replace("[", "(").replace("]", ")")
	if from == "":
		return "%s %s" % [tag, txt]
	return "%s [color=#FFD34D]%s[/color]: %s" % [tag, from.replace("[", "("), txt]


func refresh() -> void:
	if log_box == null:
		return
	var lines: Array = []
	for m in G.chat_log:
		if m is Dictionary and (ch == "world" or str(m.get("ch", "")) == ch):
			lines.append(fmt(m))
	log_box.text = "\n".join(lines)


func _send() -> void:
	var t := input.text.strip_edges()
	if t == "":
		return
	if t == "/nav" and G.world:
		G.world.toggle_nav_debug()  # lệnh debug tìm đường, chỉ ở client (không gửi server)
		input.text = ""
		return
	Net.send("chat", {"ch": ch, "text": t.substr(0, 120)})
	input.text = ""
