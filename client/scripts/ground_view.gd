extends Node2D
## Đồ nằm trên đất (server gửi `ground`: [[id, item, qty, plus, x, y, locked], …]).
## Vẽ icon nhỏ nhấp nhô + vòng sáng theo độ hiếm; đồ của người khác (đang khoá) mờ đi.

const ICON := 34.0

var items: Array = []


func _ready() -> void:
	G.ground_changed.connect(_on_changed)
	_on_changed()


func _on_changed() -> void:
	items = G.ground_items
	queue_redraw()


func _process(_d: float) -> void:
	if not items.is_empty():
		queue_redraw()


## Món gần điểm chạm nhất (trong bán kính r) → mảng item, hoặc null.
func pick_at(wp: Vector2, r := 34.0):
	var best = null
	var bd := r
	for g in items:
		if not (g is Array) or g.size() < 6:
			continue
		var d := wp.distance_to(Vector2(float(g[4]), float(g[5])))
		if d < bd:
			bd = d
			best = g
	return best


func _draw() -> void:
	var t := Time.get_ticks_msec() / 1000.0
	for g in items:
		if not (g is Array) or g.size() < 7:
			continue
		var id := str(g[1])
		var pos := Vector2(float(g[4]), float(g[5]))
		var locked: bool = bool(g[6])
		var col := G.item_color(id)
		var bob := sin(t * 3.0 + float(g[0])) * 3.0
		draw_set_transform(pos + Vector2(0, 4), 0.0, Vector2(1.0, 0.4))
		draw_circle(Vector2.ZERO, 18.0, Color(0, 0, 0, 0.35))
		draw_set_transform(Vector2.ZERO)
		var a := 0.45 if locked else 1.0
		draw_circle(pos + Vector2(0, -10 + bob), 20.0, Color(col, (0.18 + 0.08 * sin(t * 4.0)) * a))
		var r := Rect2(pos + Vector2(-ICON / 2, -ICON / 2 - 10 + bob), Vector2(ICON, ICON))
		var tex := G.item_icon(id)
		if tex != null:
			var ts := Vector2(tex.get_size())
			if ts.x > 0 and ts.y > 0 and absf(ts.x - ts.y) > 1.0:
				var k: float = min(ICON / ts.x, ICON / ts.y)
				r = Rect2(r.get_center() - ts * k / 2, ts * k)
			draw_texture_rect(tex, r, false, Color(1, 1, 1, a))
		else:
			draw_rect(r, Color(col, 0.5 * a))
			draw_rect(r, Color(Pal.OUTLINE, a), false, 2)
		var qty := int(g[2])
		if qty > 1:
			var s := "x%d" % qty
			draw_string_outline(G.font, pos + Vector2(4, 12 + bob), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, 3, Pal.OUTLINE)
			draw_string(G.font, pos + Vector2(4, 12 + bob), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(Pal.UI_TEXT, a))
