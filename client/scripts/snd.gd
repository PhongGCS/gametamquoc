extends Node
## Âm thanh (autoload "Snd"): nhạc nền theo bản đồ (crossfade), nhạc đánh boss, SFX có pool nhiều tiếng cùng lúc,
## nhỏ dần theo khoảng cách với tiếng của entity khác, giới hạn tần suất từng tiếng. Bảng tiếng: assets/audio/audio.json
## (xem art/audio/notes.md). Cài đặt bật/tắt + âm lượng lưu ở user://settings.cfg [audio].
## Trình duyệt chặn âm thanh tới lần chạm/bấm đầu tiên → nhạc chỉ bắt đầu sau cú chạm đầu (nút đăng nhập cũng tính).

signal settings_changed

const AUDIO_JSON := "res://assets/audio/audio.json"
## preload thay vì class_name Assets: autoload còn được nạp cả khi chạy công cụ build (tools/*.gd, --script), lúc bảng
## class_name có thể chưa có Assets
const _AS := preload("res://scripts/assets.gd")
const CFG_PATH := "user://settings.cfg"
const POOL := 16
## Tiếng của entity khác: nghe được trong bán kính này, nhỏ dần theo bình phương khoảng cách.
const HEAR_R := 1100.0
## Mỗi tiếng cách nhau tối thiểu (ms) và tối đa bao nhiêu bản cùng lúc.
const MIN_GAP_MS := 70
const PER_SOUND_MAX := 3
const XFADE := 1.5
const SILENT_DB := -60.0
## Nhạc boss khi boss còn sống trong bán kính này (px thế giới).
const BOSS_R := 900.0

var sfx_defs: Dictionary = {}
var music_defs: Dictionary = {}
var events: Dictionary = {}

var music_on := true
var sfx_on := true
var music_vol := 0.7
var sfx_vol := 0.9

var _streams: Dictionary = {}
var _pool: Array = []  # AudioStreamPlayer
var _started: Dictionary = {}  # player -> ticks_msec lúc phát
var _last: Dictionary = {}  # tên tiếng -> ticks_msec lần phát gần nhất
var _mus: Array = []  # 2 AudioStreamPlayer luân phiên để crossfade
var _mus_cur := 0
var _mus_name := ""
var _mus_tw: Tween
var _want := ""  # bài cần phát (chờ mở khoá trên web)
var _map_music := ""
var _boss := false
var _gallop: AudioStreamPlayer
var _unlocked := false
var _was_dead := false
var _bus_music := 0
var _bus_sfx := 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_unlocked = not OS.has_feature("web")
	_load_defs()
	_load_settings()
	_bus_music = _make_bus("Music")
	_bus_sfx = _make_bus("SFX")
	for i in POOL:
		var p := AudioStreamPlayer.new()
		p.bus = "SFX"
		add_child(p)
		_pool.append(p)
	for i in 2:
		var m := AudioStreamPlayer.new()
		m.bus = "Music"
		m.volume_db = SILENT_DB
		add_child(m)
		_mus.append(m)
	_gallop = AudioStreamPlayer.new()
	_gallop.bus = "SFX"
	add_child(_gallop)
	_apply_volumes()
	get_tree().node_added.connect(_on_node_added)
	Net.message.connect(_on_message)
	G.map_changed.connect(_on_map_changed)


func _make_bus(bus_name: String) -> int:
	var idx := AudioServer.get_bus_index(bus_name)
	if idx >= 0:
		return idx
	AudioServer.add_bus()
	idx = AudioServer.bus_count - 1
	AudioServer.set_bus_name(idx, bus_name)
	AudioServer.set_bus_send(idx, "Master")
	return idx


func _load_defs() -> void:
	if not FileAccess.file_exists(AUDIO_JSON):
		push_warning("Không có %s — tắt âm thanh" % AUDIO_JSON)
		return
	var j = JSON.parse_string(FileAccess.get_file_as_string(AUDIO_JSON))
	if not (j is Dictionary):
		return
	sfx_defs = j.get("sfx", {}) if j.get("sfx") is Dictionary else {}
	music_defs = j.get("music", {}) if j.get("music") is Dictionary else {}
	events = j.get("events", {}) if j.get("events") is Dictionary else {}


func _load_settings() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(CFG_PATH) != OK:
		return
	music_on = bool(cfg.get_value("audio", "music_on", music_on))
	sfx_on = bool(cfg.get_value("audio", "sfx_on", sfx_on))
	music_vol = clampf(float(cfg.get_value("audio", "music_vol", music_vol)), 0.0, 1.0)
	sfx_vol = clampf(float(cfg.get_value("audio", "sfx_vol", sfx_vol)), 0.0, 1.0)


