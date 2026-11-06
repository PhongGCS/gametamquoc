extends Node
## Thanh kỹ năng 1–4: ô ↔ kỹ năng theo `me.skill_bar` (server lưu), phím tắt 1–4, kiểm tra trước phía client
## (khoá / hồi chiêu / nội lực) để phản hồi tức thì, nhận `cast_res` từ server (server quyết định). docs/AUTO_BATTLE.md

const SLOT_KEYS := [KEY_1, KEY_2, KEY_3, KEY_4]
const ATK_KEYS := [KEY_5, KEY_SPACE]
const SLOT_THROTTLE_MS := 250  # mỗi ô tối đa 1 yêu cầu / 250 ms (giữ phím không spam)
const MODE_NAMES := {"nearest": "Gần nhất", "lowest_hp": "Ít máu nhất", "keep": "Giữ mục tiêu", "in_range": "Chỉ trong tầm"}

var _last_ms := {}  # slot -> ticks_msec lần gửi gần nhất


func _ready() -> void:
	Net.message.connect(_on_message)


## Kỹ năng theo thứ tự ô (4 kỹ năng không phải đòn thường của hệ).
func slot_skills() -> Array:
	var cls := str(G.me.get("cls", ""))
	var all: Array = []
	for id in G.class_skills(cls):
		if not G.skill_def(id).get("basic", false):
			all.append(id)
	var out: Array = []
	var sb = G.me.get("skill_bar", {})
	if sb is Dictionary and sb.get("order") is Array:
		for id in sb["order"]:
			if str(id) in all and not (str(id) in out):
				out.append(str(id))
	for id in all:
		if not (id in out):
			out.append(id)
	return out.slice(0, 4)


func slot_auto(sid: String) -> bool:
	var sb = G.me.get("skill_bar", {})
	if sb is Dictionary and sb.get("auto") is Dictionary:
		return bool(sb["auto"].get(sid, true))
	return true


func mode() -> String:
	var sb = G.me.get("skill_bar", {})
	if sb is Dictionary and MODE_NAMES.has(str(sb.get("mode", ""))):
		return str(sb["mode"])
	return "nearest"


func is_unlocked(sid: String) -> bool:
	var sd := G.skill_def(sid)
	return G.skill_lv(sid) > 0 and int(G.me.get("lv", 1)) >= int(sd.get("unlock", 1))


## Sẵn sàng ra chiêu theo dữ liệu client (server vẫn kiểm lại).
func is_ready(sid: String) -> bool:
	var sd := G.skill_def(sid)
	return is_unlocked(sid) and G.cd_remaining(sid) <= 0 and float(G.me.get("mp", 0)) >= float(sd.get("mp", 0)) and not G.me.get("dead", false)


func set_config(order: Array, auto: Dictionary, mode_id: String) -> void:
	Net.send("skill_bar_set", {"order": order, "auto": auto, "mode": mode_id})


## Bấm ô `i` (phím 1–4 hoặc chạm icon). Trả về true nếu đã gửi lệnh.
func press_slot(i: int) -> bool:
	var ids := slot_skills()
	if i < 0 or i >= ids.size() or G.world == null:
		return false
	var now := Time.get_ticks_msec()
	if now - int(_last_ms.get(i, -100000)) < SLOT_THROTTLE_MS:
		return false
	_last_ms[i] = now
	var sid: String = ids[i]
	var sd := G.skill_def(sid)
	if G.me.get("dead", false):
		return false
	if int(G.me.get("lv", 1)) < int(sd.get("unlock", 1)):
		_toast("%s mở ở cấp %d" % [str(sd.get("name", sid)), int(sd.get("unlock", 1))], "bad")
		return false
	if G.skill_lv(sid) <= 0:
		_toast("Chưa học %s — mở bảng Kỹ năng để dùng điểm" % str(sd.get("name", sid)), "bad")
		return false
	var rem := G.cd_remaining(sid)
	if rem > 0:
		_toast("%s đang hồi (%.1fs)" % [str(sd.get("name", sid)), rem / 1000.0], "info")
		return false
	return G.world.cast(sid)  # thiếu MP → world.cast tự báo; ngoài tầm → tự đi tới rồi đánh


func _unhandled_input(event: InputEvent) -> void:
	if not (event is InputEventKey):
		return
	var f = get_viewport().gui_get_focus_owner()
	if f is LineEdit or f is TextEdit:
		return
	# phím 5 / Space = đánh thường (giữ phím = đánh liên tục như giữ nút "Đánh")
	if event.keycode in ATK_KEYS:
		if G.hud:
			if event.pressed and not event.echo:
				G.hud._atk_down()
			elif not event.pressed:
				G.hud._atk_up()
		get_viewport().set_input_as_handled()
		return
	if not event.pressed or event.echo:
		return
	var i := SLOT_KEYS.find(event.keycode)
	if i >= 0:
		press_slot(i)
		get_viewport().set_input_as_handled()
	elif event.keycode == KEY_R and G.hud and G.hud.auto:
		G.hud.auto.toggle()
		get_viewport().set_input_as_handled()


func _on_message(t: String, d: Dictionary) -> void:
	if t != "cast_res":
		return
	var sid := str(d.get("skill", ""))
	if d.get("ok", false):
		# hồi chiêu do server xác nhận (ghi đè dự đoán)
		G.cd_end[sid] = Time.get_ticks_msec() + int(d.get("cd", 0))
		return
	var reason := str(d.get("reason", ""))
	if reason == "cooldown":
		G.cd_end[sid] = Time.get_ticks_msec() + int(d.get("ms", 0))
	else:
		G.cd_end.erase(sid)  # bỏ hồi chiêu đoán trước — server không tính lượt này
	if G.hud and G.hud.auto:
		G.hud.auto.on_cast_rejected(sid, reason)
	var basic: bool = G.skill_def(sid).get("basic", false)
	if reason == "rate" or (basic and reason in ["cooldown", "no_target", "range"]):
		return  # không làm phiền khi giữ nút đánh thường
	if G.hud and G.hud.auto and G.hud.auto.enabled and reason in ["no_target", "range"]:
		return  # auto tự xử lý
	_toast(str(d.get("msg", "Không ra chiêu được")), "bad" if reason in ["mp", "locked", "dead"] else "info")


func tooltip(sid: String) -> String:
	var sd := G.skill_def(sid)
	var t := "%s\n%s\nNội lực %d · Hồi %.1fs · Tầm %d" % [str(sd.get("name", sid)), str(sd.get("desc", "")),
		int(sd.get("mp", 0)), float(sd.get("cd", 0)) / 1000.0, int(sd.get("range", 0))]
	if int(G.me.get("lv", 1)) < int(sd.get("unlock", 1)):
		t += "\nMở ở cấp %d" % int(sd.get("unlock", 1))
	return t


func _toast(msg: String, kind: String) -> void:
	if G.hud:
		G.hud.show_toast(msg, kind)
