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
	_hpoly.clear()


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
			if hit.get("wns") != null:
				SpriteSheets.touch(hit.sns)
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
	var wp := {"weapon": wtex, "wcode": wc if wtex != null else "", "wtype": wtype, "grip": grip, "rot": rot,
		"turn": false, "sns": ""}
	# dây cung / nỏ (STRING_*): ảnh bỏ dây "wns" tra lười lúc khung ngắm đầu tiên cần tới (_ns_tex)
	var sd = anchor().get("strings", {}).get(wc, null) if wtex != null else null
	if sd is Dictionary:
		var sa: Array = sd.get("a", [0, 0])
		var sb: Array = sd.get("b", [0, 0])
		var sn: Array = sd.get("side", [1, 0])
		var sc: Array = sd.get("col", [0.3, 0.2, 0.15, 1.0])
		wp.merge({"sns": str(sd.get("ns", "")), "wns": null, "sa": Vector2(float(sa[0]), float(sa[1])),
			"sb": Vector2(float(sb[0]), float(sb[1])), "sside": Vector2(float(sn[0]), float(sn[1])),
			"scol": Color(float(sc[0]), float(sc[1]), float(sc[2]), float(sc[3])), "sw": float(sd.get("w", 1.0)),
			"turn": str(sd.get("front", "up")) == "down"}, true)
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
## Vị trí tay vẫn theo frame rig, góc giữ cố định theo hướng nhìn; khung buông dây (atk 4, cast 3) → giật lùi (AIM_KICK,
## px ngược hướng bắn) + hất nhẹ đầu vũ khí (AIM_TILT, độ). Cung: thân dọc giơ trước mặt; hướng side lật gương để
## lưng cung quay về phía trước, dây về phía người. Nỏ: ảnh báng dọc, đầu bắn lên → side 90° (chĩa ngang tới trước);
## ảnh có "front": "down" (nỏ P1–P6: mũi đồng ở đầu dưới, dây giương hội tụ về đỉnh báng) xoay thêm 180°.
## Góc ở đây là góc cuối (bỏ qua dir_rot trong sprites.json). Hướng bắn: side = +x, down = +y, up = -y.
const AIM_ANG := {"cung": {"side": 0.0, "down": 8.0, "up": -8.0}, "no": {"side": 88.0, "down": 150.0, "up": 6.0}}
## Lật gương cung để dây quay về phía người bắn: nghiêng (cung trước mặt), lưng (cung ở mép phải thân → dây về bên trái).
const AIM_FLIP := {"cung": {"side": true, "up": true}}
## atk: khung 3 kéo căng (không giật), 4 buông (giật nhẹ hơn cast: hướng trước khung 4 cung đã ngả 50° sát cằm, giật
## mạnh hơn → đầu cánh chạm mắt), 5 hồi.
const AIM_KICK := {"atk": [0.0, 0.0, 0.0, 0.0, -2.5, -0.5], "cast": [0.0, -1.0, -2.0, -5.0, -2.5, -0.5]}
const AIM_TILT := {"atk": [0.0, 0.0, 0.0, 0.0, -3.0, -1.0], "cast": [0.0, 0.0, 0.0, -6.0, -3.0, -1.0]}
## Dây cung / dây nỏ (hand_anchor.json "strings", dựng bởi art/gear_v2/recut_weapons.py strings: đầu cánh a / b, phía dây
## side, màu col, độ dày w, ảnh bỏ dây ns). Cung: khung KÉO (STRING_DRAWN) vẽ ảnh bỏ dây + 2 đoạn đầu cánh → điểm kéo
## (hướng nghiêng: tay rig gần — tay kéo dây; trước / lưng: STRING_PULL px về phía người); khung sau đó buông → ảnh gốc
## (dây thẳng). Nỏ: dây giương sẵn trên lẫy (ảnh gốc) tới khi bắn; khung bắn trở đi (STRING_SNAP) dây bật thẳng giữa hai
## đầu cánh (ảnh bỏ dây + 1 đoạn). Không phải khung ngắm → ảnh gốc.
const STRING_DRAWN := {"atk": [3], "cast": [1, 2]}
const STRING_SNAP := {"atk": [4, 5], "cast": [3, 4]}
const STRING_PULL := 9.0
const STRING_PULL_MIN := 5.0
const STRING_PULL_MAX := 20.0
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
## turn = true: ảnh nỏ có đầu bắn ở dưới ("front": "down") → khi ngắm xoay thêm 180°.
static func _hand_xf(fr: Dictionary, wtype: String, dir: String, anim: String, f: int, turn := false) -> Transform2D:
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
		var kicks: Array = AIM_KICK[anim]
		var k := clampi(f, 0, kicks.size() - 1)
		var tilt := float(AIM_TILT[anim][k]) * (1.0 if dir != "up" else -1.0)
		var cants: Array = AIM_CANT.get(dir, {}).get(anim, [])
		var cant: float = float(cants[k]) if k < cants.size() else 0.0
		var a := deg_to_rad(float(AIM_ANG[wtype][dir]) + tilt + cant + (180.0 if turn else 0.0))
		if dir == "up":
			pos.x = maxf(pos.x, AIM_UP_X)
		var mx := -1.0 if AIM_FLIP.get(wtype, {}).get(dir, false) else 1.0
		var sy := float(AIM_SY.get(wtype, {}).get(dir, 1.0))
		pos += AIM_FWD[dir] * float(AIM_REACH[wtype][dir])
		if dir == "side":
			pos.x = maxf(pos.x, AIM_SIDE_X)
		return Transform2D(a, Vector2(mx, sy), 0.0, pos + AIM_FWD[dir] * float(kicks[k]))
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
	gender = "nam"  # chỉ còn nhân vật nam (nữ cũ hiển thị thành nam)
	return _draw_v2(ci, cls, gender, gear, dir, anim, t, flip, loop, fps, modulate, offset, glow)


