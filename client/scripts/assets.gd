class_name Assets
extends Node
## Ảnh / nhạc lớn tải THEO NHU CẦU ở bản web.
## Lý do: bản web nạp nguyên index.pck vào RAM và giữ suốt buổi chơi. Pck từng là 268 MB vì chứa ảnh của mọi map,
## mọi quái / NPC, chân dung, tranh Sử Ký, nhạc nền → điện thoại bị giết tab. Lúc build, tools/export_assets.gd tách
## các file đó ra thư mục a/ cạnh index.html. Tên file có mã băm nội dung nên không bao giờ đổi: service worker cất vào
## Cache Storage trên ổ đĩa (deploy/web/tq-sw-assets.js), lần sau mở game không tải lại, và không chiếm RAM.
##
## Cách dùng: SpriteSheets.tex / Snd / codex_panel hỏi has(path), rồi gọi texture(path) hoặc audio(path, cb).
## texture() trả NGAY một ImageTexture giữ chỗ: 1×1 trong suốt nhưng báo đúng kích thước ảnh thật (size override), nên
## mọi code tính ô / khung / tỉ lệ vẫn chạy như cũ. Tải và giải mã xong thì set_image thay nội dung tại chỗ (cùng RID):
## chỗ đã vẽ tự hiện ảnh ở frame sau, không cần vẽ lại.
## "Ảnh nhẹ" (low): file nào có bản nửa (hiệu ứng, nhà cửa, cây cối, chân dung, tranh) thì dùng bản nửa → bộ nhớ ảnh
## giảm 4 lần. Size override vẫn giữ kích thước gốc nên toạ độ không đổi.
## Không có res://assets/remote.json (editor, bản desktop, build với TQ_REMOTE_ASSETS=0) → has() luôn false, mọi thứ
## nạp từ pck như cũ. Chạy thử ngoài web: `-- --remote-assets=http://host/a/`.
## Chú ý: file này không được nhắc tới class_name khác — sprite_sheet.gd preload nó, mà công cụ build
## (tools/*.gd, chạy --script) không có bảng class_name.

const MANIFEST := "res://assets/remote.json"
const META := "tq_asset"  # meta trên texture giữ chỗ: đường dẫn res:// gốc
const META_OK := "tq_asset_ok"  # đã có ảnh thật
const MAX_CONC := 8  # số file tải song song
const MAX_TRY := 4
const DECODE_MS := 6  # mỗi frame giải mã tới ~6 ms (ít nhất 1 file); lúc màn đen chờ qua cổng: 40 ms
const DECODE_MS_BURST := 40

## Dùng bản nửa kích thước nếu có (G đặt theo cài đặt "Ảnh nhẹ"; mặc định bật trên điện thoại).
static var low := false

static var _m = null  # đường dẫn res:// -> [file, rộng, cao, file bản nửa | ""]
static var _base := ""  # URL tuyệt đối tới thư mục a/
static var _n: Node = null  # node chạy HTTPRequest + giải mã (tự gắn vào root)
static var _live := {}  # đường dẫn -> WeakRef(ImageTexture): còn node giữ thì dùng lại, không tải lại
static var _queue: Array = []  # việc chờ tải: {path, file, tex, cbs, tries, at}
static var _decode: Array = []  # [việc, bytes] đã tải xong, chờ giải mã
static var _audio_wait := {}  # đường dẫn nhạc -> việc đang tải (gộp callback)
static var _lazy := {}  # instance id texture -> [WeakRef(texture), việc] chờ need()
static var _busy := 0
static var _burst := 0  # > 0: đang chờ màn đen (wait_idle) → giải mã nhanh hơn
static var stats := {"ok": 0, "fail": 0, "kb": 0}

var _slots: Array = []  # HTTPRequest
var _slot_job: Array = []
var _sweep_t := 0.0


# ------------------------------------------------------------------ tra cứu

static func _manifest() -> Dictionary:
	if _m == null:
		_m = {}
		var force := ""
		for a in OS.get_cmdline_user_args():
			if a.begins_with("--remote-assets="):
				force = a.trim_prefix("--remote-assets=")
		if (OS.has_feature("web") or force != "") and FileAccess.file_exists(MANIFEST):
			var j = JSON.parse_string(FileAccess.get_file_as_string(MANIFEST))
			if j is Dictionary and j.get("f") is Dictionary:
				_m = j.f
				_base = force if force != "" else str(JavaScriptBridge.eval("new URL('a/', document.baseURI).href", true))
				if not _base.ends_with("/"):
					_base += "/"
	return _m


