class_name GearDraw
extends RefCounted
## Nhân vật ghép lớp theo trang bị đang mặc (docs/KE_HOACH_TRANG_BI.md §5, art/gear/notes.md).
## Thứ tự mỗi frame: [áo choàng down/side] → sheet giáp hero_<hệ>_<giới>_p<a> → [mũ/tóc nếu helm_over_weapon = false]
##   → vũ khí weapon_<loại>_p<n> đặt theo hand_anchor.json → lớp fg hero_<hệ>_<giới>_p<a>_fg → [mũ/tóc nếu true].
## Sheet giáp bị cắt phẳng đầu nên LUÔN chồng mũ (helm_<hệ>_p<h>[_<giới>]) hoặc tóc (hair_<hệ>_<giới>).
## Điểm tay: hand_anchor.json classes.<hệ>_<giới> (vd cung_nu) nếu có, không thì classes.<hệ>.
## Chưa mặc giáp phẩm (a = 0) → thân P0 "áo lót" (hero_<hệ>_<giới>_p0), vẫn ghép tóc/mũ, vũ khí, áo choàng:
## người mới cũng thấy từng món mặc vào. Thiếu sheet / lớp đầu → draw() trả false, entity_view vẽ sheet hero gốc. Mọi texture tra 1 lần rồi cache theo khoá; không xử lý ảnh mỗi frame
## (viền vũ khí theo độ hiếm dựng 1 lần / vũ khí).

const ANCHOR := "res://assets/sprites/hand_anchor.json"
## Áo choàng: 1 ảnh 64×64 (cape_p<n>_<dir>) gắn theo điểm cổ áo từng frame (cape_anchor.json, xem note trong file)
const CAPE_ANCHOR := "res://assets/sprites/cape_anchor.json"
## Tên animation của game → tên hàng trong hand_anchor.json
const ROW_KEY := {"idle": "idle", "walk": "walk", "atk": "attack", "cast": "cast", "hurt": "hurt", "dead": "die",
	"gather": "gather", "ride_idle": "ride_idle", "ride_walk": "ride_walk"}
## Vũ khí mặc định khi mặc giáp phẩm mà vũ khí là đồ cũ (sheet giáp không có vũ khí vẽ sẵn)
const WEAPON_A := {"chien": "dao", "muu": "quat", "cung": "cung"}
## Áo choàng P5 / P6 nhìn thẳng: giãn ngang quanh điểm cổ áo để mép áo lộ hai bên vai
const CAPE_FRONT_K := 1.45

static var _anchor = null
static var _cape_anchor = null
static var _plans: Dictionary = {}
static var _outlines: Dictionary = {}


## Đổi bản đồ: bỏ bộ texture ghép lớp đã tra (cùng lúc SpriteSheets.clear_cache) để ảnh đồ của người chơi map cũ được giải phóng.
static func clear_cache() -> void:
	_plans.clear()
	_wplans.clear()
	_outlines.clear()


static func anchor() -> Dictionary:
	if _anchor == null:
		_anchor = {}
		if FileAccess.file_exists(ANCHOR):
			var j = JSON.parse_string(FileAccess.get_file_as_string(ANCHOR))
			if j is Dictionary:
				_anchor = j
	return _anchor


static func cape_anchor() -> Dictionary:
	if _cape_anchor == null:
		_cape_anchor = {}
		if FileAccess.file_exists(CAPE_ANCHOR):
			var j = JSON.parse_string(FileAccess.get_file_as_string(CAPE_ANCHOR))
			if j is Dictionary:
				_cape_anchor = j
	return _cape_anchor