# ---------------------------------------------------------------- trang bị v2 (design/gdd/gear-v2.md)
## Mỗi ô một lớp sheet riêng (bake qua rig hero_chien_nam, dùng chung 3 hệ × 2 giới):
##   hero_g2_body_<giới>_<dir>, hero_g2_<ô>_<hệ>_<giới>_p<n>_<dir>; áo choàng / dây chuyền / ngọc bội hệ "x".
## gear.s = {"h": mũ, "a": áo (+ quần), "b": giày, "g": bao tay, "l": đai, "c": áo choàng, "n": dây chuyền, "j": ngọc bội} → phẩm.
const V2_ORDER := [["pants", "a"], ["boots", "b"], ["armor", "a"], ["belt", "l"], ["jade", "j"], ["neck", "n"], ["gloves", "g"]]
const V2_SHARED := ["cape", "neck", "jade"]
## Chỉ còn 1 kiểu tóc nam (đuôi ngựa), người chơi chỉ chọn màu; gear.hs cũ bị bỏ qua.
## Tóc v2: gear.hs = kiểu (hero_g2_hair2_<giới>_<full|nape>_<kiểu>_<dir>, vẽ xám trung tính), gear.hc = chỉ số màu.
## Không đội mũ → bản "full"; đội mũ → bản "nape" (tóc lộ dưới mũ) vẽ trước mũ.
const HAIR_STYLES := {
	"nam": ["duoi_ngua"]}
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
	var nl := 0
	for it in V2_ORDER:
		var tier := int(s.get(it[1], 0))
		if tier <= 0:
			continue
		var tx := _v2_tex(it[0], cls, gender, tier, dir)
		if tx != null:
			SpriteSheets.draw_cell(ci, tx, dst, src, modulate)
			_lt[nl] = tx
			nl += 1
	if wz == 2:
		_draw_v2_head(ci, cls, gender, gear, s, dir, anim, f, cell, dst, src, modulate)
	if wz > 0 and _draw_weapon(ci, plan, fr, dir, anim, f, base, modulate, glow):
		# nắm tay cầm ôm lấy cán / chuôi: khung rig vẽ tay cầm ĐÈ lên vũ khí (hand_anchor.json "hand") → vẽ lại thân + đồ
		# trong đa giác bàn tay sau vũ khí (vũ khí lớp 0 đã nằm sau cả thân). Trừ quạt (HAND_SKIP).
		var hp = fr.get("hand")
		if hp is Array and not (str(plan.wtype) in HAND_SKIP):
			_draw_hand(ci, body, nl, hp, src, cell, modulate)
	for i in nl:
		_lt[i] = null
	# hướng lưng: áo choàng phủ lưng / tay nhưng DƯỚI tóc + mũ (tóc dài buông đè lên áo choàng, không bị áo choàng che mất)
	if cape != null and dir == "up":
		SpriteSheets.draw_cell(ci, cape, dst, src, modulate)
	if wz < 2:
		_draw_v2_head(ci, cls, gender, gear, s, dir, anim, f, cell, dst, src, modulate)
	ci.draw_set_transform_matrix(Transform2D.IDENTITY)
	return true


