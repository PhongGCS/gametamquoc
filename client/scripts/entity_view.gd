extends Node2D
## Hiển thị 1 entity (người chơi / quái / NPC).
## Có sprite sheet trong assets/sprites → dùng sprite. Không có → vẽ placeholder procedural
## theo docs/STYLE_GUIDE.md: viền #2A1A12, cel-shade 2 tông (sáng từ trên-trái), chibi 2.5 đầu,
## người cao 96px, game tự vẽ bóng elip dưới chân. Màu chỉ lấy từ Pal.

var id: int = 0
var kind := "p"  # p | m | n
var info: Dictionary = {}
var is_me := false
var selected := false
var show_name := true  # world ẩn tên khi quá đông người
var lite := false  # người chơi khác vẽ gọn (đông người, ở xa — world.gd _apply_visibility)
var marker := ""  # NPC: "!" | "?" | "…"
var gather_progress := -1.0

var anim := "idle"
var dir := "down"
var facing := 1
var t := 0.0
var life := 0.0
var hurt_t := 0.0
var _buf: Array = []  # [[ticks_ms, Vector2], ...]
var _a := 1.0  # alpha hiện tại khi vẽ

const INTERP_DELAY := 110.0
const OW := Pal.OUTLINE_W

# Chiều cao theo STYLE_GUIDE §3 (px, từ chân tới đỉnh đầu)
const H_HUMAN := 96.0
const H_RABBIT := 44.0
const H_WOLF := 60.0
const BOSS_SCALE := 2.08  # ~200px

# Bong bóng chat trên đầu (kênh Gần / Thế giới): node con z_index cao → vẽ trên tên, cây, nhà
const BUBBLE_SECS := 5.0
const BUBBLE_MAX := 60
const BUBBLE_W := 230.0
const BUBBLE_FS := 15
var bubble_text := ""
var bubble_t := 0.0
var _bubble: Node2D
var _bubble_lines: PackedStringArray = []


func setup_from(e: Dictionary) -> void:
	kind = str(e.get("k", "p"))
	id = int(e.get("id", 0))
	info = e
	position = Vector2(float(e.get("x", 0)), float(e.get("y", 0)))
	_apply_state(e)


func push(e: Dictionary) -> void:
	info = e
	_buf.append([Time.get_ticks_msec(), Vector2(float(e.get("x", 0)), float(e.get("y", 0)))])
	while _buf.size() > 8:
		_buf.pop_front()
	_apply_state(e)


func latest_pos() -> Vector2:
	if _buf.is_empty():
		return position
	return _buf[-1][1]


func _apply_state(e: Dictionary) -> void:
	var a := str(e.get("a", "idle"))
	if a == "hurt":
		hurt_t = 0.18
		a = anim if anim != "hurt" else "idle"
	if a != anim:
		anim = a
		t = 0.0
	var f := int(e.get("f", facing))
	if f != 0:
		facing = 1 if f > 0 else -1
	dir = str(e.get("d", dir))


func flash() -> void:
	hurt_t = 0.18


func set_local_anim(a: String) -> void:
	if a != anim:
		anim = a
		t = 0.0


func _process(delta: float) -> void:
	t += delta
	life += delta
	if bubble_t > 0.0:
		bubble_t -= delta
		if bubble_t <= 0.0:
			_bubble.visible = false
		elif bubble_t < 0.4:
			_bubble.modulate.a = bubble_t / 0.4
	if kind == "p" and (not _embers.is_empty() or info.get("m", null) == "xich_tho"):
		_ember_tick(delta)
	if hurt_t > 0:
		hurt_t -= delta
		modulate = Color(1.7, 0.8, 0.75) if hurt_t > 0 else Color.WHITE
	if not is_me and kind != "n" and _buf.size() > 0:
		var rt := Time.get_ticks_msec() - INTERP_DELAY
		var p: Vector2 = _buf[-1][1]
		if rt < _buf[0][0]:
			p = _buf[0][1]
		else:
			for i in range(_buf.size() - 1, 0, -1):
				var a = _buf[i - 1]
				var b = _buf[i]
				if rt >= a[0] and rt <= b[0]:
					var k := 0.0 if b[0] == a[0] else float(rt - a[0]) / float(b[0] - a[0])
					p = a[1].lerp(b[1], k)
					break
		if p.distance_to(position) > 400:
			position = p
		else:
			position = position.lerp(p, min(1.0, delta * 20.0))
	if is_me or _on_screen():
		queue_redraw()


## Ngoài khung hình (+ lề cho boss / tên / bong bóng) thì khỏi chạy _draw: Godot vẫn gọi _draw cho node
## nằm ngoài màn hình nếu queue_redraw, mà vẽ ghép lớp nhân vật bằng GDScript tốn nhất trên web.
const CULL_MARGIN := 360.0


func _on_screen() -> bool:
	return get_viewport_rect().grow(CULL_MARGIN).has_point(get_global_transform_with_canvas().origin)


# ================================================================== vẽ

func _draw() -> void:
	_a = _alpha()
	var dead := anim == "dead"
	var sm := _size_mul()
	if selected:
		_ellipse(Vector2.ZERO, 32 * sm, 12 * sm, Color(Pal.UI_BAD, 0.22 + 0.12 * sin(life * 6)))
		_ellipse_line(Vector2.ZERO, 32 * sm, 12 * sm, Pal.UI_BAD, 2)
	if not dead:
		_ellipse(Vector2.ZERO, 22 * sm, 8 * sm, Pal.FOOT_SHADOW)  # bóng chân do game vẽ (§2)
	var height := H_HUMAN
	match kind:
		"p":
			height = _draw_player(dead)
		"m":
			height = _draw_monster()
		"n":
			height = _draw_npc()
	if not _embers.is_empty():
		_draw_embers()
	_draw_overhead(height, dead)
	if _bubble and bubble_t > 0.0:
		var g = info.get("g", null)
		_bubble.position = Vector2(0, -height - (44 if g is String and g != "" else 28))


func _size_mul() -> float:
	if kind == "m":
		var md := G.monster_def(info.get("mt", ""))
		if md.get("boss", false):
			return BOSS_SCALE
		return clamp(float(md.get("size", 1.0)), 0.6, 1.6)
	return 1.0


func _rot_dead() -> float:
	if anim != "dead":
		return 0.0
	return -PI / 2 * min(t / 0.35, 1.0) * facing


