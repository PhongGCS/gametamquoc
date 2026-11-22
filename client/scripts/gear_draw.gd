class_name GearDraw
extends RefCounted
## Nhân vật ghép lớp theo trang bị v2 (design/gdd/gear-v2.md): thân trọc hero_g2_body_<giới> + từng lớp đồ + tóc / mũ +
## vũ khí weapon_<loại>_p<n> đặt theo hand_anchor.json. Bộ v1 (hero_<hệ>_<giới>_p<n>, helm_*, hair_*, cape_* 64×64) đã bỏ:
## không còn trong bản build (export_presets exclude_filter), server luôn gửi gear.s.
## Mọi texture tra qua SpriteSheets (cache có hạn); viền vũ khí theo độ hiếm dựng 1 lần / vũ khí.

const ANCHOR := "res://assets/sprites/hand_anchor.json"
const _AS := preload("res://scripts/assets.gd")
## Tên animation của game → tên hàng trong hand_anchor.json
const ROW_KEY := {"idle": "idle", "walk": "walk", "atk": "attack", "cast": "cast", "hurt": "hurt", "dead": "die",
	"gather": "gather", "ride_idle": "ride_idle", "ride_walk": "ride_walk"}
## Vũ khí mặc định khi mặc giáp phẩm mà vũ khí là đồ cũ (sheet giáp không có vũ khí vẽ sẵn)
const WEAPON_A := {"chien": "dao", "muu": "quat", "cung": "cung"}

static var _anchor = null
static var _outlines: Dictionary = {}


## Đổi bản đồ: bỏ bộ texture ghép lớp đã tra (cùng lúc SpriteSheets.clear_cache) để ảnh đồ của người chơi map cũ được giải phóng.
static func clear_cache() -> void:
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


static var _wplans: Dictionary = {}


## Vũ khí cầm tay: ảnh + điểm cầm + góc theo hướng (cache theo hệ / vũ khí / hướng).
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
## Hướng trước: đâm chéo xuống về phía người xem (mũi sang phải, không dựng đứng trên chân như cắm xuống đất), thương
## co ngắn theo trục (THRUST_DOWN_SY, phối cảnh chĩa vào màn hình). Ra chiêu hướng trước không đâm: giơ thương cạnh người như
## các vũ khí dài khác.
const THRUST_ANG := {"side": [72.0, 76.0, 80.0, 92.0, 92.0, 86.0], "down": [140.0, 142.0, 144.0, 150.0, 150.0, 146.0],
	"up": [8.0, 6.0, 4.0, 0.0, 0.0, 4.0]}
const THRUST_PUSH := [0.0, -5.0, -9.0, 12.0, 16.0, 6.0]
const THRUST_DOWN_SY := 0.5
## Cầm thương gần đuôi khi đâm (dời điểm cầm về phía đuôi, px ảnh): đuôi cán không chọc ngược qua cằm / mặt khi tay ra
## chiêu giơ sát cằm (side cast).
const THRUST_SLIDE := 18.0