## false = khung không vẽ vũ khí (chưa trang bị / ẩn khi đào / thiếu điểm tay).
static func _draw_weapon(ci: CanvasItem, plan: Dictionary, fr, dir: String, anim: String, f: int, base: Transform2D,
		modulate: Color, glow: Color) -> bool:
	var wtex = plan.weapon
	if wtex == null or not (fr is Dictionary) or fr.get("visible", true) != true:
		return false
	var wtype := str(plan.get("wtype", ""))
	var aim := _aiming(wtype, dir, anim, f)
	var tw := _hand_xf(fr, wtype, dir, anim, f, aim and plan.turn)
	if plan.rot != 0.0 and not aim:
		tw = tw * Transform2D(deg_to_rad(plan.rot), Vector2.ZERO)
	tw = tw * Transform2D(0.0, -plan.grip)
	# dây (STRING_*): 1 = cung kéo dây (ảnh bỏ dây + 2 đoạn về điểm kéo), 2 = nỏ dây bật thẳng (ảnh bỏ dây + 1 đoạn)
	var smode := 0
	if aim and plan.sns != "" and f in (STRING_DRAWN if wtype == "cung" else STRING_SNAP).get(anim, []):
		var ns := _ns_tex(plan)
		if ns != null:
			wtex = ns
			smode = 1 if wtype == "cung" else 2
	var code: String = plan.sns if smode > 0 else plan.wcode
	var nock := _nock(plan, tw, fr, dir) if smode == 1 else Vector2.ZERO
	ci.draw_set_transform_matrix(base * tw)
	if glow.a > 0.0:
		var gc := Color(glow, glow.a * modulate.a)
		var ol := outline_tex(code, wtex)
		if ol != null:
			ci.draw_texture(ol, Vector2(-1, -1), gc)
		if smode > 0:
			_draw_string(ci, plan, smode, nock, gc, 2.0)
	ci.draw_texture(wtex, Vector2.ZERO, modulate)
	if smode > 0:
		_draw_string(ci, plan, smode, nock, plan.scol * modulate, 0.0)
	ci.draw_set_transform_matrix(base)
	return true


## Ảnh bỏ dây của cung / nỏ (tra lười, giữ trong plan); bản web chưa tải xong → null (vẽ ảnh gốc, dây thẳng).
static func _ns_tex(plan: Dictionary) -> Texture2D:
	var ns = plan.get("wns")
	if ns == null:
		ns = SpriteSheets.tex(plan.sns)
		plan.wns = ns
	if ns == null or not _AS.loaded(ns):
		return null
	return ns


## Điểm kéo dây (toạ độ ảnh cung): giữa hai đầu cánh, lùi về phía dây (phía người bắn). Hướng nghiêng: theo tay rig gần
## của khung (tay kéo dây ở cằm / ngực, cung đẩy ra trước một tầm tay) — kẹp độ kéo STRING_PULL_MIN…MAX, chiều dọc trong
## khúc giữa dây; trước / lưng (dây chĩa vào / ra màn hình): kéo cố định STRING_PULL.
static func _nock(plan: Dictionary, tw: Transform2D, fr: Dictionary, dir: String) -> Vector2:
	var a: Vector2 = plan.sa
	var b: Vector2 = plan.sb
	var n: Vector2 = plan.sside
	var ln := a.distance_to(b)
	var u := (b - a) / maxf(ln, 0.001)
	var along := 0.5 * ln
	var depth := STRING_PULL
	if dir == "side":
		var h := tw.affine_inverse() * Vector2(float(fr.get("x", 64)), float(fr.get("y", 90)))
		along = clampf((h - a).dot(u), 0.35 * ln, 0.65 * ln)
		depth = clampf((h - a).dot(n), STRING_PULL_MIN, STRING_PULL_MAX)
	return a + u * along + n * depth


static func _draw_string(ci: CanvasItem, plan: Dictionary, smode: int, nock: Vector2, col: Color, extra: float) -> void:
	var w: float = plan.sw + extra
	if smode == 1:
		ci.draw_line(plan.sa, nock, col, w, true)
		ci.draw_line(nock, plan.sb, col, w, true)
	else:
		ci.draw_line(plan.sa, plan.sb, col, w, true)