func _has_sprite(code: String) -> bool:
	return SpriteSheets.tex("%s_%s" % [code, dir]) != null or SpriteSheets.tex(code + "_down") != null


# ------------------------------------------------------------------ người chơi / quái / npc

func _draw_player(dead: bool) -> float:
	var cls := str(info.get("c", "chien"))
	var mount = info.get("m", null)
	var riding: bool = mount is String and mount != "" and not dead
	var moving := anim == "walk"
	var lift := 0.0
	var saddle := Vector2.ZERO
	if riding:
		saddle = _draw_horse(str(mount), moving)
		lift = -44.0
	var gender := str(info.get("s", "nam"))
	if gender != "nu":
		gender = "nam"
	var code := "hero_g2_body_" + gender  # thân trang bị v2 (bộ v1 hero_<hệ>_<giới> đã bỏ)
	# trang bị nhìn thấy được (PROTOCOL `ent.gear`): ghép lớp giáp/mũ/vũ khí; độ hiếm → vòng sáng chân + viền vũ khí
	# vẽ gọn (lite — đông người, ở xa; world.gd): bỏ đồ riêng → chỉ thân + tóc + vũ khí thường (ảnh dùng chung)
	var gear = null if lite else info.get("gear", null)
	var glow := Color(0, 0, 0, 0)
	if gear is Dictionary and gear.get("r", null) is String:
		glow = Pal.rarity_of(gear.r)
		glow.a = 0.75 + 0.25 * sin(life * 3.0)
		if not dead:
			_draw_rarity_aura(glow, {"#FF9A2E": 3, "#5FC95F": 6}.get(str(gear.r).to_upper(), 0))
	if _has_sprite(code):
		var sanim := anim
		var off := Vector2.ZERO
		if riding:
			sanim = "ride_walk" if moving else "ride_idle"
			# hông người cưỡi (64,106 trong ô 128) đặt đúng điểm yên ngựa
			var hip := SpriteSheets.hip_offset(code)
			if facing < 0 and dir == "side":
				hip.x = -hip.x
			off = saddle - hip
		var flip := facing < 0 and dir == "side"
		var fps := 12.0 if anim in ["atk", "cast"] else 10.0
		# chưa có đồ hiện hình (gear = null) vẫn ghép lớp: thân + tóc + vũ khí P1 theo hệ
		GearDraw.draw(self, cls, gender, gear if gear is Dictionary else {}, dir, sanim, t, flip, anim != "dead", fps,
				Color(1, 1, 1, _a), off, glow)
		if riding:
			_draw_mount_fg(str(mount), moving)
		return H_HUMAN - off.y
	_humanoid(_class_style(cls, gender), Vector2(0, lift), 1.0, riding)
	return H_HUMAN - lift


## Vòng sáng dưới chân theo phẩm chất đồ chế (Xanh / Cam + hạt sáng / Hoàn Mỹ xanh lá + nhiều hạt).
func _draw_rarity_aura(col: Color, n: int) -> void:
	var k := col.a
	_ellipse(Vector2.ZERO, 27, 10, Color(col, 0.13 * k * _a))
	_ellipse_line(Vector2.ZERO, 27, 10, Color(col, 0.55 * k * _a), 1.5)
	for i in n:
		var ph := fmod(life * 0.6 + float(i) / n, 1.0)
		var ang := TAU * float(i) / n + life * 0.8
		var p := Vector2(cos(ang) * 22.0, sin(ang) * 7.0 - ph * 70.0)
		draw_circle(p, 1.6, Color(col.lightened(0.4), (1.0 - ph) * 0.8 * _a))


## Nữ: chung màu hệ + loại vũ khí, khác tóc/dáng (YEU_CAU_SPRITE §1).
func _class_style(cls: String, gender := "nam") -> Dictionary:
	var st := _class_style_male(cls)
	if gender != "nu":
		return st
	st.thin = true
	st.female = true
	match cls:
		"muu":
			st.hat = "bun"  # búi cao cài trâm ngọc, váy dài
			st.hatc = Pal.HAN[0]
			st.robe = true
		"cung":
			st.hat = "braid"  # tóc tết dài, áo bó gọn
			st.hatc = Pal.CUNG[0]
		_:
			st.hat = "ponytail"  # đuôi ngựa cao buộc dải đỏ, giáp gọn
			st.hatc = Pal.CHIEN[0]
			st.weapon = "spear"
	return st


func _class_style_male(cls: String) -> Dictionary:
	match cls:
		"muu":
			return {"body": Pal.MUU[0], "trim": Pal.MUU[1], "legs": Pal.MUU[1], "metal": Pal.MUU[2],
				"hat": "scholar", "hatc": Pal.MUU[1], "weapon": "fan", "skin": Pal.SKIN, "hair": Pal.HAIR_BLACK,
				"glow": Pal.MUU[2], "robe": true}
		"cung":
			return {"body": Pal.CUNG[0], "trim": Pal.CUNG[1], "legs": Pal.CUNG[1], "metal": Pal.CUNG[2],
				"hat": "band", "hatc": Pal.CUNG[0], "weapon": "bow", "skin": Pal.SKIN, "hair": Pal.HAIR_BLACK,
				"glow": Pal.FX_WIND[1], "quiver": true}
	return {"body": Pal.CHIEN[0], "trim": Pal.CHIEN[2], "legs": Pal.CHIEN[1], "metal": Pal.CHIEN[2],
		"hat": "warrior", "hatc": Pal.CHIEN[0], "weapon": "glaive", "skin": Pal.SKIN, "hair": Pal.HAIR_BLACK,
		"glow": Pal.FX_FIRE[1], "armor": true}


func _monster_style(mt: String, boss: bool) -> Dictionary:
	if boss:
		return {"body": Pal.BOSS[1], "trim": Pal.BOSS[0], "legs": Pal.KHAN_VANG[1], "metal": Pal.BOSS[1],
			"hat": "turban", "hatc": Pal.BOSS[0], "weapon": "mace", "skin": Pal.SKIN_DARK, "hair": Pal.HAIR_BLACK,
			"glow": Pal.FX_EARTH[1], "cape": Pal.BOSS[2], "eye": Pal.BOSS_EYE, "armor": true, "wide": 1.35}
	if mt.contains("son_tac") or mt.contains("tac"):
		return {"body": Pal.SON_TAC[0], "trim": Pal.SON_TAC[1], "legs": Pal.SON_TAC[1], "metal": Pal.SON_TAC[0],
			"hat": "mask", "hatc": Pal.SON_TAC[2], "weapon": "axe", "skin": Pal.SKIN_DARK, "hair": Pal.HAIR_BLACK,
			"glow": Pal.FX_PHYS[1]}
	return {"body": Pal.KHAN_VANG[1], "trim": Pal.KHAN_VANG[0], "legs": Pal.KHAN_VANG[2], "metal": Pal.KHAN_VANG[2],
		"hat": "turban", "hatc": Pal.KHAN_VANG[0], "weapon": "spear", "skin": Pal.SKIN, "hair": Pal.HAIR_BLACK,
		"glow": Pal.KHAN_VANG[0], "thin": true}


