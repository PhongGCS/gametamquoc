extends Node
## Ô nhập HTML thật phủ đúng lên các LineEdit (chỉ bản web trên màn cảm ứng).
## Lý do: bàn phím ảo của Godot web gọi focus() ở frame sau, ngoài thao tác chạm của người dùng,
## nên Safari/iOS (và vài trình duyệt Android) không bật bàn phím. Chạm thẳng vào <input> thật thì luôn bật.
## Chữ gõ vào <input> được chép sang LineEdit (LineEdit vẫn vẽ chữ / dấu chấm mật khẩu như cũ).

signal submitted

var _fields: Array = []  # [{edit, el, cbs}]
var _doc = null
var _canvas = null


static func wanted() -> bool:
	return OS.has_feature("web") and DisplayServer.is_touchscreen_available()


func _ready() -> void:
	_doc = JavaScriptBridge.get_interface("document")
	_canvas = _doc.querySelector("canvas") if _doc else null


func add(edit: LineEdit, secret := false) -> void:
	if _doc == null:
		return
	var el = _doc.createElement("input")
	el.type = "password" if secret else "text"
	el.value = edit.text
	el.setAttribute("autocomplete", "off")
	el.setAttribute("autocapitalize", "off")
	el.setAttribute("autocorrect", "off")
	el.setAttribute("spellcheck", "false")
	# gần như trong suốt (iOS không cho focus phần tử opacity 0); font 16px để Safari không tự phóng to trang
	el.style.cssText = "position:fixed;z-index:10;opacity:0.02;border:0;outline:0;padding:0;margin:0;" \
		+ "background:transparent;color:transparent;caret-color:transparent;font-size:16px;"
	_doc.body.appendChild(el)
	var on_input := JavaScriptBridge.create_callback(func(_a):
		edit.text = str(el.value)
		edit.caret_column = edit.text.length())
	var on_key := JavaScriptBridge.create_callback(func(a):
		if a.size() > 0 and str(a[0].key) == "Enter":
			el.blur()
			submitted.emit())
	var on_focus := JavaScriptBridge.create_callback(func(_a): edit.grab_focus())
	el.oninput = on_input
	el.onkeydown = on_key
	el.onfocus = on_focus
	_fields.append({"edit": edit, "el": el, "cbs": [on_input, on_key, on_focus]})


## Godot đổi chữ trong LineEdit (vd. điền tên đã lưu) → chép sang <input>.
func sync_from_edits() -> void:
	for f in _fields:
		f.el.value = f.edit.text


func _process(_d: float) -> void:
	if _fields.is_empty() or _canvas == null:
		return
	var cr = _canvas.getBoundingClientRect()
	var cw := float(_canvas.width)
	if cw <= 0.0:
		return
	var k := float(cr.width) / cw  # pixel cửa sổ Godot → pixel CSS
	var xf := get_viewport().get_final_transform()
	for f in _fields:
		var e: LineEdit = f.edit
		var st = f.el.style
		if not e.is_visible_in_tree() or not e.editable:
			st.display = "none"
			continue
		var r := e.get_global_rect()
		var p := xf * (e.get_global_transform_with_canvas().origin)
		var sz := xf.basis_xform(r.size)
		st.display = "block"
		st.left = "%.1fpx" % (float(cr.left) + p.x * k)
		st.top = "%.1fpx" % (float(cr.top) + p.y * k)
		st.width = "%.1fpx" % (sz.x * k)
		st.height = "%.1fpx" % (sz.y * k)


func _exit_tree() -> void:
	for f in _fields:
		f.el.remove()
	_fields.clear()