## Động tác NGẮM / BẮN của cung, nỏ khi đánh / ra chiêu (thay cho vung kiếm: cung bị quét ngang qua người).
## Vị trí tay vẫn theo frame rig, góc giữ cố định theo hướng nhìn; frame 3 = buông dây → giật lùi (AIM_KICK, px
## ngược hướng bắn) + hất nhẹ đầu vũ khí (AIM_TILT, độ). Cung: thân dọc giơ trước mặt; hướng side lật gương để
## lưng cung quay về phía trước, dây về phía người. Nỏ: ảnh gốc báng dọc mũi lên → side 90° (chĩa ngang tới trước).
## Góc ở đây là góc cuối (bỏ qua dir_rot trong sprites.json). Hướng bắn: side = +x, down = +y, up = -y.
const AIM_ANG := {"cung": {"side": 0.0, "down": 8.0, "up": -8.0}, "no": {"side": 88.0, "down": 150.0, "up": 6.0}}
const AIM_FLIP := {"cung": {"side": true}}
const AIM_KICK := [0.0, -1.0, -2.0, -5.0, -2.5, -0.5]
const AIM_TILT := [0.0, 0.0, 0.0, -6.0, -3.0, -1.0]
const AIM_FWD := {"side": Vector2(1, 0), "down": Vector2(0, 1), "up": Vector2(0, -1)}
## Chỉ NGẮM ở các khung ra đòn (rig kiếm vung tới trước: atk 3–5, cast 1–4). Khung lấy đà (atk 0–2, tay vung ra SAU lưng)
## và thu về cầm cung / nỏ theo tay như lúc đứng — không ghìm điểm cầm ra trước ngực (cung treo lơ lửng, không tay nào cầm).
const AIM_FRAMES := {"atk": [3, 4, 5], "cast": [1, 2, 3, 4]}
## Điểm cầm = tay rig + đẩy ra trước theo hướng bắn (px). Hướng nghiêng: tay thấy được (gần) là tay kéo dây ở cằm / ngực,
## cung / nỏ nằm phía trước một tầm tay và vẽ SAU thân + đầu (tay xa cầm cung) → phần trùng đầu khuất sau mặt, không đè mặt.
const AIM_REACH := {"cung": {"side": 15.0, "down": 2.0, "up": 2.0}, "no": {"side": 9.0, "down": 2.0, "up": 2.0}}
## side atk 3–5: điểm tay rig (của nhát kiếm) nằm giữa ngực / sau lưng → cung / nỏ vẫn ra trước ngực ít nhất tới x này.
const AIM_SIDE_X := 84.0
## Hướng trước: nghiêng thân cung quanh điểm cầm theo khung atk (độ, cộng vào AIM_ANG): tay ra đòn giữa bụng (atk 4) → đầu
## trên cung ngả ra cạnh cằm thay cho dựng thẳng từ miệng xuống chân; atk 3 / 5 tay bên trái → ngả nhẹ ra ngoài.
const AIM_CANT := {"down": {"atk": [0.0, 0.0, 0.0, -14.0, 50.0, -12.0]}}
## Hướng trước: nỏ chĩa vào người xem → co ngắn theo trục (phối cảnh) thay cho dựng dọc chĩa xuống đất.
const AIM_SY := {"no": {"down": 0.75}}
## Hướng lưng: tay ra đòn khuất trước ngực (x 63–76) → cung / nỏ đưa ra mép phải thân (vẽ sau thân) để còn thấy được.
const AIM_UP_X := 88.0


static func _aiming(wtype: String, dir: String, anim: String, f: int) -> bool:
	return AIM_ANG.has(wtype) and AIM_FWD.has(dir) and f in AIM_FRAMES.get(anim, [])


## ---- Vũ khí cầm tay không che mặt (đầu chibi to, mặt chiếm nửa dưới đầu). Góc: độ, 0 = đầu vũ khí chĩa lên, dương =
## chiều kim đồng hồ (side: ngả ra trước mặt). "Khung nghỉ" = khung hand_anchor helm_over_weapon = true (vũ khí cầm bên
## người, tóc / mũ vẽ đè); khung còn lại là nhát vung / ra chiêu trước mặt.
## Vũ khí dài cầm dọc (áp các quy tắc bên dưới; cung / nỏ theo AIM_*).
const LONG := ["dao", "thuong", "truong", "quat"]
## Hướng trước, khung nghỉ (đứng / đi / cưỡi / trúng đòn / ngã / lấy đà / ra chiêu): đầu vũ khí ngả ra ngoài (trái màn
## hình, phía tay cầm) ÍT NHẤT chừng này so với phương dọc, kể cả khi rig nghiêng vũ khí vào mặt (trúng đòn +19°, ngã +34°).
const DOWN_LEAN := {"dao": -16.0, "truong": -22.0, "thuong": -14.0, "quat": 0.0}
## Hướng trước, nhát vung trước mặt: lưỡi đi chéo dưới cằm (rig kiếm thu về 22° ở khung cuối → lưỡi cắt ngang mặt).
const DOWN_SWING_MIN := 50.0
## Hướng nghiêng, khung nghỉ: vũ khí vác ngả ra sau ít nhất chừng này (rig lấy đà dựng thẳng đao 0…+12° → lưỡi khuất sau
## đầu, chỉ còn cán như cầm gậy; cán đè cằm khi đầu trần).
const SIDE_BACK := -30.0
## Hướng nghiêng, ra chiêu tay giơ trước cằm (khung vung): vũ khí giơ chếch lên phía trước thay cho ngang miệng chĩa ra sau
## (rig kiếm −71…−76° → quạt như tẩu thuốc ngậm miệng, trượng / đao nằm ngang mặt). Theo khung cast 0..5. Quạt ngắn, nắm
## tay sát dưới miệng → quạt chúc chéo xuống trước ngực, cầm gần đuôi cán (SIDE_CAST_SLIDE px ảnh) để cán không nhô lên miệng.
const SIDE_CAST := {"dao": [0.0, 45.0, 62.0, 66.0, 62.0, 0.0], "truong": [0.0, 45.0, 62.0, 66.0, 62.0, 0.0],
	"quat": [0.0, 110.0, 125.0, 135.0, 125.0, 0.0]}