func _draw_monster() -> float:
	var mt := str(info.get("mt", ""))
	var md := G.monster_def(mt)
	var boss: bool = md.get("boss", false)
	var sm := _size_mul()
	var code := ("boss_" if boss else "mon_") + mt
	if boss and not _has_sprite(code):
		# boss Sử Ký chỉ có mon_<mã>; hết cả hai mới dùng hình dự phòng
		code = "mon_" + mt if _has_sprite("mon_" + mt) else "boss_trinh_vien_chi"
	if _has_sprite(code):
		# tinh anh: cùng ô 128 với quái thường, game phóng 1,2×
		var mul := 1.2 if md.get("elite", false) else 1.0
		# "hide" = quái ẩn thân chưa lộ diện (server): vẽ mờ, khung idle
		var alpha := _a * (0.22 if anim == "hide" else 1.0)
		SpriteSheets.draw_frame(self, code, dir, anim, t, facing < 0 and dir == "side", not (anim in ["dead", "skill"]), 10.0, Color(1, 1, 1, alpha), Vector2.ZERO, mul)
		return (200.0 if boss else 96.0 * mul)
	if mt.contains("tho"):
		_draw_rabbit(sm)
		return H_RABBIT * sm
	if mt.contains("soi") or mt.contains("wolf"):
		_draw_wolf(sm)
		return H_WOLF * sm
	_humanoid(_monster_style(mt, boss), Vector2.ZERO, sm, false)
	return H_HUMAN * sm


## NPC là một vật (xe tù Lư Thực): prop_<x>_anim (dải ngang, ô vuông = chiều cao) hoặc prop_<x>.
func _draw_prop_npc(code: String) -> float:
	var anim_tx := SpriteSheets.tex(code + "_anim")
	var tx := anim_tx if anim_tx != null else SpriteSheets.tex(code)
	if tx == null:
		return H_HUMAN
	var sz := SpriteSheets.orig_size(tx)  # ảnh gốc (có thể đã cắt viền lúc build)
	var cell := Vector2(sz.y, sz.y)
	var frames := maxi(1, int(sz.x / sz.y)) if anim_tx != null else 1
	if anim_tx == null:
		cell = sz
	var f := int(t * 4.0) % frames
	var pv := SpriteSheets.pivot(code, cell)
	SpriteSheets.draw_cell(self, tx, Rect2(-pv, cell), Rect2(f * cell.x, 0, cell.x, cell.y), Color(1, 1, 1, _a))
	return pv.y - 20.0


func _draw_npc() -> float:
	var nid := str(info.get("id_str", ""))
	var spr := str(info.get("sprite", nid))
	if spr.begins_with("prop:"):
		return _draw_prop_npc("prop_" + spr.substr(5))
	var code := "npc_" + (spr if spr != "" else nid)
	if SpriteSheets.tex(code + "_down") == null:
		code = "npc_" + nid
	if SpriteSheets.tex(code + "_down") != null:
		SpriteSheets.draw_frame(self, code, "down", "idle", t, false)
		return H_HUMAN
	# NPC thành dùng màu Nhà Hán (§6)
	var st := {"body": Pal.HAN[0], "trim": Pal.HAN[2], "legs": Pal.HAN[1], "metal": Pal.HAN[2], "hat": "official",
		"hatc": Pal.HAN[1], "weapon": "none", "skin": Pal.SKIN, "hair": Pal.HAIR_BLACK, "glow": Pal.HAN[2], "robe": true}
	match nid:
		"luu_bi":
			st.weapon = "sword"
		"truong_phi":
			st.skin = Pal.SKIN_TAN; st.hat = "band"; st.hatc = Pal.HAN[1]; st.weapon = "spear"
			st.body = Pal.HAN[1]; st.robe = false; st.armor = true; st.beard = Pal.HAIR_BLACK
		"quan_vu":
			st.skin = Pal.SKIN_RED; st.hat = "band"; st.hatc = Pal.HAN[0]; st.weapon = "glaive"; st.beard = Pal.HAIR_BLACK
		"tho_ren":
			st.hat = "none"; st.weapon = "hammer"; st.body = Pal.CUNG[1]; st.robe = false; st.skin = Pal.SKIN_DARK
		"tap_hoa":
			st.hat = "merchant"; st.beard = Pal.HAIR_GREY; st.hair = Pal.HAIR_GREY; st.wide = 1.2
		"thuong_nhan":
			st.hat = "merchant"; st.body = Pal.HAN[1]
		"ma_phu":
			st.hat = "band"; st.robe = false; st.body = Pal.CUNG[1]
		"bang_hoi":
			st.hat = "warrior"; st.hatc = Pal.HAN[0]; st.armor = true; st.weapon = "flag"; st.robe = false
	_humanoid(st, Vector2.ZERO, 1.0, false)
	return H_HUMAN


# ------------------------------------------------------------------ người chibi (96px, đầu 38px)