## Bản này có tách file ra ngoài pck không (chỉ bản web build từ deploy/build-web-server.sh / Docker).
static func on() -> bool:
	return not _manifest().is_empty()


static func has(path: String) -> bool:
	return _manifest().has(path)


## Các đường dẫn bắt đầu bằng `prefix` (đã sắp xếp) — thay cho DirAccess khi file không nằm trong pck.
static func list(prefix: String) -> Array:
	var out: Array = []
	for p in _manifest():
		if str(p).begins_with(prefix):
			out.append(str(p))
	out.sort()
	return out


## Texture đã có ảnh thật chưa (texture từ pck → luôn true).
static func loaded(t: Texture2D) -> bool:
	return t != null and (not t.has_meta(META) or t.has_meta(META_OK))


## Số file đang chờ tải / giải mã.
static func pending() -> int:
	return _queue.size() + _busy + _decode.size()


static func stats_text() -> String:
	return "%d tệp, %d MB tải%s" % [int(stats.ok), int(stats.kb) / 1024, (", %d lỗi" % int(stats.fail)) if int(stats.fail) > 0 else ""]


# ------------------------------------------------------------------ tải

## Texture giữ chỗ cho `path` (null nếu không có trong remote.json). Gọi lại khi còn node giữ → trả đúng bản đó.
## `lazy`: chưa tải ngay, đợi need(t) — nhà cửa / cây cối của cả bản đồ dựng sẵn từ đầu nhưng chỉ tải ảnh khi sắp vào
## khung hình (world.gd gọi need theo vị trí camera).
static func texture(path: String, lazy := false) -> Texture2D:
	var e = _manifest().get(path)
	if not (e is Array) or e.size() < 4:
		return null
	var w = _live.get(path)
	if w != null:
		var old = (w as WeakRef).get_ref()
		if old != null:
			if not lazy:
				need(old)
			return old
	var t := ImageTexture.create_from_image(Image.create_empty(1, 1, false, Image.FORMAT_RGBA8))
	t.set_size_override(Vector2i(int(e[1]), int(e[2])))
	t.set_meta(META, path)
	_live[path] = weakref(t)
	var half := str(e[3])
	var job := {"path": path, "file": half if low and half != "" else str(e[0]), "tex": null, "cbs": [], "tries": 0, "at": 0}
	if lazy:
		_lazy[t.get_instance_id()] = [weakref(t), job]  # yếu: bản đồ bị xoá trước khi cần → texture tự giải phóng
	else:
		job.tex = t
		_add(job)
	return t


## Bắt đầu tải texture tạo kiểu lazy (không làm gì nếu đã tải / đang tải / texture từ pck).
static func need(t: Texture2D) -> void:
	if t == null or _lazy.is_empty():
		return
	var id := t.get_instance_id()
	var it = _lazy.get(id)
	if it == null:
		return
	_lazy.erase(id)
	var job: Dictionary = it[1]
	job.tex = t
	_add(job)


## Texture còn chờ need() (chưa bắt đầu tải).
static func waiting(t: Texture2D) -> bool:
	return t != null and _lazy.has(t.get_instance_id())


## Nhạc: gọi `cb(AudioStream | null)` khi tải xong (null = lỗi / không có).
static func audio(path: String, cb: Callable) -> void:
	var e = _manifest().get(path)
	if not (e is Array) or e.is_empty():
		cb.call(null)
		return
	if _audio_wait.has(path):
		_audio_wait[path].cbs.append(cb)
		return
	var job := {"path": path, "file": str(e[0]), "tex": null, "cbs": [cb], "tries": 0, "at": 0}
	_audio_wait[path] = job
	_add(job)


## Chờ tới khi hết file đang tải (tối đa `max_s` giây) — màn đen lúc vào game / qua cổng, khỏi thấy ảnh hiện lác đác.
static func wait_idle(max_s: float) -> void:
	if not on():
		return
	var tree := Engine.get_main_loop() as SceneTree
	var t0 := Time.get_ticks_msec()
	_burst += 1
	await tree.process_frame  # node mới dựng vẽ frame đầu → mới xin ảnh
	await tree.process_frame
	while pending() > 0 and Time.get_ticks_msec() - t0 < int(max_s * 1000.0):
		await tree.process_frame
	_burst -= 1


static func _add(job: Dictionary) -> void:
	_queue.append(job)
	if _n == null or not is_instance_valid(_n):
		_n = (load("res://scripts/assets.gd") as GDScript).new()
		_n.name = "Assets"
		(Engine.get_main_loop() as SceneTree).root.add_child.call_deferred(_n)


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for i in MAX_CONC:
		var hr := HTTPRequest.new()
		hr.timeout = 60.0
		hr.request_completed.connect(_on_done.bind(i))
		add_child(hr)
		_slots.append(hr)
		_slot_job.append(null)


