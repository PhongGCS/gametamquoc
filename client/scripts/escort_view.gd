extends Node2D
## Đoàn hộ tống Sử Ký (gói `quest_escort`, 4 lần/giây — không có trong snap): sprite theo `who`, thanh máu,
## nội suy vị trí; cờ đích `to` vẽ dưới đất.

var qid := ""
var who := ""
var code := ""  # mã sheet npc_<…> / mount_<…>; rỗng → vẽ hình tròn
var target := Vector2.ZERO
var to := Vector2.ZERO
var hp := 1.0
var hp_max := 1.0
var t := 0.0
var _flip := false


## `who` trong escorts.tsv là mô tả tự do ("đoàn ngựa Trung Sơn…", "dân chạy loạn…"): đoán sprite theo từ khoá.
static func pick_code(w: String) -> String:
	var s := w.to_lower()
	if not s.contains(" ") and SpriteSheets.tex("npc_%s_down" % s) != null:
		return "npc_" + s
	var rules := [["ngựa", "mount_ngua_nau"], ["xe", "npc_dan_chay_loan"], ["thuyền", "npc_dan_chay_loan"],
		["dân", "npc_dan_chay_loan"], ["lão", "npc_lao_nong"], ["thiếu đế", "npc_thieu_de"], ["vương", "npc_tran_luu_vuong"]]
	for r in rules:
		if s.contains(r[0]) and (SpriteSheets.tex(r[1] + "_down") != null or SpriteSheets.tex(r[1] + "_side") != null):
			return r[1]
	return "npc_dan_chay_loan" if SpriteSheets.tex("npc_dan_chay_loan_down") != null else ""


func update(d: Dictionary) -> void:
	who = str(d.get("who", who))
	if code == "":
		code = pick_code(who)
	var p := Vector2(float(d.get("x", 0)), float(d.get("y", 0)))
	if target == Vector2.ZERO:
		position = p
	if absf(p.x - target.x) > 1.0:
		_flip = p.x < target.x
	target = p
	hp = float(d.get("hp", hp))
	hp_max = maxf(1.0, float(d.get("max", hp_max)))
	var tt = d.get("to", null)
	if tt is Array and tt.size() >= 2:
		to = Vector2(float(tt[0]), float(tt[1]))


func _process(delta: float) -> void:
	t += delta
	position = position.lerp(target, minf(1.0, delta * 5.0))
	queue_redraw()


func _draw() -> void:
	# cờ đích (toạ độ tương đối)
	if to != Vector2.ZERO:
		var g := to - position
		draw_arc(g, 40, 0, TAU, 28, Color(Pal.UI_TITLE, 0.7), 3)
		draw_line(g, g + Vector2(0, -60), Pal.UI_WOOD, 3)
		draw_colored_polygon(PackedVector2Array([g + Vector2(0, -60), g + Vector2(30, -50), g + Vector2(0, -40)]), Pal.UI_HP)
	var moving := position.distance_to(target) > 2.0
	var ok := false
	if code != "":
		var dir := "side" if code.begins_with("mount_") else "down"
		ok = SpriteSheets.draw_frame(self, code, dir, "walk" if moving and code.begins_with("mount_") else "idle", t, _flip and code.begins_with("mount_"))
	if not ok:
		draw_circle(Vector2(0, -30), 22, Pal.UI_PAPER)
		draw_arc(Vector2(0, -30), 22, 0, TAU, 20, Pal.OUTLINE, 3)
	# thanh máu + tên
	var w := 80.0
	var r := Rect2(-w / 2, -128, w, 9)
	draw_rect(r.grow(2), Pal.OUTLINE)
	draw_rect(Rect2(r.position, Vector2(w * clampf(hp / hp_max, 0, 1), r.size.y)), Pal.UI_GOOD)
	var nm := who if who.length() <= 28 else who.left(26) + "…"
	draw_string_outline(G.font, Vector2(-120, -136), nm, HORIZONTAL_ALIGNMENT_CENTER, 240, 14, 3, Pal.OUTLINE)
	draw_string(G.font, Vector2(-120, -136), nm, HORIZONTAL_ALIGNMENT_CENTER, 240, 14, Pal.UI_GOOD)