func _humanoid(st: Dictionary, off: Vector2, sc: float, sitting: bool) -> void:
	var moving := anim == "walk"
	var ph := t * 11.0
	var swing := sin(ph) * (0.6 if moving else 0.0)
	var bob: float = (abs(sin(ph)) * -3.5) if moving else sin(life * 2.5) * 1.2  # §7: walk nhún 3-4px, idle 2-3px
	var wide := float(st.get("wide", 1.0))
	var thin := 0.85 if st.get("thin", false) else 1.0
	var bw := 16.0 * wide * thin  # nửa bề ngang thân
	draw_set_transform(off, _rot_dead(), Vector2(sc * facing, sc))
	var hip := Vector2(0, -28 + bob)
	var foot_l := Vector2(-6 + sin(ph) * 9 * (1.0 if moving else 0.0), 0)
	var foot_r := Vector2(6 - sin(ph) * 9 * (1.0 if moving else 0.0), 0)
	var legc: Color = st.legs
	# Áo choàng (sau thân)
	if st.has("cape"):
		_poly(PackedVector2Array([Vector2(-bw, -58 + bob), Vector2(bw, -58 + bob), Vector2(bw + 6 - swing * 4, -6),
			Vector2(-bw - 6 - swing * 4, -6)]), st.cape)
	if st.get("quiver", false):
		_rect(Rect2(-bw - 2, -66 + bob, 9, 30), Pal.CUNG[1], false)
	# Chân
	if sitting:
		_limb(hip + Vector2(-6, 0), Vector2(4, -14 + bob), 10, legc)
		_limb(hip + Vector2(6, 0), Vector2(14, -12 + bob), 10, legc)
	else:
		_limb(hip + Vector2(-6, 0), foot_l + Vector2(0, -4), 10, legc)
		_limb(hip + Vector2(6, 0), foot_r + Vector2(0, -4), 10, legc)
		_circle(foot_l + Vector2(1, -3), 5.5, Pal.UI_WOOD, false)
		_circle(foot_r + Vector2(1, -3), 5.5, Pal.UI_WOOD, false)
	# Thân
	var body: Color = st.body
	if anim == "cast":
		var g: Color = st.glow
		draw_circle(Vector2(0, -50), 38 + sin(t * 18) * 3, Color(g, 0.22 * _a))
	if st.get("robe", false) and not sitting:
		_poly(PackedVector2Array([Vector2(-bw, -36 + bob), Vector2(bw, -36 + bob), Vector2(bw + 4, -8), Vector2(-bw - 4, -8)]), body)
	_rect(Rect2(-bw, -60 + bob, bw * 2, 34), body, false)
	if st.get("armor", false):
		# vảy giáp: nét trong 1.5px dùng tông tối của mảng
		for r in 3:
			draw_line(Vector2(-bw + 3, -52 + r * 8 + bob), Vector2(bw - 3, -52 + r * 8 + bob), Color(Pal.shade(body), _a), 1.5)
	_rect(Rect2(-bw, -32 + bob, bw * 2, 6), st.trim, true)  # đai lưng (kim loại/nhấn)
	_circle(Vector2(-bw + 2, -56 + bob), 7, body if not st.get("armor", false) else st.metal, st.get("armor", false))
	_circle(Vector2(bw - 2, -56 + bob), 7, body if not st.get("armor", false) else st.metal, st.get("armor", false))
	# Tay + vũ khí (anticipation → duỗi mạnh nhất ở ~frame 4 / 0.2s)
	var back_sh := Vector2(-bw + 2, -54 + bob)
	var front_sh := Vector2(bw - 2, -54 + bob)
	var arm_ang := swing * 0.8
	match anim:
		"atk":
			var p: float = min(t / 0.35, 1.0)
			if p < 0.3:
				arm_ang = lerp(0.0, -2.4, p / 0.3)  # co về sau
			elif p < 0.6:
				arm_ang = lerp(-2.4, 1.1, (p - 0.3) / 0.3)  # tung đòn
			else:
				arm_ang = lerp(1.1, 0.3, (p - 0.6) / 0.4)
		"cast":
			arm_ang = -2.5 + sin(t * 10) * 0.2
		"gather":
			arm_ang = -1.9 + abs(sin(t * 5)) * 2.3
	_limb(back_sh, back_sh + Vector2(0, 20).rotated(-swing * 0.8), 9, Pal.shade(body))
	var hand := front_sh + Vector2(0, 20).rotated(arm_ang)
	_weapon("pickaxe" if anim == "gather" else str(st.get("weapon", "none")), hand, arm_ang)
	_limb(front_sh, hand, 9, body)
	_circle(hand, 5, st.skin, false)
	# Đầu: đường kính 38px, đỉnh đầu ở -96
	var head := Vector2(0, -77 + bob)
	var skin: Color = st.skin
	_circle(head, 19, skin, false)
	var hair: Color = st.hair
	if dir == "up":
		_circle(head + Vector2(0, -1), 18, hair, true)
	else:
		# mái tóc phía trên
		var hp := PackedVector2Array()
		for i in 13:
			var ang := PI + PI * i / 12.0
			hp.append(head + Vector2(cos(ang) * 19, sin(ang) * 19))
		hp.append(head + Vector2(10, -6))
		hp.append(head + Vector2(-10, -6))
		draw_colored_polygon(hp, Color(hair, _a))
		draw_circle(head + Vector2(-8, -13), 3, Color(Pal.hi(hair), _a))  # highlight tóc
		# Mắt to: tròng + 1 chấm sáng (§3)
		var eye_c: Color = st.get("eye", Pal.OUTLINE)
		if dir == "side":
			_eye(head + Vector2(8, 2), eye_c)
		else:
			_eye(head + Vector2(-7, 2), eye_c)
			_eye(head + Vector2(7, 2), eye_c)
		if st.has("beard"):
			var bc: Color = st.beard
			_poly(PackedVector2Array([head + Vector2(-10, 9), head + Vector2(10, 9), head + Vector2(3, 34), head + Vector2(-3, 34)]), bc)
	_hat(str(st.get("hat", "none")), head, st.hatc, st.metal, st.hair)
	draw_set_transform(Vector2.ZERO, 0, Vector2.ONE)


func _eye(p: Vector2, c: Color) -> void:
	draw_circle(p, 4, Color(c, _a))
	draw_circle(p + Vector2(-1.3, -1.5), 1.4, Color(Pal.hi(Pal.UI_PAPER), _a))