func _process(delta: float) -> void:
	_pump()
	_decode_some()
	_sweep_t += delta
	if _sweep_t > 10.0:
		_sweep_t = 0.0
		for p in _live.keys():
			if (_live[p] as WeakRef).get_ref() == null:
				_live.erase(p)
		for id in _lazy.keys():
			if (_lazy[id][0] as WeakRef).get_ref() == null:
				_lazy.erase(id)


func _pump() -> void:
	if _queue.is_empty() or _busy >= MAX_CONC:
		return
	var now := Time.get_ticks_msec()
	var i := 0
	while i < _queue.size() and _busy < MAX_CONC:
		var job: Dictionary = _queue[i]
		if int(job.at) > now:
			i += 1  # đang chờ thử lại
			continue
		_queue.remove_at(i)
		var s := _slot_job.find(null)
		_slot_job[s] = job
		_busy += 1
		var err: int = (_slots[s] as HTTPRequest).request(_base + str(job.file))
		if err != OK:
			_slot_job[s] = null
			_busy -= 1
			_retry(job, "request %d" % err)


func _on_done(result: int, code: int, _headers: PackedStringArray, body: PackedByteArray, slot: int) -> void:
	var job = _slot_job[slot]
	_slot_job[slot] = null
	_busy -= 1
	if job == null:
		return
	if result == HTTPRequest.RESULT_SUCCESS and code == 200 and not body.is_empty():
		stats.kb = int(stats.kb) + body.size() / 1024
		_decode.append([job, body])
	else:
		_retry(job, "HTTP %d/%d" % [result, code])


func _retry(job: Dictionary, why: String) -> void:
	job.tries = int(job.tries) + 1
	if int(job.tries) < MAX_TRY:
		job.at = Time.get_ticks_msec() + 1000 * int(job.tries) * int(job.tries)  # 1 s, 4 s, 9 s
		_queue.append(job)
		return
	stats.fail = int(stats.fail) + 1
	if int(stats.fail) <= 5:
		_note("tải lỗi %s (%s)" % [str(job.file), why])
	_finish(job, null)


func _decode_some() -> void:
	var t0 := Time.get_ticks_msec()
	var budget := DECODE_MS_BURST if _burst > 0 else DECODE_MS
	while not _decode.is_empty():
		var it: Array = _decode.pop_front()
		_decode_one(it[0], it[1])
		if Time.get_ticks_msec() - t0 >= budget:
			break


func _decode_one(job: Dictionary, body: PackedByteArray) -> void:
	var f := str(job.file)
	if job.tex == null:  # nhạc
		var s: AudioStream = null
		if f.ends_with(".ogg"):
			s = AudioStreamOggVorbis.load_from_buffer(body)
		elif f.ends_with(".mp3"):
			var mp := AudioStreamMP3.new()
			mp.data = body
			s = mp
		if s == null:
			stats.fail = int(stats.fail) + 1
			_note("giải mã nhạc lỗi %s" % f)
		else:
			stats.ok = int(stats.ok) + 1
		_finish(job, s)
		return
	var img := Image.new()
	var err := ERR_FILE_UNRECOGNIZED
	if f.ends_with(".webp"):
		err = img.load_webp_from_buffer(body)
	elif f.ends_with(".png"):
		err = img.load_png_from_buffer(body)
	if err != OK or img.is_empty():
		stats.fail = int(stats.fail) + 1
		_note("giải mã ảnh lỗi %s (%d)" % [f, err])
		return
	var t: ImageTexture = job.tex
	var full := Vector2i(t.get_size())  # size override = kích thước ảnh gốc
	t.set_image(img)
	if img.get_size() != full:
		t.set_size_override(full)  # bản nửa: toạ độ vẫn theo ảnh gốc
	t.set_meta(META_OK, true)
	t.emit_changed()
	stats.ok = int(stats.ok) + 1


func _finish(job: Dictionary, s) -> void:
	if job.tex == null:
		_audio_wait.erase(job.path)
		for cb in job.cbs:
			if (cb as Callable).is_valid():
				cb.call(s)


static func _note(msg: String) -> void:
	if OS.has_feature("web"):
		JavaScriptBridge.eval("window.tqLog && tqLog.add('game', %s)" % JSON.stringify(msg), true)
	else:
		print("Assets: ", msg)
