extends Node
## Auto Battle (một vòng duy nhất, con của HUD): chọn quái, đi tới tầm đánh, ra kỹ năng theo cấu hình ô, đánh thường,
## đổi mục tiêu khi chết / biến mất / không tới được. Quyết định 5 Hz. Server vẫn kiểm mọi lệnh cast. docs/AUTO_BATTLE.md

signal changed(on: bool)

const TICK := 0.2  # 5 Hz
const SEARCH_R := 700.0
const LOWEST_HP_R := 600.0
const MANUAL_PAUSE_MS := 1500  # điều khiển tay → tạm dừng, chạy lại sau khi thả tay 1,5 s
const STUCK_MS := 3000  # đuổi mà không lại gần thêm 30 px trong 3 s → bỏ qua
const CHASE_MAX_MS := 8000
const SKIP_MS := 10000
const HEAL_BELOW := 0.6

var enabled := false
var skill_bar = null  # skill_bar.gd
var _acc := 0.0
var _paused_until := 0
var _target := -1
var _best_d := INF
var _progress_ms := 0
var _chase_since := 0
var _skip := {}  # monster id -> ticks_msec tới khi được chọn lại
var _rejects := 0
var status := ""  # chữ ngắn hiển thị dưới nút AUTO


func toggle() -> void:
	set_enabled(not enabled)


func set_enabled(on: bool) -> void:
	if on == enabled:
		return
	enabled = on
	_reset_target()
	_skip.clear()
	if not on:
		_stop()
		status = ""
	if G.hud:
		G.hud.show_toast("Tự động chiến đấu: %s" % ("BẬT" if on else "TẮT"), "good" if on else "info")
	changed.emit(on)


func _stop() -> void:
	if G.world:
		G.world.auto_stop()


func _reset_target() -> void:
	_target = -1
	_best_d = INF
	_rejects = 0


## Server từ chối (skill_bar.gd gọi) — mục tiêu bị từ chối liên tục thì bỏ qua.
func on_cast_rejected(_sid: String, reason: String) -> void:
	if not enabled or not (reason in ["range", "no_target"]):
		return
	_rejects += 1
	if _rejects >= 3 and _target != -1:
		_skip[_target] = Time.get_ticks_msec() + SKIP_MS
		_reset_target()


func _process(delta: float) -> void:
	if not enabled:
		return
	var w = G.world
	if w == null:
		return
	# điều khiển tay (joystick / phím di chuyển) → tạm dừng ngay, không đợi nhịp
	if w._input_dir() != Vector2.ZERO:
		if Time.get_ticks_msec() >= _paused_until:
			_stop()
		_paused_until = Time.get_ticks_msec() + MANUAL_PAUSE_MS
		status = "Dừng"
		return
	_acc += delta
	if _acc < TICK:
		return
	_acc = 0.0
	_decide(w)


func _decide(w) -> void:
	var now := Time.get_ticks_msec()
	if now < _paused_until:
		return
	if G.me.get("dead", false) or w._transit or not w.has_pos:
		_stop()
		_reset_target()
		status = "Chờ"
		return
	# người chơi tự đặt goal (chạm đất / NPC / node) → để họ đi
	var gk := str(w.goal.get("kind", ""))
	if gk != "" and gk != "auto" and gk != "cast":
		status = "Dừng"
		return
	var me_pos: Vector2 = w.pred_pos
	var basic := G.basic_skill()
	var basic_range := float(G.skill_def(basic).get("range", 70))
	var mode: String = skill_bar.mode() if skill_bar else "nearest"
	# ---- mục tiêu
	var tv = _valid(w, _target)
	if tv == null:
		_reset_target()
		_target = _pick(w, me_pos, mode, basic_range)
		tv = _valid(w, _target)
		_chase_since = now
		_progress_ms = now
	if tv == null:
		_stop()
		status = "Hết quái"
		return
	if w.target_id != _target:
		w.set_target(_target)
	var d: float = tv.position.distance_to(me_pos)
	# ---- ra chiêu theo thứ tự ô (AUTO từng ô)
	var sid := _choose_skill(d, tv)
	if sid != "":
		w.auto_stop()
		if w.cast(sid):
			status = "Đánh"
			return
	if d <= basic_range - 5.0:
		w.auto_stop()
		if G.cd_remaining(basic) <= 0:
			w.cast(basic)
		status = "Đánh"
		_progress_ms = now
		return
	if mode == "in_range":
		_stop()
		_reset_target()
		status = "Chờ"
		return
	# ---- đi tới; không lại gần được → bỏ qua mục tiêu
	if d < _best_d - 30.0:
		_best_d = d
		_progress_ms = now
	if now - _progress_ms > STUCK_MS or now - _chase_since > CHASE_MAX_MS:
		_skip[_target] = now + SKIP_MS
		_stop()
		_reset_target()
		status = "Đổi"
		return
	w.auto_move_toward(tv.position, basic_range - 15.0)
	status = "Đi"


func _valid(w, id: int):
	if id == -1:
		return null
	var ev = w.entities.get(id)
	if ev == null or ev.kind != "m" or ev.anim == "dead" or not ev.visible:
		return null
	if int(_skip.get(id, 0)) > Time.get_ticks_msec():
		return null
	return ev


func _pick(w, me_pos: Vector2, mode: String, basic_range: float) -> int:
	if mode == "keep" and _valid(w, w.target_id) != null:
		return w.target_id
	var max_d := SEARCH_R
	if mode == "in_range":
		max_d = basic_range - 5.0
		for sid in (skill_bar.slot_skills() if skill_bar else []):
			if skill_bar.slot_auto(sid) and skill_bar.is_unlocked(sid):
				max_d = maxf(max_d, float(G.skill_def(sid).get("range", 0)) - 5.0)
	elif mode == "lowest_hp":
		max_d = LOWEST_HP_R
	var best := -1
	var best_score := INF
	for id in w.entities:
		var ev = _valid(w, id)
		if ev == null:
			continue
		var d: float = ev.position.distance_to(me_pos)
		if d > max_d:
			continue
		var score := d
		if mode == "lowest_hp":
			var mhp := maxf(1.0, float(ev.info.get("mhp", 1)))
			score = float(ev.info.get("hp", mhp)) / mhp * 10000.0 + d
		if score < best_score:
			best_score = score
			best = id
	return best


## Kỹ năng đầu tiên theo thứ tự ô: bật AUTO, đã mở, hết hồi, đủ MP, đúng tầm / đúng lúc.
func _choose_skill(d: float, _tv) -> String:
	if skill_bar == null:
		return ""
	for sid in skill_bar.slot_skills():
		if not skill_bar.slot_auto(sid) or not skill_bar.is_ready(sid):
			continue
		var sd := G.skill_def(sid)
		match str(sd.get("kind", "")):
			"heal":
				if float(G.me.get("hp", 0)) < float(G.me.get("mhp", 1)) * HEAL_BELOW:
					return sid
			"buff":
				if not _has_buff(sid) and d <= 300.0:
					return sid
			"aoe_self":
				if d <= float(sd.get("radius", 100)) * 0.85:
					return sid
			_:
				if d <= float(sd.get("range", 80)) - 5.0:
					return sid
	return ""


func _has_buff(sid: String) -> bool:
	var b = G.me.get("buffs", [])
	if b is Array:
		for x in b:
			if x is Dictionary and str(x.get("skill", "")) == sid:
				return true
	return false