func _hat(h: String, head: Vector2, c: Color, metal: Color, hair: Color = Pal.HAIR_BLACK) -> void:
	match h:
		"ponytail":
			var sw := sin(life * 4 + t * 6) * 3
			_limb(head + Vector2(-4, -20), head + Vector2(-20 + sw, 18), 9, hair)
			_circle(head + Vector2(-2, -21), 7, hair, true)
			_limb(head + Vector2(-2, -20), head + Vector2(-14, -12 + sw * 0.5), 3, c)  # dải đỏ
			_limb(head + Vector2(-2, -20), head + Vector2(-10, -4 + sw * 0.5), 3, c)
		"bun":
			_circle(head + Vector2(0, -24), 11, hair, true)
			_limb(head + Vector2(-16, -28), head + Vector2(14, -20), 3, c)  # trâm ngọc
			draw_circle(head + Vector2(-16, -28), 4, Color(c, _a))
			draw_circle(head + Vector2(-17, -29), 1.5, Color(Pal.hi(c), _a))
		"braid":
			var sw2 := sin(life * 3) * 2
			for i in 4:
				_circle(head + Vector2(-14 + sw2 * i * 0.3, 6 + i * 9), 5.5 - i * 0.6, hair, false)
			_limb(head + Vector2(-19, -10), head + Vector2(19, -10), 4, c)
		"warrior":
			_rect(Rect2(head.x - 19, head.y - 13, 38, 7), c, false)
			_poly(PackedVector2Array([head + Vector2(-7, -19), head + Vector2(7, -19), head + Vector2(0, -34)]), metal, true)
		"scholar":
			_rect(Rect2(head.x - 12, head.y - 31, 24, 14), c, false)
			_rect(Rect2(head.x - 17, head.y - 19, 34, 5), c, false)
		"band":
			_rect(Rect2(head.x - 19, head.y - 13, 38, 6), c, false)
			_limb(head + Vector2(-17, -10), head + Vector2(-29, 2 + sin(life * 5) * 2), 4, c)
		"turban":
			_rect(Rect2(head.x - 20, head.y - 17, 40, 10), c, false)
			_limb(head + Vector2(-18, -12), head + Vector2(-32, 0 + sin(life * 6) * 3), 5, c)
		"mask":
			_rect(Rect2(head.x - 19, head.y + 3, 38, 11), c, false)
			_rect(Rect2(head.x - 19, head.y - 15, 38, 6), Pal.SON_TAC[1], false)
		"official":
			_rect(Rect2(head.x - 10, head.y - 33, 20, 16), c, false)
			_limb(head + Vector2(-22, -23), head + Vector2(22, -23), 3, c)
		"merchant":
			_circle(head + Vector2(0, -15), 14, c, false)


func _weapon(w: String, hand: Vector2, ang: float) -> void:
	var dv := Vector2(0, -1).rotated(ang + 0.6)
	var n := dv.orthogonal()
	var wood := Pal.CUNG[2]
	var steel := Pal.HAIR_GREY
	match w:
		"glaive":
			var top := hand + dv * 52
			_limb(hand - dv * 22, top, 5, wood)
			_poly(PackedVector2Array([top - dv * 4, top + n * 14, top + dv * 26 + n * 5]), steel, true)
		"spear":
			var top2 := hand + dv * 56
			_limb(hand - dv * 22, top2, 4, Pal.KHAN_VANG[2])
			_poly(PackedVector2Array([top2 + n * 5, top2 - n * 5, top2 + dv * 16]), steel, true)
		"fan":
			var c := hand + dv * 6
			var pts := PackedVector2Array([c])
			for i in 7:
				pts.append(c + dv.rotated(-0.7 + i * 0.233) * 26)
			_poly(pts, Pal.MUU[0])
			draw_circle(c, 3, Color(Pal.MUU[2], _a))
		"bow":
			var nb := Vector2(1, 0).rotated(ang * 0.3)
			var ctr := hand - nb * 9
			draw_arc(ctr, 30, nb.angle() - 1.2, nb.angle() + 1.2, 16, Color(Pal.OUTLINE, _a), 5 + OW)
			draw_arc(ctr, 30, nb.angle() - 1.2, nb.angle() + 1.2, 16, Color(Pal.CUNG[2], _a), 5)
			var p1 := ctr + Vector2.from_angle(nb.angle() - 1.2) * 30
			var p2 := ctr + Vector2.from_angle(nb.angle() + 1.2) * 30
			draw_line(p1, p2, Color(Pal.UI_PAPER, _a), 1.2)
		"axe":
			var top3 := hand + dv * 30
			_limb(hand - dv * 4, top3, 5, wood)
			_poly(PackedVector2Array([top3, top3 + n * 14 - dv * 5, top3 + n * 14 + dv * 9]), steel, true)
		"mace":
			var top4 := hand + dv * 42
			_limb(hand - dv * 6, top4, 6, Pal.BOSS[1])
			for i in 6:
				_circle(top4 + Vector2.from_angle(i * TAU / 6) * 12, 3.5, Pal.BOSS[1], true)
			_circle(top4, 12, Pal.BOSS[1], true)
		"sword":
			_limb(hand, hand + dv * 38, 4, steel)
			_limb(hand + n * 7, hand - n * 7, 4, Pal.HAN[2])
		"hammer":
			var top5 := hand + dv * 26
			_limb(hand, top5, 5, wood)
			_rect(Rect2(top5 - Vector2(10, 7), Vector2(20, 14)), Pal.MINE, true)
		"pickaxe":
			var top6 := hand + dv * 30
			_limb(hand, top6, 5, wood)
			var pk := PackedVector2Array([top6 - n * 16 - dv * 5, top6, top6 + n * 16 - dv * 5])
			draw_polyline(pk, Color(Pal.OUTLINE, _a), 5 + OW * 2)
			draw_polyline(pk, Color(steel, _a), 5)
		"flag":
			var top7 := hand + dv * 56
			_limb(hand - dv * 20, top7, 4, wood)
			_poly(PackedVector2Array([top7, top7 + n * 26 + Vector2(0, sin(life * 4) * 2), top7 + n * 26 - dv * 18, top7 - dv * 18]), Pal.HAN[0])


# ------------------------------------------------------------------ ngựa (dài ~140, cao ~100)

func _horse_colors(mount: String) -> Array:
	match mount:
		"ngua_o":
			return [Pal.HORSE_O, Pal.HORSE_O_SHEEN]
		"xich_tho":
			return [Pal.XICH_THO, Pal.FLAME_A]
	return [Pal.HORSE_NAU, Pal.HAIR_BLACK]


## Lớp phủ vẽ SAU người cưỡi: `mount_<id>_down_fg` (đầu + cổ ngựa, bắt buộc khi quay xuống) và
## `mount_<id>_up_fg` (mông + đuôi). Cùng ô / frame / vị trí với sheet ngựa (art/mount/notes.md).
func _draw_mount_fg(mount: String, moving: bool) -> void:
	if not (dir in ["down", "up"]):
		return
	var code := "mount_" + mount
	if SpriteSheets.tex("%s_%s_fg" % [code, dir]) == null:
		return
	SpriteSheets.draw_frame(self, code, dir + "_fg", "walk" if moving else "idle", t, false, true, 10.0, Color(1, 1, 1, _a))