const SIDE_CAST_SLIDE := {"quat": 4.0}
## Cưỡi ngựa hướng trước: cầm vũ khí gần đuôi cán (dời điểm cầm về phía đuôi, px ảnh) → đuôi cán không thò dưới mõm ngựa.
const RIDE_SLIDE := {"dao": 18.0, "thuong": 20.0, "truong": 18.0}


## Góc của trục "đầu vũ khí" (ảnh: −y) sau biến đổi, độ (0 = lên, dương = chiều kim đồng hồ).
static func _up_deg(xf: Transform2D) -> float:
	var v := xf.basis_xform(Vector2(0, -1))
	return rad_to_deg(atan2(v.x, -v.y))


static func _rest(fr: Dictionary) -> bool:
	return fr.get("helm_over_weapon", true) == true


static func _lying(anim: String, f: int) -> bool:
	return anim == "dead" and f >= V2_DIE_LIE


## Lớp vẽ vũ khí: 0 = sau thân (hướng lưng: vũ khí cầm phía trước người, bị lưng che; ngã nằm: vũ khí dưới thân;
## hướng trước khung nghỉ: cầm cạnh người, nắm tay / vai vẽ đè lên cán), 1 = trên thân dưới tóc / mũ, 2 = đè lên cả đầu.
static func _weapon_z(fr, wtype: String, dir: String, anim: String, f: int) -> int:
	if not (fr is Dictionary):
		return 1
	if dir == "up" or _lying(anim, f):
		return 0
	if _aiming(wtype, dir, anim, f):
		return 0 if dir == "side" else 2
	if not _rest(fr):
		return 2
	if dir == "down" and wtype != "quat":  # quạt ngắn (đầu quạt ngang ngực) → vẫn cầm trước tay, không khuất sau cánh tay
		return 0
	return 1