## Biến đổi (trong ô sheet 1x) của ảnh áo choàng cho frame này; null = không vẽ.
static func _cape_xf(cls: String, gender: String, dir: String, anim: String, f: int, cell: Vector2):
	var ca := cape_anchor()
	var h = ca.get("heroes", {}).get("%s_%s" % [cls, gender], {})
	if not (h is Dictionary):
		return null
	var frs = h.get(dir, {}).get(ROW_KEY.get(anim, "idle"), [])
	if not (frs is Array) or frs.is_empty():
		return null
	var fr = frs[mini(f, frs.size() - 1)]
	if not (fr is Dictionary):
		return null
	var k := cell.x / float(ca.get("cell", 128))  # sheet 1x = 128; @2x → 2
	var an = ca.get("image", {}).get("anchor", {}).get(dir, [32, 7])
	var m = fr.get("m", [1.0, 0.0, 0.0, 1.0])
	return Transform2D(Vector2(float(m[0]), float(m[2])) * k, Vector2(float(m[1]), float(m[3])) * k,
		Vector2(float(fr.get("x", 64)), float(fr.get("y", 68))) * k) * Transform2D(0.0, -Vector2(float(an[0]), float(an[1])))


static func _weapon_code(cls: String, w: String, a: int) -> String:
	if w != "" and SpriteSheets.tex("weapon_" + w) != null:
		return "weapon_" + w
	var t := str(WEAPON_A.get(cls, "dao"))
	# chưa trang bị vũ khí: người mới (a = 0) cầm vũ khí P0 (đao gỗ / quạt giấy / cung tre), có giáp thì theo phẩm giáp
	for p in [a, 1]:
		var c := "weapon_%s_p%d" % [t, p]
		if SpriteSheets.tex(c) != null:
			return c
	return ""


## Bộ texture cho (hệ, giới, gear, hướng); {} = không ghép được → dùng sheet gốc.
static func _plan(cls: String, gender: String, gear: Dictionary, dir: String) -> Dictionary:
	var a := int(gear.get("a", 0))
	var h := int(gear.get("h", 0))
	var c := int(gear.get("c", 0))
	var w := str(gear.get("w", ""))
	var key := "%s|%s|%d|%d|%d|%s|%s" % [cls, gender, a, h, c, w, dir]
	if _plans.has(key):
		var hit: Dictionary = _plans[key]
		for tc in hit.get("codes", []):
			SpriteSheets.touch(tc)  # plan giữ texture, không tra lại qua tex() → báo bộ đệm có hạn là còn dùng
		return hit
	var plan := {}
	# phẩm chưa có ảnh → lùi về phẩm thấp hơn gần nhất đã có (P2 → P1, P4 → P3); hết → sheet gốc
	var code := ""
	var armor: Texture2D = null
	for pa in range(a, -1, -1):  # … → P1 → P0 áo lót
		code = "hero_%s_%s_p%d" % [cls, gender, pa]
		armor = SpriteSheets.tex("%s_%s" % [code, dir])
		if armor != null:
			break
	var head: Texture2D = null
	for ph in range(h, 0, -1):
		# khăn/mũ riêng theo giới nếu có (helm_cung_p1_nu), không thì bản chung
		head = SpriteSheets.tex("helm_%s_p%d_%s_%s" % [cls, ph, gender, dir])
		if head == null:
			head = SpriteSheets.tex("helm_%s_p%d_%s" % [cls, ph, dir])
		if head != null:
			break
	if head == null:
		head = SpriteSheets.tex("hair_%s_%s_%s" % [cls, gender, dir])
	if armor != null and head != null:
		var wp := _weapon_plan(cls, w, a, dir)
		# áo choàng riêng theo hệ nếu có (cape_cung_p5: xanh lá cho Xạ Thủ), không thì bản chung
		var cape: Texture2D = null
		if c > 0:
			cape = SpriteSheets.tex("cape_%s_p%d_%s" % [cls, c, dir])
			if cape == null:
				cape = SpriteSheets.tex("cape_p%d_%s" % [c, dir])
		plan = {"code": code, "armor": armor, "head": head, "fg": SpriteSheets.tex("%s_fg_%s" % [code, dir]),
			"cape": cape, "weapon": wp.weapon, "wcode": wp.wcode, "wtype": wp.wtype, "grip": wp.grip, "rot": wp.rot, "c": c}
		var codes: Array = []
		for k in ["armor", "head", "fg", "cape", "weapon"]:
			if plan[k] != null:
				codes.append(plan[k].resource_path.get_file().get_basename())
		plan["codes"] = codes
	_plans[key] = plan
	return plan


static var _wplans: Dictionary = {}