## Tàn lửa Xích Thố: đốm lửa rơi lại phía sau khi đang phi (toạ độ thế giới, vẽ quy về gốc entity).
var _embers: Array = []
var _ember_t := 0.0


func _ember_tick(delta: float) -> void:
	var mount = info.get("m", null)
	var riding_xt: bool = kind == "p" and mount is String and mount == "xich_tho" and anim == "walk"
	if riding_xt:
		_ember_t -= delta
		while _ember_t <= 0.0:
			_ember_t += 0.05
			var back := Vector2(-facing * 46.0, 0.0) if dir == "side" else Vector2(randf_range(-24, 24), -14.0 if dir == "down" else 10.0)
			_embers.append({"p": position + back + Vector2(randf_range(-10, 10), randf_range(-70, -30)),
				"v": Vector2(-facing * randf_range(10, 40) if dir == "side" else randf_range(-15, 15), randf_range(-60, -25)),
				"t": 0.0, "life": randf_range(0.45, 0.8), "r": randf_range(2.5, 5.0), "c": randi() % 3})
	var keep: Array = []
	for e in _embers:
		e.t += delta
		e.p += e.v * delta
		if e.t < e.life:
			keep.append(e)
	_embers = keep


func _draw_embers() -> void:
	var cols: Array = Pal.FX_FIRE
	for e in _embers:
		var k: float = e.t / e.life
		var c: Color = cols[e.c]
		var lp: Vector2 = e.p - position
		draw_circle(lp, e.r * (1.0 - k * 0.6) * 2.2, Color(cols[1], 0.18 * (1.0 - k) * _a))
		draw_circle(lp, e.r * (1.0 - k * 0.6), Color(c, (1.0 - k) * _a))


## Vẽ ngựa, trả về điểm yên (so với gốc chân) để đặt hông người cưỡi.
func _draw_horse(mount: String, moving: bool) -> Vector2:
	var code := "mount_" + mount
	if _has_sprite(code):
		var flip := facing < 0 and dir == "side"
		SpriteSheets.draw_frame(self, code, dir, "walk" if moving else "idle", t, flip)
		var sd := SpriteSheets.saddle_offset(code)
		if flip:
			sd.x = -sd.x
		return sd
	var cols := _horse_colors(mount)
	var body: Color = cols[0]
	var mane: Color = cols[1]
	var ph := t * 14.0
	var bob := sin(ph * 2) * 2.5 if moving else sin(life * 2) * 1.0
	draw_set_transform(Vector2.ZERO, 0, Vector2(facing, 1))
	# chân ngắn (chibi)
	for i in 4:
		var lx := -34.0 + i * 20
		var sw := sin(ph + i * 1.6) * (10 if moving else 0)
		var lc := Pal.shade(body) if i % 2 == 0 else body
		_limb(Vector2(lx, -34 + bob), Vector2(lx + sw, -4), 9, lc)
		_circle(Vector2(lx + sw, -3), 5, Pal.HAIR_BLACK, false)
	_limb(Vector2(-50, -56 + bob), Vector2(-66, -28 + sin(life * 5) * 3), 8, mane)  # đuôi
	draw_set_transform(Vector2(0, bob), 0, Vector2(facing, 1))
	_ellipse_cel(Vector2(0, -50), 54, 22, body)
	# cổ + đầu (đầu hơi to)
	_poly(PackedVector2Array([Vector2(28, -60), Vector2(44, -92), Vector2(58, -86), Vector2(48, -50)]), body)
	_poly(PackedVector2Array([Vector2(42, -98), Vector2(72, -82), Vector2(68, -70), Vector2(44, -78)]), body)
	_eye(Vector2(54, -88), Pal.OUTLINE)
	_limb(Vector2(30, -62), Vector2(44, -96), 7, mane)
	# yên
	_rect(Rect2(-16, -74, 32, 10), Pal.BOSS[2] if mount == "xich_tho" else Pal.CHIEN[1], true)
	if mount == "xich_tho":
		for i in 5:
			var fp := Vector2(36 - i * 6, -96 + fmod(life * 60 + i * 9, 22))
			draw_circle(fp, 4.0 - i * 0.6, Color(Pal.FLAME_A.lerp(Pal.FLAME_B, i / 4.0), 0.8 * _a))
	draw_set_transform(Vector2.ZERO, 0, Vector2.ONE)
	return Vector2(0, -72 + bob)  # mặt yên procedural


# ------------------------------------------------------------------ thú

func _draw_rabbit(sm: float) -> void:  # ~44px
	var hop: float = -abs(sin(t * 10)) * 8 if anim == "walk" else 0.0
	if anim == "atk":
		hop = -abs(sin(min(t, 0.3) * 10)) * 10
	draw_set_transform(Vector2(0, hop), _rot_dead(), Vector2(sm * facing, sm))
	var c := Pal.RABBIT
	_ellipse_cel(Vector2(9, -38), 4.5, 10, c)
	_ellipse_cel(Vector2(17, -37), 4.5, 10, c)
	_ellipse_cel(Vector2(0, -14), 19, 14, c)
	_ellipse(Vector2(-2, -9), 11, 6, Color(Pal.RABBIT_BELLY, _a))
	_circle(Vector2(14, -24), 11, c, false)
	_eye(Vector2(18, -26), Pal.OUTLINE)
	_circle(Vector2(-18, -16), 5, Pal.RABBIT_BELLY, false)
	draw_set_transform(Vector2.ZERO, 0, Vector2.ONE)


func _draw_wolf(sm: float) -> void:  # cao ~60, dài ~90
	var moving := anim == "walk"
	var ph := t * 14.0
	var lunge := 0.0
	if anim == "atk":
		lunge = sin(min(t / 0.35, 1.0) * PI) * 14
	draw_set_transform(Vector2(lunge * facing * sm, 0), _rot_dead(), Vector2(sm * facing, sm))
	var c := Pal.WOLF
	for i in 4:
		var lx := -26.0 + i * 16
		var sw := sin(ph + i * 1.7) * (8 if moving else 0)
		_limb(Vector2(lx, -22), Vector2(lx + sw, -3), 7, Pal.shade(c) if i % 2 == 0 else c)
	_limb(Vector2(-36, -32), Vector2(-50, -42 + sin(life * 6) * 4), 7, c)
	_ellipse_cel(Vector2(0, -32), 38, 14, c)
	_ellipse(Vector2(2, -24), 24, 5, Color(Pal.WOLF_BELLY, _a))
	_poly(PackedVector2Array([Vector2(28, -48), Vector2(54, -36), Vector2(30, -24)]), c, true)
	_poly(PackedVector2Array([Vector2(30, -48), Vector2(34, -60), Vector2(40, -46)]), Pal.shade(c))
	draw_circle(Vector2(40, -41), 3, Color(Pal.WOLF_EYE, _a))
	draw_circle(Vector2(39.3, -41.8), 1, Color(Pal.hi(Pal.WOLF_EYE), _a))
	draw_set_transform(Vector2.ZERO, 0, Vector2.ONE)


