extends Node
## WebSocket JSON client. Mỗi frame text = 1 JSON object có field "t".

signal message(t: String, data: Dictionary)
signal connected
signal disconnected(reason: String)
## Mỗi message client gửi đi (smoke kiểm nút UI gửi đúng gói).
signal sent(t: String, data: Dictionary)

const DEFAULT_URL := "ws://127.0.0.1:7777"

var url: String = DEFAULT_URL


## Bản Web: server đi chung địa chỉ trang qua nginx, ở "<thư mục trang>/ws" —
## chạy ở gốc (Docker local) → /ws; chạy ở pagodaonline.site/tamquoc/ → /tamquoc/ws.
func default_url() -> String:
	if OS.has_feature("web"):
		var proto = JavaScriptBridge.eval("location.protocol")
		var host = JavaScriptBridge.eval("location.host")
		var path = JavaScriptBridge.eval("location.pathname")
		if typeof(host) == TYPE_STRING and host != "":
			var dir := str(path) if typeof(path) == TYPE_STRING else "/"
			dir = dir.substr(0, dir.rfind("/") + 1)  # bỏ "index.html" nếu có
			if dir == "":
				dir = "/"
			return ("wss://" if str(proto) == "https:" else "ws://") + host + dir + "ws"
	return DEFAULT_URL
var latency_ms: int = -1
## Lần đăng nhập gần nhất (name/pass/cls/gender) — main.gd dùng để tự kết nối lại. Xoá khi đăng xuất.
var last_login: Dictionary = {}
var last_login_t := "login"  ## "acc_login" / "acc_token" (+ "enter" = nhân vật đang chơi) hoặc "login" cũ

var _ws: WebSocketPeer = null
var _active := false
var _open := false
var _queue: Array = []
var _ping_t := 0.0
## Phát hiện kết nối chết: server trả pong mỗi lần ping (5 s) và gửi snap liên tục → im quá DEAD_MS là đứt (điện thoại
## khoá màn hình / ẩn trình duyệt: mạng bị cắt mà trang không nhận sự kiện đóng) → tự đóng để main.gd kết nối lại.
const DEAD_MS := 12000
var _last_rx := 0
var _last_frame := 0


func connect_to(u: String) -> void:
	close()
	url = u.strip_edges()
	if url == "":
		url = default_url()
	_ws = WebSocketPeer.new()
	_ws.inbound_buffer_size = 8 * 1024 * 1024
	_ws.outbound_buffer_size = 1024 * 1024
	_ws.max_queued_packets = 8192
	var err := _ws.connect_to_url(url)
	if err != OK:
		_ws = null
		disconnected.emit("Không kết nối được %s (lỗi %d)" % [url, err])
		return
	_active = true
	_open = false


func close() -> void:
	if _ws != null:
		_ws.close()
	_ws = null
	_active = false
	_open = false
	_queue.clear()


func is_open() -> bool:
	return _open


## Gửi 1 message. Mọi số nguyên phải được int() trước khi gửi (serde không nhận 5.0).
func send(t: String, data: Dictionary = {}) -> void:
	var d := data.duplicate()
	if t == "login" or t == "acc_login" or t == "acc_token":
		last_login = data.duplicate()
		last_login_t = t  # để tự đăng nhập lại khi mất kết nối (main.gd)
	d["t"] = t
	sent.emit(t, d)
	var txt := JSON.stringify(d)
	if _open:
		_ws.send_text(txt)
	elif _active:
		_queue.append(txt)


func _process(delta: float) -> void:
	if _ws == null:
		return
	_ws.poll()
	var now := Time.get_ticks_msec()
	if now - _last_frame > 3000:
		# trang vừa bị đóng băng (khoá màn hình / chuyển app) → tính lại từ bây giờ và hỏi server ngay
		WebLog.note("trang bị đóng băng %d s" % ((now - _last_frame) / 1000))
		_last_rx = now
		_ping_t = 5.0
	_last_frame = now
	var st := _ws.get_ready_state()
	if st == WebSocketPeer.STATE_OPEN:
		if not _open:
			_last_rx = now
			_open = true
			for q in _queue:
				_ws.send_text(q)
			_queue.clear()
			connected.emit()
		while _ws != null and _ws.get_available_packet_count() > 0:
			var pkt := _ws.get_packet()
			_last_rx = now
			var parsed = JSON.parse_string(pkt.get_string_from_utf8())
			if parsed is Dictionary:
				var t: String = str(parsed.get("t", ""))
				if t == "pong":
					latency_ms = Time.get_ticks_msec() - int(parsed.get("c", 0))
				message.emit(t, parsed)
		if _ws == null:
			return
		if now - _last_rx > DEAD_MS:
			close()
			disconnected.emit("Mất kết nối máy chủ")
			return
		_ping_t += delta
		if _ping_t >= 5.0:
			_ping_t = 0.0
			send("ping", {"c": Time.get_ticks_msec()})
	elif st == WebSocketPeer.STATE_CLOSED:
		var was_open := _open
		var code := _ws.get_close_code()
		_ws = null
		_active = false
		_open = false
		if was_open:
			disconnected.emit("Mất kết nối máy chủ (mã %d)" % code)
		else:
			disconnected.emit("Không kết nối được %s" % url)