## Vũ khí cầm tay: ảnh + điểm cầm + góc theo hướng. Tách khỏi _plan: thân v2 chỉ cần vũ khí, trước đây gọi _plan("chien",
## "nam", …) nạp kèm sheet giáp / mũ / lớp trước v1 (~30 MB ảnh giải nén) chỉ để lấy điểm cầm.
static func _weapon_plan(cls: String, w: String, a: int, dir: String) -> Dictionary:
	var key := "%s|%s|%d|%s" % [cls, w, a, dir]
	if _wplans.has(key):
		var hit: Dictionary = _wplans[key]
		if hit.wcode != "":
			SpriteSheets.touch(hit.wcode)
		return hit
	var wc := _weapon_code(cls, w, a)
	var wtex := SpriteSheets.tex(wc) if wc != "" else null
	var grip := Vector2(16, 78)
	var rot := 0.0
	var wtype := ""
	if wtex != null:
		var wm := SpriteSheets.meta(wc)
		wtype = str(wm.get("type", wc.trim_prefix("weapon_").get_slice("_p", 0)))
		var tdef = anchor().get("types", {}).get(wtype, {})
		if not (tdef is Dictionary):
			tdef = {}
		var g = wm.get("grip", tdef.get("grip_px", null))
		if g is Array and g.size() >= 2:
			grip = Vector2(float(g[0]), float(g[1]))
		else:
			var cell_h := float(wtex.get_height())
			grip = Vector2(wtex.get_width() / 2.0, cell_h * (1.0 - float(tdef.get("grip_frac", 0.3))))
		var dr = wm.get("dir_rot", tdef.get("dir_rot", {}))
		if dr is Dictionary:
			rot = float(dr.get(dir, 0.0))
	var wp := {"weapon": wtex, "wcode": wc if wtex != null else "", "wtype": wtype, "grip": grip, "rot": rot}
	_wplans[key] = wp
	return wp


## Động tác ĐÂM của thương khi đánh / ra chiêu (rig chung là động tác vung kiếm: vũ khí xoay ~120° → thương dài
## nhìn như bị hất lên). Giữ vị trí tay theo frame (tay vốn thu về rồi vươn ra), thay góc xoay bằng góc đâm cố định
## theo hướng nhìn và đẩy thương dọc trục cán: thu về (âm) → đâm tới (dương). Góc độ: 0 = mũi thương chĩa lên.
const THRUST_ANG := {"side": [72.0, 76.0, 80.0, 92.0, 92.0, 86.0], "down": [158.0, 160.0, 162.0, 172.0, 172.0, 166.0],
	"up": [8.0, 6.0, 4.0, 0.0, 0.0, 4.0]}
const THRUST_PUSH := [0.0, -5.0, -9.0, 12.0, 16.0, 6.0]

## Động tác NGẮM / BẮN của cung, nỏ khi đánh / ra chiêu (thay cho vung kiếm: cung bị quét ngang qua người).
## Vị trí tay vẫn theo frame rig, góc giữ cố định theo hướng nhìn; frame 3 = buông dây → giật lùi (AIM_KICK, px
## ngược hướng bắn) + hất nhẹ đầu vũ khí (AIM_TILT, độ). Cung: thân dọc giơ trước mặt; hướng side lật gương để
## lưng cung quay về phía trước, dây về phía người. Nỏ: ảnh gốc báng dọc mũi lên → side 90° (chĩa ngang tới trước).
## Góc ở đây là góc cuối (bỏ qua dir_rot trong sprites.json). Hướng bắn: side = +x, down = +y, up = -y.
const AIM_ANG := {"cung": {"side": 0.0, "down": 8.0, "up": -8.0}, "no": {"side": 88.0, "down": 172.0, "up": 6.0}}
const AIM_FLIP := {"cung": {"side": true}}
const AIM_KICK := [0.0, -1.0, -2.0, -5.0, -2.5, -0.5]
const AIM_TILT := [0.0, 0.0, 0.0, -6.0, -3.0, -1.0]
const AIM_FWD := {"side": Vector2(1, 0), "down": Vector2(0, 1), "up": Vector2(0, -1)}
## side: tay rig kiếm lúc lấy đà (atk 1–2) vòng ra SAU lưng (x ≈ 33–40 < tâm thân 64) và ra chiêu giơ sát cằm
## (y ≈ 56) → ghìm điểm cầm vào khung trước ngực: x ≥ AIM_SIDE_X, AIM_SIDE_Y[0] ≤ y ≤ AIM_SIDE_Y[1] (px ô 128).
const AIM_SIDE_X := 72.0
const AIM_SIDE_Y := [70.0, 90.0]
const AIM_REACH := {"side": 9.0, "down": 2.0, "up": 2.0}  # đẩy vũ khí ra trước tay (side: tay ra chiêu sát mặt)