## Biến đổi điểm tay → vũ khí của 1 frame (hand_anchor.json); thương khi đánh / ra chiêu → động tác đâm.
static func _hand_xf(fr: Dictionary, wtype: String, dir: String, anim: String, f: int) -> Transform2D:
	var m = fr.get("m", [1.0, 0.0, 0.0, 1.0])
	var pos := Vector2(float(fr.get("x", 64)), float(fr.get("y", 90)))
	if wtype == "thuong" and anim in ["atk", "cast"] and THRUST_ANG.has(dir) and not (dir == "down" and anim == "cast"):
		var angs: Array = THRUST_ANG[dir]
		var i := clampi(f, 0, angs.size() - 1)
		var a := deg_to_rad(float(angs[i]))
		var tip := Vector2(sin(a), -cos(a))  # hướng mũi thương sau khi xoay
		var sy := THRUST_DOWN_SY if dir == "down" else 1.0
		return Transform2D(a, Vector2(1.0, sy), 0.0, pos + tip * float(THRUST_PUSH[clampi(f, 0, THRUST_PUSH.size() - 1)])) \
			* Transform2D(0.0, Vector2(0.0, -THRUST_SLIDE))
	if wtype in SIDE_CAST and dir == "side" and anim == "cast" and not _rest(fr):
		var ca: Array = SIDE_CAST[wtype]
		return Transform2D(deg_to_rad(float(ca[clampi(f, 0, ca.size() - 1)])), pos) \
			* Transform2D(0.0, Vector2(0.0, -float(SIDE_CAST_SLIDE.get(wtype, 0.0))))
	if _aiming(wtype, dir, anim, f):
		var k := clampi(f, 0, AIM_KICK.size() - 1)
		var tilt := float(AIM_TILT[k]) * (1.0 if dir != "up" else -1.0)
		var cants: Array = AIM_CANT.get(dir, {}).get(anim, [])
		var cant: float = float(cants[k]) if k < cants.size() else 0.0
		var a := deg_to_rad(float(AIM_ANG[wtype][dir]) + tilt + cant)
		if dir == "up":
			pos.x = maxf(pos.x, AIM_UP_X)
		var mx := -1.0 if AIM_FLIP.get(wtype, {}).get(dir, false) else 1.0
		var sy := float(AIM_SY.get(wtype, {}).get(dir, 1.0))
		pos += AIM_FWD[dir] * float(AIM_REACH[wtype][dir])
		if dir == "side":
			pos.x = maxf(pos.x, AIM_SIDE_X)
		return Transform2D(a, Vector2(mx, sy), 0.0, pos + AIM_FWD[dir] * float(AIM_KICK[k]))
	var xf := Transform2D(Vector2(float(m[0]), float(m[2])), Vector2(float(m[1]), float(m[3])), pos)
	if not (wtype in LONG) or dir == "up" or _lying(anim, f):
		return xf
	var a := _up_deg(xf)
	if _rest(fr):
		# khung nghỉ: hướng trước ngả ra ngoài, hướng nghiêng vác ra sau (kẹp góc, giữ nhịp lắc âm của rig)
		var cap: float = float(DOWN_LEAN.get(wtype, 0.0)) + minf(a, 0.0) if dir == "down" else minf(a, SIDE_BACK)
		xf = xf * Transform2D(deg_to_rad(cap - a), Vector2.ZERO)
		if dir == "down" and anim.begins_with("ride_"):
			xf = xf * Transform2D(0.0, Vector2(0.0, -float(RIDE_SLIDE.get(wtype, 0.0))))
		# tua / dải lụa / tua quạt vẽ ở mép +x ảnh → lật ảnh quanh trục cán để chúng buông phía NGOÀI (xa mặt)
		xf = xf * Transform2D(Vector2(-1, 0), Vector2(0, 1), Vector2.ZERO)
	elif dir == "down" and a < DOWN_SWING_MIN:
		xf = xf * Transform2D(deg_to_rad(DOWN_SWING_MIN - a), Vector2.ZERO)
	return xf


## Viền 1 px (bóng trắng nở 1 px) của ảnh vũ khí, dựng 1 lần; tô màu độ hiếm khi vẽ bằng modulate.
static func outline_tex(code: String, tx: Texture2D) -> Texture2D:
	if _outlines.has(code):
		return _outlines[code]
	if not _AS.loaded(tx):
		return null  # bản web: ảnh vũ khí chưa tải xong (texture giữ chỗ 1×1) → chưa dựng viền, lần vẽ sau thử lại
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