## ---- Nắm tay ôm vũ khí: vẽ lại thân + lớp đồ (_lt, đã vẽ ở khung này) trong đa giác bàn tay "hand" (toạ độ ô 1x 128,
## art/rig/hand_anchor_g2.py) sau vũ khí. Sheet cắt viền (trim.json, bản web): đa giác cắt theo mảnh của ô, UV trong ảnh gọn.
## Đa giác + UV dựng 1 lần / (texture, ô) rồi giữ (_hpoly, xoá khi đổi map hoặc quá HAND_CACHE texture).
const HAND_CACHE := 256
## Quạt: cán ngắn, đầu quạt to bắt đầu ngay nắm tay → đa giác bàn tay (lẫn ống tay áo rộng của giáp Mưu) cắt một mảng
## thẳng cạnh vào đầu quạt. Quạt vẫn cầm TRƯỚC tay như cũ (xem _weapon_z).
const HAND_SKIP := ["quat"]
static var _lt: Array = [null, null, null, null, null, null, null, null]
static var _hpoly: Dictionary = {}


static func _draw_hand(ci: CanvasItem, body: Texture2D, nl: int, hp: Array, src: Rect2, cell: Vector2, modulate: Color) -> void:
	var idx := int(src.position.y / cell.y + 0.0001) * 64 + int(src.position.x / cell.x + 0.0001)
	_hand_poly(ci, body, hp, src, cell, idx, modulate)
	for i in nl:
		_hand_poly(ci, _lt[i], hp, src, cell, idx, modulate)


static func _hand_poly(ci: CanvasItem, tx: Texture2D, hp: Array, src: Rect2, cell: Vector2, idx: int, modulate: Color) -> void:
	var tid := tx.get_instance_id()
	var per = _hpoly.get(tid)
	if per == null:
		if _hpoly.size() >= HAND_CACHE:
			_hpoly.clear()
		per = {}
		_hpoly[tid] = per
	var hit = per.get(idx)
	if hit == null:
		hit = _hand_uv(tx, hp, src, cell)
		per[idx] = hit
	if hit.size() == 2:
		ci.draw_colored_polygon(hit[0], modulate, hit[1], tx)


static func _hand_uv(tx: Texture2D, hp: Array, src: Rect2, cell: Vector2) -> Array:
	var k := cell / 128.0
	var pts := PackedVector2Array()
	for i in range(0, hp.size() - 1, 2):
		pts.append(Vector2(float(hp[i]), float(hp[i + 1])) * k)
	var org := src.position
	var t := SpriteSheets._trim_data(tx)
	if not t.is_empty():
		var tc := Vector2(t.decode_u16(4), t.decode_u16(6))
		var cols := t.decode_u16(8)
		var col := int(floor(src.position.x / tc.x + 0.0001))
		var row := int(floor(src.position.y / tc.y + 0.0001))
		if col < 0 or row < 0 or col >= cols or row >= t.decode_u16(10):
			return []
		var o := 12 + (row * cols + col) * 12
		var w := t.decode_u16(o + 4)
		if w == 0:
			return []
		var off := Vector2(t.decode_u16(o + 8), t.decode_u16(o + 10))
		var tr := Rect2(off, Vector2(w, t.decode_u16(o + 6))).grow(SpriteSheets.TRIM_PAD).intersection(Rect2(Vector2.ZERO, tc))
		pts = _clip_rect(pts, tr)
		org = Vector2(t.decode_u16(o), t.decode_u16(o + 2)) - off
	var area := 0.0
	for i in pts.size():
		area += pts[i - 1].cross(pts[i])
	if pts.size() < 3 or absf(area) < 1.0:
		return []
	var uvs := PackedVector2Array()
	var sz := tx.get_size()
	for p in pts:
		uvs.append((org + p) / sz)
	return [pts, uvs]


## Cắt đa giác lồi theo hình chữ nhật (Sutherland–Hodgman).
static func _clip_rect(p: PackedVector2Array, r: Rect2) -> PackedVector2Array:
	for e in 4:
		var n := p.size()
		if n == 0:
			break
		var out := PackedVector2Array()
		for i in n:
			var a := p[i - 1]
			var b := p[i]
			var va := _edge_val(a, r, e)
			var vb := _edge_val(b, r, e)
			if vb >= 0.0:
				if va < 0.0:
					out.append(a + (b - a) * (va / (va - vb)))
				out.append(b)
			elif va >= 0.0:
				out.append(a + (b - a) * (va / (va - vb)))
		p = out
	return p


static func _edge_val(v: Vector2, r: Rect2, e: int) -> float:
	match e:
		0:
			return v.x - r.position.x
		1:
			return r.end.x - v.x
		2:
			return v.y - r.position.y
	return r.end.y - v.y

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
