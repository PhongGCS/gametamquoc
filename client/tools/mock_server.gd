extends SceneTree
## Mock server tối giản để thử client không cần Rust:
##   godot --headless --path client --script res://tools/mock_server.gd
## Nhận login → gửi welcome (defs/map giả trong smoke.gd) + me + snap 10Hz; in mọi message client gửi.

var tcp := TCPServer.new()
var peers: Array = []
var smoke = null
var t := 0.0
var snap_t := 0.0


func _init() -> void:
	smoke = load("res://scripts/fake_data.gd")
	var port := int(OS.get_environment("PORT")) if OS.get_environment("PORT") != "" else 7777
	var err := tcp.listen(port, "127.0.0.1")
	print("MOCK listen %d -> %d" % [port, err])


func _process(delta: float) -> bool:
	t += delta
	while tcp.is_connection_available():
		var ws := WebSocketPeer.new()
		ws.outbound_buffer_size = 8 * 1024 * 1024
		ws.accept_stream(tcp.take_connection())
		peers.append({"ws": ws, "in": false})
	snap_t += delta
	for p in peers:
		var ws: WebSocketPeer = p.ws
		ws.poll()
		if ws.get_ready_state() != WebSocketPeer.STATE_OPEN:
			continue
		while ws.get_available_packet_count() > 0:
			var txt := ws.get_packet().get_string_from_utf8()
			print("MOCK recv ", txt)
			var d = JSON.parse_string(txt)
			if d is Dictionary and d.get("t") == "login":
				ws.send_text(JSON.stringify({"t": "welcome", "id": 1, "defs": smoke.defs(), "map": smoke.map()}))
				var me: Dictionary = smoke.me(str(d.get("cls", "chien")))
				me["name"] = d.get("name", "")
				ws.send_text(JSON.stringify(me))
				p["in"] = true
			elif d is Dictionary and d.get("t") == "ping":
				ws.send_text(JSON.stringify({"t": "pong", "c": d.get("c")}))
		if p["in"] and snap_t >= 0.1:
			ws.send_text(JSON.stringify(smoke.snap(t)))
	if snap_t >= 0.1:
		snap_t = 0.0
	return t > float(OS.get_environment("MOCK_SECS") if OS.get_environment("MOCK_SECS") != "" else "1e9")
