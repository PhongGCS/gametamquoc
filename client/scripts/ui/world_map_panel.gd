extends "res://scripts/ui/base_panel.gd"
## Bản đồ thế giới: hàng nút 7 vùng ở trên; mỗi vùng các map (welcome.maps) là các ô xếp theo (gx, gy),
## nối nhau bằng cổng; ô đang đứng sáng lên. Vùng chưa đủ cấp (theo trạm dịch) nút mờ nhưng vẫn xem được.

const REGIONS := [
	["Trác Quận", 1, 12], ["Quảng Tông", 12, 30], ["Lạc Dương – Hổ Lao", 30, 60], ["Từ Châu – Hạ Bì", 60, 90],
	["Quan Độ – Hà Bắc", 90, 120], ["Kinh Châu – Xích Bích", 120, 150], ["Ích Châu – Hán Trung", 150, 180],
]

var view: WorldView
var tabs: Array = []


func build() -> void:
	set_title("Bản đồ thế giới")
	body.add_child(UI.label("Đi vào cổng sáng ở mép bản đồ để sang map kế bên. Sang vùng khác: Trạm dịch trong thành.", 16, Pal.UI_TEXT_DIM))
	var grid := GridContainer.new()
	grid.columns = 4
	grid.add_theme_constant_override("h_separation", 6)
	grid.add_theme_constant_override("v_separation", 6)
	body.add_child(grid)
	for i in REGIONS.size():
		var r: Array = REGIONS[i]
		var b := UI.btn("%d. %s\ncấp %d–%d" % [i + 1, r[0], r[1], r[2]], _pick.bind(i + 1), 0.0, 56.0)
		b.toggle_mode = true
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.add_theme_font_size_override("font_size", 14)
		grid.add_child(b)
		tabs.append(b)
	view = WorldView.new()
	view.size_flags_vertical = Control.SIZE_EXPAND_FILL
	view.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	view.custom_minimum_size = Vector2(560, 380)
	body.add_child(view)
	_pick(int(G.map.get("region", 1)))


## Cấp tối thiểu mở vùng = min_lv của trạm dịch đi tới map thuộc vùng đó.
func _region_min_lv(reg: int) -> int:
	for t in G.defs.get("travel", []):
		if not (t is Dictionary):
			continue
		for m in G.maps:
			if m is Dictionary and str(m.get("id", "")) == str(t.get("map", "")) and int(m.get("region", 1)) == reg:
				return int(t.get("min_lv", 0))
	return int(REGIONS[reg - 1][1]) if reg >= 1 and reg <= REGIONS.size() else 0


func _pick(reg: int) -> void:
	view.region = reg
	var lv := int(G.me.get("lv", 1))
	var cur := int(G.map.get("region", 1))
	for i in tabs.size():
		var b: Button = tabs[i]
		b.set_pressed_no_signal(i + 1 == reg)
		var locked := lv < _region_min_lv(i + 1)
		b.modulate = Color(1, 1, 1, 0.45) if locked else Color.WHITE
		b.tooltip_text = ("Cần cấp %d" % _region_min_lv(i + 1)) if locked else ("Bạn đang ở vùng này" if i + 1 == cur else "")
	view.queue_redraw()


class WorldView extends Control:
	var region := 1

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _maps() -> Array:
		var out: Array = []
		var reg := region
		for m in G.maps:
			if m is Dictionary and int(m.get("region", 1)) == reg:
				out.append(m)
		if out.is_empty() and reg == int(G.map.get("region", 1)) and not G.map.is_empty():
			out.append({"id": G.map_id(), "name": G.map.get("name", ""), "lv_range": G.map.get("lv_range", [0, 0]), "gx": 0, "gy": 0, "links": [], "ground": "grass"})
		return out

	func _draw() -> void:
		var maps := _maps()
		if maps.is_empty():
			return
		# map Sử Ký gắn thêm ngoài chữ thập có thể có gx / gy âm (Lương Châu, Trường An) → dời gốc lưới
		var gx0 := 0
		var gy0 := 0
		for m in maps:
			gx0 = mini(gx0, int(m.get("gx", 0)))
			gy0 = mini(gy0, int(m.get("gy", 0)))
		var cols := 1
		var rows := 1
		for m in maps:
			cols = maxi(cols, int(m.get("gx", 0)) - gx0 + 1)
			rows = maxi(rows, int(m.get("gy", 0)) - gy0 + 1)
		var gap := 26.0
		var bw: float = min(220.0, (size.x - gap * (cols + 1)) / cols)
		var bh: float = min(120.0, (size.y - gap * (rows + 1)) / rows)
		var total := Vector2(cols * bw + (cols - 1) * gap, rows * bh + (rows - 1) * gap)
		var origin := (size - total) / 2
		var boxes: Dictionary = {}
		for m in maps:
			boxes[str(m.get("id", ""))] = Rect2(origin + Vector2((int(m.get("gx", 0)) - gx0) * (bw + gap), (int(m.get("gy", 0)) - gy0) * (bh + gap)), Vector2(bw, bh))
		# đường nối (cổng)
		for m in maps:
			var a: Rect2 = boxes[str(m.get("id", ""))]
			for to in m.get("links", []):
				if boxes.has(str(to)):
					var b: Rect2 = boxes[str(to)]
					draw_line(a.get_center(), b.get_center(), Pal.OUTLINE, 10)
					draw_line(a.get_center(), b.get_center(), Pal.FX_WIND[1], 6)
		var cur := G.map_id()
		var MR = preload("res://scripts/map_renderer.gd")
		for m in maps:
			var id := str(m.get("id", ""))
			var r: Rect2 = boxes[id]
			var here := id == cur
			var lv = m.get("lv_range", [0, 0])
			var lo := int(lv[0]) if lv is Array and lv.size() >= 2 else 0
			var hi := int(lv[1]) if lv is Array and lv.size() >= 2 else 0
			var ground := str(m.get("ground", "grass"))
			if here:
				draw_rect(r.grow(6), Color(Pal.UI_TITLE, 0.35 + 0.25 * sin(Time.get_ticks_msec() / 250.0)))
			draw_rect(r.grow(3), Pal.OUTLINE)
			draw_rect(r, MR.ground_color(ground).darkened(0.25))
			draw_rect(r, Pal.UI_TITLE if here else Pal.UI_GOLD, false, 3 if here else 2)
			var nm := str(m.get("name", id))
			draw_string_outline(G.title_font, Vector2(r.position.x, r.position.y + 34), nm, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 19, 4, Pal.OUTLINE)
			draw_string(G.title_font, Vector2(r.position.x, r.position.y + 34), nm, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 19, Pal.UI_TITLE if here else Pal.UI_TEXT)
			var sub := "An toàn · thành" if ground == "town" and hi == 0 else ("An toàn · quái cấp %d" % lo) if ground == "town" else ("Quái cấp %d" % lo if lo == hi else "Quái cấp %d–%d" % [lo, hi])
			draw_string_outline(G.font, Vector2(r.position.x, r.position.y + 62), sub, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 15, 3, Pal.OUTLINE)
			draw_string(G.font, Vector2(r.position.x, r.position.y + 62), sub, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 15, Pal.UI_TEXT)
			if here:
				var t := "● Bạn đang ở đây"
				draw_string_outline(G.font, Vector2(r.position.x, r.position.y + 90), t, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 15, 3, Pal.OUTLINE)
				draw_string(G.font, Vector2(r.position.x, r.position.y + 90), t, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 15, Pal.UI_GOOD)

	func _process(_d: float) -> void:
		queue_redraw()
