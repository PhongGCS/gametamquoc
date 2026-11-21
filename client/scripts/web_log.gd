class_name WebLog
## Nhật ký lỗi bản web: gửi sự kiện + số đo bộ nhớ sang deploy/web/tq-log.js (nạp trước Godot, ghi vào localStorage).
## Điện thoại hết bộ nhớ thì trình duyệt giết tab không báo gì → lần mở sau game hiện bảng "Lần trước game bị tắt bất
## thường" kèm nút Sao chép; xem lại ở Kênh & cài đặt → Nhật ký lỗi. Ngoài web: không làm gì.


static func on() -> bool:
	return OS.has_feature("web")


## Sự kiện quan trọng (qua cổng, mất kết nối…): JS lưu ngay — tab bị giết ngay sau đó vẫn còn dòng này.
static func note(msg: String) -> void:
	if on():
		JavaScriptBridge.eval("window.tqLog && tqLog.add('game', %s)" % JSON.stringify(msg), true)


## Trạng thái mới nhất (bản đồ, bộ nhớ, fps…) — đi kèm mỗi lần JS lưu (2 s một lần).
static func state(d: Dictionary) -> void:
	if on():
		JavaScriptBridge.eval("window.tqLog && tqLog.state(%s)" % JSON.stringify(d), true)


static func show() -> void:
	if on():
		JavaScriptBridge.eval("window.tqLog && tqLog.show()", true)


static func available() -> bool:
	return on() and JavaScriptBridge.eval("!!window.tqLog", true) == true


## Số đo bộ nhớ: img = texture trên GPU (ảnh giải nén RGBA), wasm = bộ nhớ bản web (chỉ tăng, không co lại).
static func mem() -> Dictionary:
	var d := {"img_mb": int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576)}
	if on():
		var heap = JavaScriptBridge.eval("(function () { try { return engine.rtenv.HEAPU8.length; } catch (e) { return 0; } })()", true)
		if (heap is int or heap is float) and heap > 0:
			d["wasm_mb"] = int(heap / 1048576)
	return d


static func mem_text() -> String:
	var m := mem()
	return "ảnh %d MB, wasm %d MB" % [int(m.get("img_mb", 0)), int(m.get("wasm_mb", 0))]