## Vẽ nhân vật ghép lớp tại gốc chân (+offset), lật ngang nếu flip. false = thiếu sheet thân v2 (entity_view vẽ hình tạm).
## gear thiếu "s" (dữ liệu cũ) → coi như chưa mặc gì: thân + tóc + vũ khí P1 theo hệ. glow.a > 0: viền vũ khí màu độ hiếm.
static func draw(ci: CanvasItem, cls: String, gender: String, gear: Dictionary, dir: String, anim: String, t: float,
		flip: bool, loop: bool, fps: float, modulate: Color, offset: Vector2, glow: Color) -> bool:
	if not (gear.get("s") is Dictionary):
		gear = gear.duplicate()
		gear["s"] = {}
	return _draw_v2(ci, cls, gender, gear, dir, anim, t, flip, loop, fps, modulate, offset, glow)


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
## nhân lên tóc xám → đen, nâu, nâu đỏ, bạc, vàng kim, lam đậm. Tóc xám mọi kiểu cùng tông (art/gear_v2/hair_tone.py:
## trung bình 0.54, sáng nhất trên sheet R/G/B ≤ 0.79/0.77/0.73) → hệ số kênh ≤ 1.268 / 1.307 / 1.378 thì không cháy trắng
## (bạc giữ cả 3 kênh dưới trần). Vàng kim cho kênh R vượt trần ở điểm sáng nhất (G/B còn vân → không thành mảng phẳng);
## giữ R ≤ 1.268 thì vàng xỉn màu mù tạt.
const HAIR_COLORS := [Color(0.42, 0.38, 0.38), Color(0.95, 0.66, 0.45), Color(1.2, 0.55, 0.4),
	Color(1.26, 1.3, 1.37), Color(1.42, 1.14, 0.42), Color(0.5, 0.62, 1.05)]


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
	# vũ khí: dùng điểm tay rig chien (thân v2 dựng trên rig hero_chien_nam cho cả 2 giới).
	# Chưa trang bị (hoặc vũ khí phẩm 0 như Kiếm Gỗ tân thủ, server không gửi "w") → cầm vũ khí P1 theo hệ như v1
	# (WEAPON_A: Mãnh Tướng đao, Quân Sư quạt, Xạ Thủ cung), kể cả ở màn tạo nhân vật.
	var w := str(gear.get("w", ""))
	if w == "":
		w = "%s_p1" % str(WEAPON_A.get(cls, "dao"))
	var plan := _weapon_plan("chien", w, 1, dir)
	var fr = null
	# g2_<giới>: điểm tay theo thân v2 (xương / đa giác tay make_spec.ARM_FIX khác rig chien gốc ở hướng trước / lưng)
	var acl = anchor().get("classes", {})
	var cdef = acl.get("g2_" + gender, acl.get("chien", {}))
	if cdef is Dictionary:
		var frs = cdef.get("dirs", {}).get(dir, {}).get("frames", {}).get(ROW_KEY.get(anim, "idle"), [])
		if frs is Array and f < frs.size():
			fr = frs[f]
	# lớp vũ khí (_weapon_z): 0 sau thân, 1 trên thân dưới tóc / mũ, 2 đè lên cả đầu (nhát vung / ra chiêu trước mặt như v1)
	var wz := _weapon_z(fr, str(plan.get("wtype", "")), dir, anim, f)
	var cape := _v2_tex("cape", cls, gender, int(s.get("c", 0)), dir) if int(s.get("c", 0)) > 0 else null
	if cape != null and dir != "up":
		SpriteSheets.draw_cell(ci, cape, dst, src, modulate)
	if wz == 0:
		_draw_weapon(ci, plan, fr, dir, anim, f, base, modulate, glow)
	SpriteSheets.draw_cell(ci, body, dst, src, modulate)
	for it in V2_ORDER:
		var tier := int(s.get(it[1], 0))
		if tier <= 0:
			continue
		var tx := _v2_tex(it[0], cls, gender, tier, dir)
		if tx != null:
			SpriteSheets.draw_cell(ci, tx, dst, src, modulate)
	if wz == 2:
		_draw_v2_head(ci, cls, gender, gear, s, dir, anim, f, cell, dst, src, modulate)
	if wz > 0:
		_draw_weapon(ci, plan, fr, dir, anim, f, base, modulate, glow)
	# hướng lưng: áo choàng phủ lưng / tay nhưng DƯỚI tóc + mũ (tóc dài buông đè lên áo choàng, không bị áo choàng che mất)
	if cape != null and dir == "up":
		SpriteSheets.draw_cell(ci, cape, dst, src, modulate)
	if wz < 2:
		_draw_v2_head(ci, cls, gender, gear, s, dir, anim, f, cell, dst, src, modulate)
	ci.draw_set_transform_matrix(Transform2D.IDENTITY)
	return true


static func _draw_weapon(ci: CanvasItem, plan: Dictionary, fr, dir: String, anim: String, f: int, base: Transform2D,
		modulate: Color, glow: Color) -> void:
	var wtex = plan.weapon
	if wtex == null or not (fr is Dictionary) or fr.get("visible", true) != true:
		return
	var tw := _hand_xf(fr, str(plan.get("wtype", "")), dir, anim, f)
	if plan.rot != 0.0 and not _aiming(str(plan.get("wtype", "")), dir, anim, f):
		tw = tw * Transform2D(deg_to_rad(plan.rot), Vector2.ZERO)
	tw = tw * Transform2D(0.0, -plan.grip)
	ci.draw_set_transform_matrix(base * tw)
	if glow.a > 0.0:
		var ol := outline_tex(plan.wcode, wtex)
		if ol != null:
			ci.draw_texture(ol, Vector2(-1, -1), Color(glow, glow.a * modulate.a))
	ci.draw_texture(wtex, Vector2.ZERO, modulate)
	ci.draw_set_transform_matrix(base)

## Tóc + mũ v2 (vẽ sau hoặc trước vũ khí tuỳ lớp _weapon_z của khung).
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
	if helm != null:
		SpriteSheets.draw_cell(ci, helm, dst_head, src, modulate)