func _save_settings() -> void:
	var cfg := ConfigFile.new()
	cfg.load(CFG_PATH)  # giữ các mục khác (view/hide_others)
	cfg.set_value("audio", "music_on", music_on)
	cfg.set_value("audio", "sfx_on", sfx_on)
	cfg.set_value("audio", "music_vol", music_vol)
	cfg.set_value("audio", "sfx_vol", sfx_vol)
	cfg.save(CFG_PATH)


func _apply_volumes() -> void:
	AudioServer.set_bus_volume_db(_bus_music, linear_to_db(maxf(music_vol, 0.0001)))
	AudioServer.set_bus_mute(_bus_music, not music_on or music_vol <= 0.001)
	AudioServer.set_bus_volume_db(_bus_sfx, linear_to_db(maxf(sfx_vol, 0.0001)))
	AudioServer.set_bus_mute(_bus_sfx, not sfx_on or sfx_vol <= 0.001)


## Cài đặt (bảng Kênh & cài đặt): bật/tắt + âm lượng 0..1, lưu ngay.
func set_music(on: bool, vol: float) -> void:
	music_on = on
	music_vol = clampf(vol, 0.0, 1.0)
	_apply_volumes()
	_save_settings()
	settings_changed.emit()


func set_sfx(on: bool, vol: float) -> void:
	sfx_on = on
	sfx_vol = clampf(vol, 0.0, 1.0)
	_apply_volumes()
	_save_settings()
	if not sfx_on:
		_gallop.stop()
	settings_changed.emit()


# ------------------------------------------------------------------ mở khoá âm thanh (web)

func _input(event: InputEvent) -> void:
	if _unlocked:
		return
	if (event is InputEventMouseButton or event is InputEventScreenTouch or event is InputEventKey) and event.is_pressed():
		unlock()


## Lần chạm / bấm đầu tiên của người chơi: từ giờ được phát tiếng, bắt đầu bài nhạc đang chờ.
func unlock() -> void:
	if _unlocked:
		return
	_unlocked = true
	if _want != "":
		var w := _want
		_mus_name = ""
		play_music(w)


# ------------------------------------------------------------------ tải stream

func _stream(path: String, loop: bool) -> AudioStream:
	var key := path + ("#loop" if loop else "")
	if _streams.has(key):
		return _streams[key]
	var s: AudioStream = null
	if path != "" and _AS.has(path):
		# bản web: nhạc nằm ngoài pck (scripts/assets.gd) → tải xong mới phát; chưa xong thì trả null, KHÔNG cache null
		s = _remote_mus.get(path)
		if s == null:
			if not _remote_mus.has(path):
				_remote_mus[path] = null
				_AS.audio(path, _on_remote_music.bind(path))
			return null
		if loop:
			s = s.duplicate()
			if "loop" in s:
				s.set("loop", true)
		_streams[key] = s
		return s
	if path != "" and ResourceLoader.exists(path):
		s = load(path) as AudioStream
		if s != null and loop:
			s = s.duplicate()
			if "loop" in s:
				s.set("loop", true)
	_streams[key] = s
	return s


## Nhạc tải xong (bản web): giữ tối đa REMOTE_MUSIC_KEEP bài gần nhất trong RAM rồi phát lại bài đang cần.
const REMOTE_MUSIC_KEEP := 3
var _remote_mus: Dictionary = {}  # đường dẫn -> AudioStream (null = đang tải)


func _on_remote_music(s: AudioStream, path: String) -> void:
	if s == null:
		_remote_mus.erase(path)
		return
	_remote_mus.erase(path)
	_remote_mus[path] = s  # đưa xuống cuối (mới nhất)
	if _remote_mus.size() > REMOTE_MUSIC_KEEP:
		for p in _remote_mus.keys():
			if _remote_mus.size() <= REMOTE_MUSIC_KEEP:
				break
			if p == path or _remote_mus[p] == null or _playing_path(p):
				continue
			_remote_mus.erase(p)
			_streams.erase(p)
			_streams.erase(p + "#loop")
	if _want != "":
		var w := _want
		_mus_name = ""
		play_music(w)


func _playing_path(path: String) -> bool:
	for name in music_defs:
		if str(music_defs[name].get("file", "")) == path and name == _mus_name:
			return true
	return false


# ------------------------------------------------------------------ nhạc nền

