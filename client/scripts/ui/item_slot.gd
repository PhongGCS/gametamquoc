extends Control
## Ô vật phẩm: viền theo độ hiếm, icon (nếu có `icon_<id>.png`) hoặc chữ viết tắt, số lượng, +cường hóa.

signal pressed

var stack = null  # {item, qty, plus} | null
var selected := false
var hint := false  # viền xanh: ô đích của món đang chọn trong túi (mặc vào sẽ nằm ở đây)
var caption := ""  # chữ mờ khi ô trống (vd "Vũ khí")


func _init(st = null, cap := "") -> void:
	stack = st
	caption = cap
	custom_minimum_size = Vector2(72, 72)
	size_flags_vertical = Control.SIZE_SHRINK_CENTER  # giữ ô vuông khi nằm trong hàng cao
	mouse_filter = Control.MOUSE_FILTER_STOP


func set_stack(st) -> void:
	stack = st
	queue_redraw()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and not event.pressed:
		pressed.emit()
		accept_event()


static func abbrev(n: String) -> String:
	var parts := n.split(" ", false)
	var s := ""
	for p in parts:
		s += p.substr(0, 1)
		if s.length() >= 3:
			break
	return s.to_upper()


func _draw() -> void:
	var r := Rect2(Vector2.ZERO, size)
	draw_rect(r, Pal.OUTLINE)
	draw_rect(r.grow(-2), Color(Pal.UI_WOOD, 0.9))
	if not (stack is Dictionary):
		if caption != "":
			var cl := _caption_lines(13)
			var y0 := size.y / 2 + 6 - 8.0 * (cl.size() - 1)
			for i in cl.size():
				draw_string(G.font, Vector2(0, y0 + 16.0 * i), cl[i], HORIZONTAL_ALIGNMENT_CENTER, size.x, 13, Pal.UI_LOCKED)
		if hint:
			draw_rect(r.grow(-2), Color(Pal.UI_GOOD, 0.9), false, 2)
		if selected:
			draw_rect(r.grow(-1), Pal.UI_TITLE, false, 3)
		return
	var id := str(stack.get("item", ""))
	var rc := G.stack_color(stack)  # đồ chế: màu phẩm chất của chiếc này
	var tex := G.item_icon(id)
	if tex != null:
		# icon vuông 64; sprite vũ khí (32×112) giữ tỉ lệ, căn giữa
		var ir := r.grow(-6)
		var ts := Vector2(tex.get_size())
		if ts.x > 0 and ts.y > 0 and absf(ts.x - ts.y) > 1.0:
			var k: float = min(ir.size.x / ts.x, ir.size.y / ts.y)
			ir = Rect2(ir.get_center() - ts * k / 2, ts * k)
		draw_texture_rect(tex, ir, false)
	else:
		draw_rect(r.grow(-7), Color(rc, 0.22))
		var ab := abbrev(G.item_name(id))
		draw_string_outline(G.font, Vector2(0, size.y / 2 + 8), ab, HORIZONTAL_ALIGNMENT_CENTER, size.x, 22, 4, Pal.OUTLINE)
		draw_string(G.font, Vector2(0, size.y / 2 + 8), ab, HORIZONTAL_ALIGNMENT_CENTER, size.x, 22, rc)
	draw_rect(r.grow(-3), rc, false, 2)
	var plus := int(stack.get("plus", 0))
	if plus > 0:
		draw_string_outline(G.font, Vector2(5, 18), "+%d" % plus, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, 3, Pal.OUTLINE)
		draw_string(G.font, Vector2(5, 18), "+%d" % plus, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Pal.UI_TITLE)
	var q := int(stack.get("qty", 1))
	if q > 1:
		draw_string_outline(G.font, Vector2(0, size.y - 6), str(q), HORIZONTAL_ALIGNMENT_RIGHT, size.x - 6, 15, 3, Pal.OUTLINE)
		draw_string(G.font, Vector2(0, size.y - 6), str(q), HORIZONTAL_ALIGNMENT_RIGHT, size.x - 6, 15, Pal.UI_TEXT)
	if hint and not selected:
		draw_rect(r.grow(-1), Color(Pal.UI_GOOD, 0.9), false, 2)
	if selected:
		draw_rect(r.grow(-1), Pal.UI_TITLE, false, 3)


## Chú thích ô trống: ô hẹp (hình nhân 56 px) mà chữ dài thì tách 2 dòng ở dấu cách gần giữa nhất.
func _caption_lines(fs: int) -> Array:
	if G.font == null or G.font.get_string_size(caption, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x <= size.x - 6:
		return [caption]
	var best := -1
	var mid := caption.length() / 2.0
	for i in caption.length():
		if caption[i] == " " and (best < 0 or absf(i - mid) < absf(best - mid)):
			best = i
	if best < 0:
		return [caption]
	return [caption.left(best), caption.substr(best + 1)]
