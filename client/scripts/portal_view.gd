extends Node2D
## Cổng sang bản đồ khác ở mép map (`map.portals[]`): vùng sáng nhấp nháy + cổng gỗ hai cột + biển tên map đích.
## Đi vào `rect` là server chuyển map. Có `assets/sprites/prop_portal.png` → vẽ ảnh đó (nhìn chính diện, pivot giữa
## cạnh dưới, đặt ở mép trong vùng kích hoạt); không có thì vẽ procedural. Vẽ dưới lớp y-sort (nhân vật luôn đè lên cổng).

var rect := Rect2()
var label := ""
var edge := "n"  # n | s | e | w — mép bản đồ chứa cổng
var tex: Texture2D = null
var _t := 0.0


func setup(p: Dictionary, map_size: Vector2) -> void:
	var a = p.get("rect", [])
	if a is Array and a.size() >= 4:
		rect = Rect2(float(a[0]), float(a[1]), float(a[2]), float(a[3]))
	label = str(p.get("label", p.get("to", "")))
	if rect.position.y <= 1.0:
		edge = "n"
	elif rect.end.y >= map_size.y - 1.0:
		edge = "s"
	elif rect.position.x <= 1.0:
		edge = "w"
	else:
		edge = "e"
	tex = SpriteSheets.tex("prop_portal")


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


## Hướng từ mép vào trong map.
func _inward() -> Vector2:
	match edge:
		"n":
			return Vector2.DOWN
		"s":
			return Vector2.UP
		"w":
			return Vector2.RIGHT
	return Vector2.LEFT


func _draw() -> void:
	var c := rect.get_center()
	var inward := _inward()
	var along := inward.orthogonal()  # dọc theo mép
	var span: float = rect.size.x if edge in ["n", "s"] else rect.size.y
	var pulse := 0.5 + 0.5 * sin(_t * 3.0)
	# 1) vùng sáng trên mặt đất: lớp ngoài mờ, lớp trong sáng hơn
	var glow := rect.grow(40)
	draw_rect(glow, Color(Pal.FX_WIND[1], 0.10 + 0.06 * pulse))
	draw_rect(rect.grow(14), Color(Pal.FX_WIND[1], 0.22 + 0.10 * pulse))
	draw_rect(rect, Color(Pal.FX_WIND[0], 0.30 + 0.15 * pulse))
	# vệt sáng bay ra mép
	for i in 6:
		var k := fmod(_t * 0.6 + i / 6.0, 1.0)
		var off := along * (span * (i / 5.0 - 0.5) * 0.8)
		var p := c + off + inward * (rect.size.dot(inward.abs()) * 0.5 + 60) * (1.0 - k) - inward * 20
		draw_circle(p, 6 + 4 * (1.0 - k), Color(Pal.FX_WIND[0], 0.6 * (1.0 - k)))
	# 2) cổng: chân cổng ở mép trong của vùng kích hoạt
	var base := c + inward * (rect.size.dot(inward.abs()) * 0.5 + 30)
	if tex != null:
		# ảnh cổng nhìn chính diện, chân cổng đặt ở mép trong; cổng ở mép trái/phải vẽ hẹp hơn
		var tw: float = span + 40 if edge in ["n", "s"] else 220.0
		var sz := Vector2(tw, tw * tex.get_height() / max(1.0, float(tex.get_width())))
		draw_texture_rect(tex, Rect2(base.x - sz.x / 2, base.y - sz.y, sz.x, sz.y), false)
	else:
		_gate(base, along, span)
	# 3) biển tên map đích
	var lp := base + inward * 70
	if edge == "s":
		lp = base - Vector2(0, 190)
	var txt := "⇄ " + label
	var fs := 26
	var w := G.title_font.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x + 28
	var box := Rect2(lp - Vector2(w / 2, 22), Vector2(w, 40))
	draw_rect(box.grow(3), Pal.OUTLINE)
	draw_rect(box, Pal.UI_WOOD)
	draw_rect(box.grow(-3), Pal.UI_GOLD, false, 2)
	draw_string_outline(G.title_font, Vector2(box.position.x, box.position.y + 29), txt, HORIZONTAL_ALIGNMENT_CENTER, w, fs, 5, Pal.OUTLINE)
	draw_string(G.title_font, Vector2(box.position.x, box.position.y + 29), txt, HORIZONTAL_ALIGNMENT_CENTER, w, fs, Pal.UI_TITLE)


## Cổng gỗ procedural: 2 cột ở hai đầu cổng + xà ngang (cổng ngang) / mái nhỏ trên mỗi cột (cổng dọc).
func _gate(base: Vector2, along: Vector2, span: float) -> void:
	var half := span / 2 + 14
	var posts := [base + along * half, base - along * half]
	var h := 150.0
	var vertical := edge in ["n", "s"]
	for pp in posts:
		var p: Vector2 = pp
		Cel.ellipse(self, p, 22, 8, Pal.FOOT_SHADOW)
		Cel.rect(self, Rect2(p.x - 12, p.y - h, 24, h), Pal.CHIEN[0])
		Cel.rect(self, Rect2(p.x - 18, p.y - 14, 36, 14), Pal.shade(Pal.WOOD_WALL))
		if not vertical:
			Cel.poly(self, PackedVector2Array([Vector2(p.x - 34, p.y - h + 4), Vector2(p.x, p.y - h - 26), Vector2(p.x + 34, p.y - h + 4)]), Pal.ROOF)
		# đèn lồng trên cột
		draw_circle(Vector2(p.x, p.y - h * 0.6), 18, Color(Pal.FX_FIRE[1], 0.25 + 0.1 * sin(_t * 5)))
		Cel.ellipse(self, Vector2(p.x, p.y - h * 0.6), 8, 10, Pal.FX_FIRE[1])
	if vertical:
		var a: Vector2 = posts[0]
		var b: Vector2 = posts[1]
		var l: float = min(a.x, b.x) - 30
		var r: float = max(a.x, b.x) + 30
		Cel.rect(self, Rect2(l, a.y - h - 6, r - l, 22), Pal.CHIEN[0])
		Cel.poly(self, PackedVector2Array([Vector2(l - 20, a.y - h - 6), Vector2(r + 20, a.y - h - 6), Vector2(r, a.y - h - 34), Vector2(l, a.y - h - 34)]), Pal.ROOF)
		# màn sáng giữa hai cột
		draw_rect(Rect2(l + 40, a.y - h + 16, r - l - 80, h - 16), Color(Pal.FX_WIND[0], 0.12 + 0.08 * sin(_t * 3)))