static func _aiming(wtype: String, dir: String, anim: String) -> bool:
	return AIM_ANG.has(wtype) and anim in ["atk", "cast"] and AIM_FWD.has(dir)


## Hướng trước, đứng / đi / cưỡi ngựa: vũ khí dài cầm dọc cạnh người → lưỡi đao / tua trường đè mép mặt (đầu chibi to) → nghiêng
## đầu vũ khí ra ngoài (độ, âm = ngả sang trái màn hình, phía tay cầm) quanh điểm cầm.
const DOWN_LEAN := {"dao": -16.0, "truong": -22.0, "thuong": -14.0}


## Biến đổi điểm tay → vũ khí của 1 frame (hand_anchor.json); thương khi đánh / ra chiêu → động tác đâm.
static func _hand_xf(fr: Dictionary, wtype: String, dir: String, anim: String, f: int) -> Transform2D:
	var m = fr.get("m", [1.0, 0.0, 0.0, 1.0])
	var pos := Vector2(float(fr.get("x", 64)), float(fr.get("y", 90)))
	if wtype == "thuong" and anim in ["atk", "cast"] and THRUST_ANG.has(dir):
		var angs: Array = THRUST_ANG[dir]
		var i := clampi(f, 0, angs.size() - 1)
		var a := deg_to_rad(float(angs[i]))
		var tip := Vector2(sin(a), -cos(a))  # hướng mũi thương sau khi xoay
		return Transform2D(a, pos + tip * float(THRUST_PUSH[clampi(f, 0, THRUST_PUSH.size() - 1)]))
	if _aiming(wtype, dir, anim):
		var k := clampi(f, 0, AIM_KICK.size() - 1)
		var tilt := float(AIM_TILT[k]) * (1.0 if dir != "up" else -1.0)
		var a := deg_to_rad(float(AIM_ANG[wtype][dir]) + tilt)
		if dir == "side":
			pos = Vector2(maxf(pos.x, AIM_SIDE_X), clampf(pos.y, float(AIM_SIDE_Y[0]), float(AIM_SIDE_Y[1])))
		var mx := -1.0 if AIM_FLIP.get(wtype, {}).get(dir, false) else 1.0
		return Transform2D(a, Vector2(mx, 1.0), 0.0, pos + AIM_FWD[dir] * (float(AIM_REACH[dir]) + float(AIM_KICK[k])))
	var xf := Transform2D(Vector2(float(m[0]), float(m[2])), Vector2(float(m[1]), float(m[3])), pos)
	if dir == "down" and anim in ["idle", "walk", "ride_idle", "ride_walk"] and DOWN_LEAN.has(wtype):
		xf = xf * Transform2D(deg_to_rad(float(DOWN_LEAN[wtype])), Vector2.ZERO)
	return xf


## Viền 1 px (bóng trắng nở 1 px) của ảnh vũ khí, dựng 1 lần; tô màu độ hiếm khi vẽ bằng modulate.
static func outline_tex(code: String, tx: Texture2D) -> Texture2D:
	if _outlines.has(code):
		return _outlines[code]
	var out: Texture2D = null
	var img := tx.get_image()
	if img != null:
		if img.is_compressed():
			img.decompress()
		var w := img.get_width()
		var h := img.get_height()
		var o := Image.create(w + 2, h + 2, false, Image.FORMAT_RGBA8)
		for y in h:
			for x in w:
				if img.get_pixel(x, y).a > 0.35:
					for dy in 3:
						for dx in 3:
							o.set_pixel(x + dx, y + dy, Color.WHITE)
		out = ImageTexture.create_from_image(o)
	_outlines[code] = out
	return out