## Phát bài `name` (khoá trong audio.json "music"), crossfade XFADE giây với bài đang phát.
func play_music(name: String) -> void:
	_want = name
	if not _unlocked or name == _mus_name:
		return
	var def: Dictionary = music_defs.get(name, {})
	var st := _stream(str(def.get("file", "")), bool(def.get("loop", true)))
	if st == null:
		return
	_mus_name = name
	if _mus_tw:
		_mus_tw.kill()
	var old: AudioStreamPlayer = _mus[_mus_cur]
	_mus_cur = 1 - _mus_cur
	var nxt: AudioStreamPlayer = _mus[_mus_cur]
	nxt.stream = st
	if OS.has_feature("web"):
		# web (phát kiểu sample): đổi volume_db khi đang phát có thể không ăn → kẹt ở −60 dB = im. Phát thẳng, không crossfade.
		old.stop()
		nxt.volume_db = float(def.get("volume_db", 0))
		nxt.play()
		return
	nxt.volume_db = SILENT_DB
	nxt.play()
	_mus_tw = create_tween().set_parallel(true)
	_mus_tw.tween_property(nxt, "volume_db", float(def.get("volume_db", 0)), XFADE).set_trans(Tween.TRANS_SINE)
	if old.playing:
		_mus_tw.tween_property(old, "volume_db", SILENT_DB, XFADE).set_trans(Tween.TRANS_SINE)
		_mus_tw.chain().tween_callback(old.stop)


## Nhạc của bản đồ (events.map_music) — hoặc nhạc boss nếu đang gần boss.
func on_map(map_id: String) -> void:
	var mm = events.get("map_music", {})
	_map_music = str(mm.get(map_id, mm.get("trac_quan", ""))) if mm is Dictionary else ""
	_boss = false
	_update_music()


func on_login_screen() -> void:
	_map_music = "login_theme"
	_boss = false
	_gallop.stop()
	_update_music()


func set_boss_near(b: bool) -> void:
	if b == _boss:
		return
	_boss = b
	if b:
		play("boss_roar")
	_update_music()


func _update_music() -> void:
	var bm = events.get("boss_nearby_music", {})
	var boss_track := str(bm.get("trinh_vien_chi", "boss_battle")) if bm is Dictionary else "boss_battle"
	var name := boss_track if _boss else _map_music
	if name != "":
		play_music(name)


func _on_map_changed() -> void:
	play("portal")
	on_map(G.map_id())


# ------------------------------------------------------------------ SFX

## Phát tiếng `name`. `pos` = vị trí thế giới của nguồn (null = tiếng của mình / giao diện, đủ âm lượng).
## `gap_ms` = khoảng cách tối thiểu giữa 2 lần phát cùng tiếng.
func play(name: String, pos = null, gap_ms := MIN_GAP_MS, pitch_var := 0.04) -> void:
	if not sfx_on or not _unlocked or name == "":
		return
	var def: Dictionary = sfx_defs.get(name, {})
	if def.is_empty():
		return
	var now := Time.get_ticks_msec()
	if now - int(_last.get(name, -100000)) < gap_ms:
		return
	var db := float(def.get("volume_db", 0))
	if pos is Vector2 and G.world != null:
		var d: float = G.world.my_pos().distance_to(pos)
		if d > HEAR_R:
			return
		var g := 1.0 - d / HEAR_R
		db += linear_to_db(maxf(g * g, 0.03))
	var same := 0
	for p in _pool:
		if p.playing and p.get_meta("snd", "") == name:
			same += 1
	if same >= PER_SOUND_MAX:
		return
	var st := _stream(str(def.get("file", "")), false)
	if st == null:
		return
	var pl: AudioStreamPlayer = null
	var oldest := now + 1
	for p in _pool:
		if not p.playing:
			pl = p
			break
		var t0 := int(_started.get(p, 0))
		if t0 < oldest:
			oldest = t0
			pl = p
	_last[name] = now
	_started[pl] = now
	pl.set_meta("snd", name)
	pl.stream = st
	pl.volume_db = db
	pl.pitch_scale = 1.0 + randf_range(-pitch_var, pitch_var)
	pl.play()


## Tiếng giao diện: click | panel_open | error | gold_gained | item_pickup | level_up | quest_accept | quest_complete.
func ui(kind: String) -> void:
	var u = events.get("ui", {})
	if u is Dictionary:
		play(str(u.get(kind, "")), null, 90, 0.0)


func _ev(group: String, key: String) -> String:
	var g = events.get(group, {})
	return str(g.get(key, "")) if g is Dictionary else ""


## Bước chân của mình (world.gd gọi theo nhịp đi): đá lát / đá / mỏ → stone, còn lại → grass.
func footstep(ground: String) -> void:
	var stone := ground in ["town", "mine", "hill", "road"]
	play(_ev("movement", "footstep_stone" if stone else "footstep_grass"), null, 150, 0.08)


