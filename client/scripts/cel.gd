class_name Cel
extends RefCounted
## Primitive vẽ theo STYLE_GUIDE: viền (OUTLINE) + cel-shade 2 tông, sáng từ trên-trái.
## Dùng cho map, node khai thác, UI vẽ tay. `ow` = độ dày viền (tileset/vật thể nền: 2px, màu tối của vật liệu).

static func circle(ci: CanvasItem, c: Vector2, r: float, base: Color, ow := 2.0, line: Color = Color(0, 0, 0, 0), shine := false) -> void:
	var lc := Pal.shade(Pal.shade(base)) if line.a == 0 else line
	ci.draw_circle(c, r + ow, lc)
	ci.draw_circle(c, r, Pal.shade(base))
	ci.draw_circle(c - Vector2(r, r) * 0.13, r * 0.84, base)
	if shine:
		ci.draw_circle(c + Vector2(-r * 0.4, -r * 0.42), max(1.5, r * 0.18), Pal.hi(base))


static func rect(ci: CanvasItem, rc: Rect2, base: Color, ow := 2.0, line: Color = Color(0, 0, 0, 0)) -> void:
	var lc := Pal.shade(Pal.shade(base)) if line.a == 0 else line
	ci.draw_rect(rc.grow(ow), lc)
	ci.draw_rect(rc, Pal.shade(base))
	ci.draw_rect(Rect2(rc.position, rc.size - Vector2(rc.size.x * 0.22, rc.size.y * 0.14)), base)


static func poly(ci: CanvasItem, pts: PackedVector2Array, base: Color, ow := 2.0, line: Color = Color(0, 0, 0, 0)) -> void:
	var lc := Pal.shade(Pal.shade(base)) if line.a == 0 else line
	var closed := pts.duplicate()
	closed.append(pts[0])
	ci.draw_colored_polygon(pts, base)
	var ctr := Vector2.ZERO
	for p in pts:
		ctr += p
	ctr /= pts.size()
	var sh := PackedVector2Array()
	for p in pts:
		var v := p - ctr
		sh.append(p if v.x + v.y > 0 else ctr + v * 0.2)
	if Geometry2D.triangulate_polygon(sh).size() > 0:
		ci.draw_colored_polygon(sh, Color(Pal.shade(base), 0.85))
	ci.draw_polyline(closed, lc, ow * 2)


static func ellipse(ci: CanvasItem, c: Vector2, rx: float, ry: float, col: Color) -> void:
	var pts := PackedVector2Array()
	for i in 24:
		var a := TAU * i / 24.0
		pts.append(c + Vector2(cos(a) * rx, sin(a) * ry))
	ci.draw_colored_polygon(pts, col)


static func text(ci: CanvasItem, pos: Vector2, s: String, sz: int, c: Color, w := 260.0) -> void:
	ci.draw_string_outline(G.font, pos + Vector2(-w / 2, 0), s, HORIZONTAL_ALIGNMENT_CENTER, w, sz, 4, Pal.OUTLINE)
	ci.draw_string(G.font, pos + Vector2(-w / 2, 0), s, HORIZONTAL_ALIGNMENT_CENTER, w, sz, c)