## Vẽ nhân vật ghép lớp tại gốc chân (+offset), lật ngang nếu flip. Trả false nếu không ghép được (→ sheet gốc).
## glow.a > 0: viền vũ khí màu độ hiếm.
static func draw(ci: CanvasItem, cls: String, gender: String, gear: Dictionary, dir: String, anim: String, t: float,
		flip: bool, loop: bool, fps: float, modulate: Color, offset: Vector2, glow: Color) -> bool:
	if gear.get("s") is Dictionary and _draw_v2(ci, cls, gender, gear, dir, anim, t, flip, loop, fps, modulate, offset, glow):
		return true
	var plan := _plan(cls, gender, gear, dir)
	if plan.is_empty():
		return false
	var code: String = plan.code
	var armor: Texture2D = plan.armor
	var spec = SpriteSheets.HERO_ROWS.get(anim, SpriteSheets.HERO_ROWS["idle"])
	var row := int(spec[0])
	var frames: int = maxi(1, int(spec[1]))
	var cell := SpriteSheets.cell_size(code, armor)
	var f := int(t * fps)
	f = (f % frames) if loop else mini(f, frames - 1)
	var src := Rect2(f * cell.x, row * cell.y, cell.x, cell.y)
	var sc := SpriteSheets.world_scale(code, cell)
	var pv := SpriteSheets.pivot(code, cell)
	var base := Transform2D(0.0, Vector2(-sc if flip else sc, sc), 0.0, offset) * Transform2D(0.0, -pv)
	var dst := Rect2(Vector2.ZERO, cell)
	# điểm tay của frame (hand_anchor.json); thiếu → không vẽ vũ khí, mũ trên cùng
	var fr = null
	var acl = anchor().get("classes", {})
	var cdef = acl.get("%s_%s" % [cls, gender], acl.get(cls, {})) if acl is Dictionary else {}  # cung_nu → cung
	if cdef is Dictionary:
		var frs = cdef.get("dirs", {}).get(dir, {}).get("frames", {}).get(ROW_KEY.get(anim, "idle"), [])
		if frs is Array and f < frs.size():
			fr = frs[f]
	var hov := true
	if fr is Dictionary:
		hov = fr.get("helm_over_weapon", true) == true
	ci.draw_set_transform_matrix(base)
	# áo choàng: down / side vẽ đầu tiên (sau lưng); up vẽ sau fg, dưới mũ / tóc (cape_anchor.json "layer")
	var cxf = _cape_xf(cls, gender, dir, anim, f, cell) if plan.cape != null else null
	if cxf != null and dir == "down" and int(plan.get("c", 0)) >= 5:
		# áo choàng P5 / P6 rộng ra hai bên khi nhìn thẳng: mép áo lộ sau vai (món "khoe" của phẩm cao)
		var an = cape_anchor().get("image", {}).get("anchor", {}).get("down", [32, 7])
		var ax := Vector2(float(an[0]), float(an[1]))
		cxf = cxf * Transform2D(0.0, ax) * Transform2D(0.0, Vector2(CAPE_FRONT_K, 1.0), 0.0, Vector2.ZERO) * Transform2D(0.0, -ax)
	var cape_up: bool = cxf != null and dir == "up"
	if cxf != null and not cape_up:
		ci.draw_set_transform_matrix(base * cxf)
		ci.draw_texture(plan.cape, Vector2.ZERO, modulate)
		ci.draw_set_transform_matrix(base)
	SpriteSheets.draw_cell(ci, armor, dst, src, modulate)
	if not hov and not cape_up:
		SpriteSheets.draw_cell(ci, plan.head, dst, src, modulate)
	var wtex: Texture2D = plan.weapon
	# vũ khí P5 / P6 tự có viền sáng (vàng kim / đỏ son) khi không có màu phẩm chất riêng — lên phẩm cao nhìn thấy ngay.
	# Cung / nỏ thì không: viền ôm cả dây cung thành khung chữ nhật (như cái khiên), nỏ nghiêng thành chữ thập.
	if glow.a <= 0.0 and not (str(plan.get("wtype", "")) in ["cung", "no"]):
		var wt := int(str(plan.wcode).get_slice("_p", 1)) if str(plan.wcode).contains("_p") else 0
		if wt >= 6:
			glow = Color(1.0, 0.42, 0.25, 0.85)
		elif wt == 5:
			glow = Color(1.0, 0.82, 0.3, 0.7)
	if wtex != null and fr is Dictionary and fr.get("visible", true) == true:
		var tw := _hand_xf(fr, str(plan.get("wtype", "")), dir, anim, f)
		if plan.rot != 0.0 and not _aiming(str(plan.get("wtype", "")), dir, anim):
			tw = tw * Transform2D(deg_to_rad(plan.rot), Vector2.ZERO)
		tw = tw * Transform2D(0.0, -plan.grip)
		ci.draw_set_transform_matrix(base * tw)
		if glow.a > 0.0:
			var ol := outline_tex(plan.wcode, wtex)
			if ol != null:
				ci.draw_texture(ol, Vector2(-1, -1), Color(glow, glow.a * modulate.a))
		ci.draw_texture(wtex, Vector2.ZERO, modulate)
		ci.draw_set_transform_matrix(base)
	if plan.fg != null:
		SpriteSheets.draw_cell(ci, plan.fg, dst, src, modulate)
	if cape_up:
		ci.draw_set_transform_matrix(base * cxf)
		ci.draw_texture(plan.cape, Vector2.ZERO, modulate)
		ci.draw_set_transform_matrix(base)
	if hov or cape_up:
		SpriteSheets.draw_cell(ci, plan.head, dst, src, modulate)
	ci.draw_set_transform_matrix(Transform2D.IDENTITY)
	return true