## Tiếng vó ngựa lặp khi đang cưỡi và di chuyển.
func set_gallop(on: bool) -> void:
	if not on or not sfx_on or not _unlocked:
		if _gallop.playing:
			_gallop.stop()
		return
	if _gallop.playing:
		return
	var name := _ev("movement", "mounted")
	var def: Dictionary = sfx_defs.get(name, {})
	var st := _stream(str(def.get("file", "")), true)
	if st == null:
		return
	_gallop.stream = st
	_gallop.volume_db = float(def.get("volume_db", 0))
	_gallop.play()


## Tiếng khai thác theo loại điểm (quặng → cuốc, cây → rìu, thảo dược → lá).
func gather(node_kind: String) -> void:
	var key := "herb"
	if node_kind.begins_with("quang") or node_kind in ["mach_ngoc", "huyen_thiet"]:
		key = "ore"
	elif node_kind in ["cay", "cay_co_thu"]:
		key = "wood"
	play(_ev("gather", key), null, 300)


# ------------------------------------------------------------------ gắn tiếng vào sự kiện mạng

func _on_node_added(n: Node) -> void:
	if n is BaseButton and not n.has_meta("no_click"):
		n.pressed.connect(func(): ui("click"))


func _src_pos(id) -> Variant:
	if G.world == null or id == null:
		return null
	if int(id) == G.my_id:
		return null
	return G.world.entity_pos(int(id))


func _on_message(t: String, d: Dictionary) -> void:
	match t:
		"fx":
			_on_fx(d)
		"loot":
			var g := int(d.get("gold", 0))
			var items = d.get("items", [])
			if items is Array and items.size() > 0:
				ui("item_pickup")
			if g > 0:
				ui("gold_gained")
		"toast":
			_on_toast(str(d.get("msg", "")), str(d.get("kind", "info")))
		"err":
			ui("error")
		"me":
			if d.has("dead"):
				var dead: bool = d.get("dead", false) == true
				if dead and not _was_dead:
					play(_ev("combat", "death"))
				_was_dead = dead
		"snap":
			_on_snap(d)


func _on_fx(d: Dictionary) -> void:
	match str(d.get("k", "")):
		"skill":
			var sid := str(d.get("skill", ""))
			var src = d.get("src", null)
			var pos = _src_pos(src)
			if sid == "mon_atk":
				var ev = G.world.entities.get(int(src)) if G.world != null and src != null else null
				var mt := str(ev.info.get("mt", "")) if ev != null else ""
				play(_ev("monster_aggro", mt), pos, 1500)
			elif sid == "boss_slam":
				play(_ev("boss_attack", "trinh_vien_chi"), pos, 300, 0.0)
			else:
				play(_ev("skill", sid), pos)
		"dmg":
			if d.get("heal", false) == true:
				return
			var id := int(d.get("id", -1))
			var pos = _src_pos(id)
			play(_ev("combat", "crit" if d.get("crit", false) == true else "hit"), pos, 60, 0.1)
			if id == G.my_id:
				play(_ev("combat", "player_hurt"), null, 600, 0.06)
		"lvup":
			var id2 := int(d.get("id", -1))
			if id2 == G.my_id:
				ui("level_up")
			else:
				play(_ev("ui", "level_up"), _src_pos(id2))


func _on_toast(msg: String, kind: String) -> void:
	if msg.begins_with("Nhận nhiệm vụ"):
		ui("quest_accept")
	elif msg.begins_with("Hoàn thành:"):
		ui("quest_complete")
	elif msg.begins_with("Cường hóa thành công"):
		play(_ev("craft", "enhance_success"))
	elif msg.begins_with("Cường hóa thất bại"):
		play(_ev("craft", "enhance_fail"))
	elif msg.begins_with("Đúc thành công"):
		play(_ev("craft", "forge"))
	elif kind == "bad":
		ui("error")


## Quái / người chơi khác vừa chết (snap đến trước khi world cập nhật entity → so với anim cũ).
func _on_snap(d: Dictionary) -> void:
	if G.world == null:
		return
	var l = d.get("e", [])
	if not (l is Array):
		return
	for a in l:
		if not (a is Array) or a.size() < 8 or str(a[5]) != "dead":
			continue
		var id := int(a[0])
		if id == G.my_id:
			continue
		var ev = G.world.entities.get(id)
		if ev == null or ev.anim == "dead":
			continue
		var p := Vector2(float(a[1]), float(a[2]))
		play(_ev("combat", "monster_death" if id >= 1000000 else "death"), p, 120)