# ------------------------------------------------------------------ chữ trên đầu

const PK_ORANGE := Color(1.0, 0.62, 0.18)
const PK_RED := Color(1.0, 0.24, 0.2)


func _draw_overhead(height: float, dead: bool) -> void:
	var top := -height - 10
	var name := str(info.get("n", ""))
	if kind == "n":
		# NPC ở xa: chỉ còn dấu nhiệm vụ (!/?), tên + danh xưng hiện khi lại gần (world đặt show_name)
		if show_name:
			_text(Vector2(0, top - 4), name, 16, Pal.UI_TITLE)
			var title := str(info.get("title", ""))
			if title != "":
				_text(Vector2(0, top + 14), "‹%s›" % title, 13, Pal.UI_TEXT)
		if marker != "":
			var mc := Pal.UI_TITLE if marker != "…" else Pal.UI_LOCKED
			_text(Vector2(0, top - 28 + sin(life * 4) * 4), marker, 32, mc)
		return
	if dead and kind == "m":
		return
	var lv := int(info.get("lv", 0))
	var col := Pal.UI_TEXT
	var boss := false
	if is_me:
		col = Pal.UI_TITLE
	elif kind == "m":
		boss = G.monster_def(info.get("mt", "")).get("boss", false)
		col = Pal.FX_FIRE[1] if boss else Pal.UI_TEXT
	# PK: cờ PK bật = cam, đỏ tên (điểm PK ≥ 3) = đỏ, kèm biểu tượng hình thoi cạnh tên
	var pk_on: bool = kind == "p" and info.get("pk", false) == true
	var red: bool = kind == "p" and info.get("red", false) == true
	if red:
		col = PK_RED
	elif pk_on:
		col = PK_ORANGE
	var label := name if lv <= 0 else "%s  Lv%d" % [name, lv]
	var y := top
	if not show_name and kind == "p" and not is_me and not (pk_on or red):
		label = ""
	var g = info.get("g", null)
	if kind == "p" and g is String and g != "" and label != "":
		_text(Vector2(0, y), "«%s»" % g, 13, Pal.UI_INFO)
		y -= 16
	# danh hiệu Anh Hùng Tam Quốc (xong q7_12): khung 三國英雄 trên tên
	if kind == "p" and info.get("ttl", false) == true and label != "":
		var tt := SpriteSheets.tex("ui_title_anh_hung_tam_quoc")
		if tt != null:
			draw_texture(tt, Vector2(-tt.get_width() / 2.0, y - 24 - tt.get_height()))
	if label != "":
		_text(Vector2(0, y - 4), label, 16 if boss else 15, col)
		if pk_on or red:
			var lw: float = G.font.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x
			var c := Vector2(-lw / 2 - 12, y - 9)
			var dia := PackedVector2Array([c + Vector2(0, -7), c + Vector2(6, 0), c + Vector2(0, 7), c + Vector2(-6, 0)])
			draw_colored_polygon(dia, col)
			dia.append(dia[0])
			draw_polyline(dia, Pal.OUTLINE, 2.0)
	var mhp := float(info.get("mhp", 0))
	if mhp > 0 and (kind == "m" or float(info.get("hp", mhp)) < mhp or is_me):
		var w := 90.0 if boss else 56.0
		var r: float = clamp(float(info.get("hp", 0)) / mhp, 0.0, 1.0)
		draw_rect(Rect2(-w / 2 - 1, top + 2, w + 2, 8), Pal.OUTLINE)
		draw_rect(Rect2(-w / 2, top + 3, w * r, 6), Pal.UI_HP)
	if gather_progress >= 0.0:
		draw_rect(Rect2(-37, top - 36, 74, 12), Pal.OUTLINE)
		draw_rect(Rect2(-35, top - 34, 70 * clamp(gather_progress, 0.0, 1.0), 8), Pal.UI_EXP)


func _text(pos: Vector2, s: String, sz: int, c: Color) -> void:
	var w := 260.0
	draw_string_outline(G.font, pos + Vector2(-w / 2, 0), s, HORIZONTAL_ALIGNMENT_CENTER, w, sz, 4, Pal.OUTLINE)
	draw_string(G.font, pos + Vector2(-w / 2, 0), s, HORIZONTAL_ALIGNMENT_CENTER, w, sz, c)


# ------------------------------------------------------------------ primitive cel-shade + viền

func _alpha() -> float:
	if anim == "dead":
		return max(0.35, 1.0 - t * 0.5)
	return 1.0


## Hình tròn: viền → tông bóng → tông nền lệch lên trên-trái (bóng còn lại ở dưới-phải). shine = highlight nhỏ.
func _circle(c: Vector2, r: float, base: Color, shine: bool) -> void:
	draw_circle(c, r + OW, Color(Pal.OUTLINE, _a))
	draw_circle(c, r, Color(Pal.shade(base), _a))
	draw_circle(c - Vector2(r, r) * 0.13, r * 0.84, Color(base, _a))
	if shine:
		draw_circle(c + Vector2(-r * 0.4, -r * 0.42), max(1.2, r * 0.2), Color(Pal.hi(base), _a))


func _rect(rc: Rect2, base: Color, shine: bool) -> void:
	draw_rect(rc.grow(OW), Color(Pal.OUTLINE, _a))
	draw_rect(rc, Color(Pal.shade(base), _a))
	draw_rect(Rect2(rc.position, rc.size - Vector2(rc.size.x * 0.26, rc.size.y * 0.16)), Color(base, _a))
	if shine:
		draw_rect(Rect2(rc.position + Vector2(2, 2), Vector2(max(2.0, rc.size.x * 0.2), max(1.5, rc.size.y * 0.25))), Color(Pal.hi(base), _a))