# ---------------------------------------------------------------- trang bị v2 (design/gdd/gear-v2.md)
## Mỗi ô một lớp sheet riêng (bake qua rig hero_chien_nam, dùng chung 3 hệ × 2 giới):
##   hero_g2_body_<giới>_<dir>, hero_g2_<ô>_<hệ>_<giới>_p<n>_<dir>; áo choàng / dây chuyền / ngọc bội hệ "x".
## gear.s = {"h": mũ, "a": áo (+ quần), "b": giày, "g": bao tay, "l": đai, "c": áo choàng, "n": dây chuyền, "j": ngọc bội} → phẩm.
const V2_ORDER := [["pants", "a"], ["boots", "b"], ["armor", "a"], ["belt", "l"], ["jade", "j"], ["neck", "n"], ["gloves", "g"]]
const V2_SHARED := ["cape", "neck", "jade"]
## Tóc v2: gear.hs = kiểu (hero_g2_hair2_<giới>_<full|nape>_<kiểu>_<dir>, vẽ xám trung tính), gear.hc = chỉ số màu.
## Không đội mũ → bản "full"; đội mũ → bản "nape" (tóc lộ dưới mũ) vẽ trước mũ.
const HAIR_STYLES := {
	"nam": ["bui_lech", "duoi_ngua", "ngan_roi"],
	"nu": ["bui_tram", "bui_mai_bang", "buoc_nua"]}
## Mũ hở đỉnh / đội cao (che < 70% da đầu ở một hướng, đo trên lớp mũ — art/gear_v2): dưới mũ vẽ tóc ĐẦY ĐỦ, không chỉ tóc gáy
const HELM_OPEN := []  # mũ Muse trùm kín đỉnh đầu
## Sheet mũ v2 bake thấp xuống 24 px (ô 128) để lông mũ / tua cao không chạm mép trên ô (art/gear_v2/make_spec.py
## HEAD_SHIFT) → vẽ cao lên đúng chừng ấy; hàng "dead" từ khung V2_DIE_LIE (nằm, lông mũ ngả trái) bake dời sang PHẢI
## + nâng V2_DIE_UP thay vì dời xuống → vẽ ngược lại (sang trái; hướng down sang phải; hạ V2_DIE_UP). Tóc chỉ dời ở các khung nằm đó (như mũ), các hàng khác không dời.
const V2_HEAD_SHIFT := 24.0
const V2_DIE_LIE := 3
const V2_DIE_UP := 12.0
## nhân lên tóc xám (~0.54) → đen, nâu, nâu đỏ, bạc, vàng kim, lam đậm
const HAIR_COLORS := [Color(0.42, 0.38, 0.38), Color(0.95, 0.66, 0.45), Color(1.2, 0.55, 0.4),
	Color(1.35, 1.35, 1.42), Color(1.55, 1.2, 0.55), Color(0.5, 0.62, 1.05)]


static func _v2_tex(slot: String, cls: String, gender: String, tier: int, dir: String) -> Texture2D:
	var c := "x" if slot in V2_SHARED else cls
	for p in range(tier, 0, -1):  # thiếu phẩm → lùi phẩm thấp hơn
		var tx := SpriteSheets.tex("hero_g2_%s_%s_%s_p%d_%s" % [slot, c, gender, p, dir])
		if tx != null:
			return tx
	return null


static func _draw_v2(ci: CanvasItem, cls: String, gender: String, gear: Dictionary, dir: String, anim: String, t: float,
		flip: bool, loop: bool, fps: float, modulate: Color, offset: Vector2, glow: Color) -> bool:
	var s: Dictionary = gear.s
	var bcode := "hero_g2_body_%s" % gender
	var body := SpriteSheets.tex("%s_%s" % [bcode, dir])
	if body == null:
		return false
	var spec = SpriteSheets.HERO_ROWS.get(anim, SpriteSheets.HERO_ROWS["idle"])
	var row := int(spec[0])
	var frames: int = maxi(1, int(spec[1]))
	var cell := SpriteSheets.cell_size(bcode, body)
	var f := int(t * fps)
	f = (f % frames) if loop else mini(f, frames - 1)
	var src := Rect2(f * cell.x, row * cell.y, cell.x, cell.y)
	var sc := SpriteSheets.world_scale(bcode, cell)
	var pv := SpriteSheets.pivot(bcode, cell)
	var base := Transform2D(0.0, Vector2(-sc if flip else sc, sc), 0.0, offset) * Transform2D(0.0, -pv)
	var dst := Rect2(Vector2.ZERO, cell)
	ci.draw_set_transform_matrix(base)
	var cape := _v2_tex("cape", cls, gender, int(s.get("c", 0)), dir) if int(s.get("c", 0)) > 0 else null
	if cape != null and dir != "up":
		SpriteSheets.draw_cell(ci, cape, dst, src, modulate)
	SpriteSheets.draw_cell(ci, body, dst, src, modulate)
	for it in V2_ORDER:
		var tier := int(s.get(it[1], 0))
		if tier <= 0:
			continue
		var tx := _v2_tex(it[0], cls, gender, tier, dir)
		if tx != null:
			SpriteSheets.draw_cell(ci, tx, dst, src, modulate)
	# vũ khí: dùng điểm tay rig chien (thân v2 dựng trên rig hero_chien_nam cho cả 2 giới).
	# Chưa trang bị (hoặc vũ khí phẩm 0 như Kiếm Gỗ tân thủ, server không gửi "w") → cầm vũ khí P1 theo hệ như v1
	# (WEAPON_A: Mãnh Tướng đao, Quân Sư quạt, Xạ Thủ cung), kể cả ở màn tạo nhân vật.
	var w := str(gear.get("w", ""))
	if w == "":
		w = "%s_p1" % str(WEAPON_A.get(cls, "dao"))
	var plan := _weapon_plan("chien", w, 1, dir)  # chỉ vũ khí: không nạp sheet giáp / mũ v1
	var fr = null
	# g2_<giới>: điểm tay theo thân v2 (xương / đa giác tay make_spec.ARM_FIX khác rig chien gốc ở hướng trước / lưng)
	var acl = anchor().get("classes", {})
	var cdef = acl.get("g2_" + gender, acl.get("chien", {}))
	if cdef is Dictionary:
		var frs = cdef.get("dirs", {}).get(dir, {}).get("frames", {}).get(ROW_KEY.get(anim, "idle"), [])
		if frs is Array and f < frs.size():
			fr = frs[f]
	# khung tay giơ trước mặt (hand_anchor helm_over_weapon = false: chém / ra chiêu nghiêng) → vũ khí vẽ ĐÈ lên tóc / mũ như v1
	var hov: bool = not (fr is Dictionary) or fr.get("helm_over_weapon", true) == true
	if not hov:
		_draw_v2_head(ci, cls, gender, gear, s, dir, anim, f, cell, dst, src, modulate)
	var wtex = plan.weapon
	if wtex != null and fr is Dictionary and fr.get("visible", true) == true:
		var tw := _hand_xf(fr, str(plan.get("wtype", "")), dir, anim, f)
		if plan.rot != 0.0 and not _aiming(str(plan.get("wtype", "")), dir, anim):
			tw = tw * Transform2D(deg_to_rad(plan.rot), Vector2.ZERO)
		tw = tw * Transform2D(0.0, -plan.grip)
		ci.draw_set_transform_matrix(base * tw)
		if glow.a > 0.0:
			var ol := outline_tex(plan.wcode, wtex)
			if ol != null:
				ci.draw_texture(ol, Vector2(-1, -1), Color(glow, glow.a * modulate.a))
		ci.draw_texture(wtex, Vector2.ZERO, modulate)
		ci.draw_set_transform_matrix(base)
	# hướng lưng: áo choàng phủ lưng / tay nhưng DƯỚI tóc + mũ (tóc dài buông đè lên áo choàng, không bị áo choàng che mất)
	if cape != null and dir == "up":
		SpriteSheets.draw_cell(ci, cape, dst, src, modulate)
	if hov:
		_draw_v2_head(ci, cls, gender, gear, s, dir, anim, f, cell, dst, src, modulate)
	ci.draw_set_transform_matrix(Transform2D.IDENTITY)
	return true