func _limb(a: Vector2, b: Vector2, w: float, base: Color) -> void:
	draw_line(a, b, Color(Pal.OUTLINE, _a), w + OW * 2)
	draw_circle(a, w / 2 + OW, Color(Pal.OUTLINE, _a))
	draw_circle(b, w / 2 + OW, Color(Pal.OUTLINE, _a))
	draw_line(a, b, Color(Pal.shade(base), _a), w)
	draw_circle(a, w / 2, Color(Pal.shade(base), _a))
	draw_circle(b, w / 2, Color(Pal.shade(base), _a))
	var o := Vector2(-w * 0.18, -w * 0.18)
	draw_line(a + o, b + o, Color(base, _a), w * 0.55)


func _poly(pts: PackedVector2Array, base: Color, shine := false) -> void:
	var closed := pts.duplicate()
	closed.append(pts[0])
	draw_polyline(closed, Color(Pal.OUTLINE, _a), OW * 2)
	for p in pts:
		draw_circle(p, OW, Color(Pal.OUTLINE, _a))
	draw_colored_polygon(pts, Color(base, _a))
	# cel bóng: dải dưới-phải = đa giác co lại lệch về dưới-phải, tô tông bóng mờ một nửa
	var ctr := Vector2.ZERO
	for p in pts:
		ctr += p
	ctr /= pts.size()
	var sh := PackedVector2Array()
	for p in pts:
		var v := p - ctr
		if v.x + v.y > 0:
			sh.append(p)
		else:
			sh.append(ctr + v * 0.15 + Vector2(1, 1))
	if Geometry2D.triangulate_polygon(sh).size() > 0:
		draw_colored_polygon(sh, Color(Pal.shade(base), 0.8 * _a))
	if shine:
		var top_left := pts[0]
		for p in pts:
			if p.x + p.y < top_left.x + top_left.y:
				top_left = p
		draw_circle(top_left.lerp(ctr, 0.35), 2.2, Color(Pal.hi(base), _a))


func _ellipse_cel(c: Vector2, rx: float, ry: float, base: Color) -> void:
	_ellipse(c, rx + OW, ry + OW, Color(Pal.OUTLINE, _a))
	_ellipse(c, rx, ry, Color(Pal.shade(base), _a))
	_ellipse(c - Vector2(rx * 0.1, ry * 0.14), rx * 0.86, ry * 0.8, Color(base, _a))


func _ellipse(c: Vector2, rx: float, ry: float, col: Color) -> void:
	var pts := PackedVector2Array()
	for i in 24:
		var ang := TAU * i / 24.0
		pts.append(c + Vector2(cos(ang) * rx, sin(ang) * ry))
	draw_colored_polygon(pts, col)


func _ellipse_line(c: Vector2, rx: float, ry: float, col: Color, w: float) -> void:
	var pts := PackedVector2Array()
	for i in 25:
		var ang := TAU * i / 24.0
		pts.append(c + Vector2(cos(ang) * rx, sin(ang) * ry))
	draw_polyline(pts, col, w)


# ------------------------------------------------------------------ bong bóng chat

## Hiện `text` trong bong bóng trên đầu ~5s (tối đa 60 ký tự, tự xuống dòng; tin mới thay tin cũ).
func say(text: String, max_len := BUBBLE_MAX, secs := BUBBLE_SECS) -> void:
	text = text.strip_edges()
	if text == "":
		return
	if text.length() > max_len:
		text = text.substr(0, max_len - 1) + "…"
	bubble_text = text
	bubble_t = secs
	_bubble_lines = _wrap(text, BUBBLE_W - 20)
	if _bubble == null:
		_bubble = Node2D.new()
		_bubble.z_index = 50  # trên cây/nhà (y-sort z 0) và chữ tên
		_bubble.draw.connect(_draw_bubble)
		add_child(_bubble)
	_bubble.visible = true
	_bubble.modulate.a = 1.0
	_bubble.position = Vector2(0, -H_HUMAN - 28)
	_bubble.queue_redraw()
	queue_redraw()


func _wrap(text: String, max_w: float) -> PackedStringArray:
	var out: PackedStringArray = []
	var cur := ""
	for word in text.split(" ", false):
		var tryl: String = word if cur == "" else cur + " " + word
		if cur != "" and G.font.get_string_size(tryl, HORIZONTAL_ALIGNMENT_LEFT, -1, BUBBLE_FS).x > max_w:
			out.append(cur)
			cur = word
		else:
			cur = tryl
		# từ quá dài: cắt cứng
		while G.font.get_string_size(cur, HORIZONTAL_ALIGNMENT_LEFT, -1, BUBBLE_FS).x > max_w and cur.length() > 1:
			var n := cur.length() - 1
			while n > 1 and G.font.get_string_size(cur.substr(0, n), HORIZONTAL_ALIGNMENT_LEFT, -1, BUBBLE_FS).x > max_w:
				n -= 1
			out.append(cur.substr(0, n))
			cur = cur.substr(n)
	if cur != "":
		out.append(cur)
	return out


func _draw_bubble() -> void:
	if _bubble_lines.is_empty():
		return
	var lh := BUBBLE_FS + 4.0
	var w := 0.0
	for l in _bubble_lines:
		w = maxf(w, G.font.get_string_size(l, HORIZONTAL_ALIGNMENT_LEFT, -1, BUBBLE_FS).x)
	w = clampf(w + 20.0, 48.0, BUBBLE_W)
	var h := lh * _bubble_lines.size() + 10.0
	var r := Rect2(-w / 2, -h - 8, w, h)  # đáy bong bóng cách đuôi 8px, đuôi chỉ xuống (0, 0)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(1.0, 0.98, 0.92, 0.94)
	sb.border_color = Pal.OUTLINE
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(9)
	_bubble.draw_style_box(sb, r)
	var tail := PackedVector2Array([Vector2(-7, -9), Vector2(7, -9), Vector2(0, 0)])
	_bubble.draw_colored_polygon(tail, sb.bg_color)
	_bubble.draw_polyline(PackedVector2Array([Vector2(-7, -8), Vector2(0, 0), Vector2(7, -8)]), Pal.OUTLINE, 2.0)
	var col := Color("#2A1A10") if not is_me else Color("#5A2A00")
	for i in _bubble_lines.size():
		var y := r.position.y + 5 + lh * (i + 1) - 4
		_bubble.draw_string(G.font, Vector2(r.position.x, y), _bubble_lines[i], HORIZONTAL_ALIGNMENT_CENTER, w, BUBBLE_FS, col)