## Tóc + mũ v2 (vẽ sau hoặc trước vũ khí tuỳ helm_over_weapon của khung).
static func _draw_v2_head(ci: CanvasItem, cls: String, gender: String, gear: Dictionary, s: Dictionary, dir: String, anim: String,
		f: int, cell: Vector2, dst: Rect2, src: Rect2, modulate: Color) -> void:
	var helm := _v2_tex("helmet", cls, gender, int(s.get("h", 0)), dir) if int(s.get("h", 0)) > 0 else null
	var styles: Array = HAIR_STYLES.get(gender, HAIR_STYLES["nam"])
	var hs := str(gear.get("hs", ""))
	if not hs in styles:
		hs = styles[0]
	var hc: Color = HAIR_COLORS[clampi(int(gear.get("hc", 0)), 0, HAIR_COLORS.size() - 1)]
	var open := helm != null and ("%s_%s_p%d" % [cls, gender, mini(int(s.get("h", 0)), 6)]) in HELM_OPEN
	var hair := SpriteSheets.tex("hero_g2_hair2_%s_%s_%s_%s" % [gender, "nape" if helm != null and not open else "full", hs, dir])
	var dst_head := Rect2(Vector2(0.0, -V2_HEAD_SHIFT * cell.y / 128.0), cell)
	var dst_hair := dst
	if anim == "dead" and f >= V2_DIE_LIE:
		dst_head = Rect2(Vector2((1.0 if dir == "down" else -1.0) * V2_HEAD_SHIFT * cell.x / 128.0, V2_DIE_UP * cell.y / 128.0), cell)
		dst_hair = dst_head
	if hair != null:
		SpriteSheets.draw_cell(ci, hair, dst_hair, src, modulate * hc)
	elif helm == null:  # thiếu sheet tóc v2 → tóc v1 (sheet v1 không dời)
		var h1 := SpriteSheets.tex("hair_chien_%s_%s" % [gender, dir])
		if h1 != null:
			SpriteSheets.draw_cell(ci, h1, dst, src, modulate)
	if helm != null:
		SpriteSheets.draw_cell(ci, helm, dst_head, src, modulate)
