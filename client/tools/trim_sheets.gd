extends SceneTree
## Cắt viền trong suốt từng ô của sheet nhân vật v2 / quái / NPC / boss / ngựa / hiệu ứng chiêu / nhà cửa, cây cối rồi
## xếp gọn — chạy LÚC BUILD bản web, trên
## BẢN SAO của client (ghi đè ảnh tại chỗ, không chạy trên thư mục trong git):
##   godot --headless --path <bản sao client> --script res://tools/trim_sheets.gd
## Ra: mỗi sheet thành ảnh gọn cùng tên + res://assets/sprites/trim.json (định dạng: scripts/sprite_sheet.gd, mục "sheet
## cắt viền"). Client vẽ qua SpriteSheets.draw_cell. Lý do: lớp đồ v2 chỉ ~5% điểm ảnh có hình mà mỗi sheet giải nén
## 3,5 MB trên GPU → điện thoại hết bộ nhớ. Mảnh trùng nhau (khung lặp) dùng chung 1 chỗ.
## Lưới ô tính đúng như client vẽ: sheet nhân vật / quái… = SpriteSheets.cell_size, hiệu ứng = SpriteSheets.fx_cell,
## prop = cả ảnh 1 ô (dải hoạt ảnh _anim: ô vuông theo chiều cao); không chia hết → bỏ qua sheet đó.
## Tự kiểm: mỗi ô, vùng có hình trong ảnh gọn phải trùng từng byte với ô gốc; sai → dừng với mã lỗi 1.

const PREFIXES := ["hero_g2_", "mon_", "npc_", "boss_", "mount_", "fx_", "prop_"]
const DIRS := ["_down", "_side", "_up"]
## viền trong suốt quanh mỗi mảnh (lọc mịn không lem sang mảnh bên cạnh). 2 px: giữa 2 mảnh trống 4 px → bản nửa kích
## thước ("Ảnh nhẹ", tools/export_assets.gd) vẫn còn ≥ 1 điểm ảnh trống giữa các mảnh. Client nới TRIM_PAD (≤ PAD).
const PAD := 2
const MAX_W := 4096


func _init() -> void:
	var ss = load("res://scripts/sprite_sheet.gd")
	var dir := ProjectSettings.globalize_path("res://assets/sprites/")
	var out := {}
	var n_ok := 0
	var n_skip := 0
	var before := 0
	var after := 0
	var t0 := Time.get_ticks_msec()
	var verbose := OS.get_environment("TRIM_VERBOSE") != ""
	for f in DirAccess.get_files_at(dir):
		if not f.ends_with(".png"):
			continue
		var code := f.get_basename()
		if not PREFIXES.any(func(p): return code.begins_with(p)):
			continue
		var img := Image.load_from_file(dir + f)
		if img == null or img.is_empty():
			continue
		if img.is_compressed():
			img.decompress()
		img.convert(Image.FORMAT_RGBA8)
		var cell := _cell(ss, code, img)
		var cw := int(cell.x)
		var ch := int(cell.y)
		if cw < 8 or ch < 8 or cell.x != cw or cell.y != ch or img.get_width() % cw != 0 or img.get_height() % ch != 0:
			n_skip += 1
			if verbose:
				print("TRIM bỏ qua (ô %s không chia hết %dx%d): %s" % [cell, img.get_width(), img.get_height(), code])
			continue
		var res = _trim(img, cw, ch)
		if res == null:
			n_skip += 1
			if verbose:
				print("TRIM bỏ qua (cắt không nhỏ hơn): %s" % code)
			continue
		if not _verify(img, res.atlas, res.data, cw, ch):
			printerr("TRIM: tự kiểm SAI ở %s" % f)
			quit(1)
			return
		before += img.get_width() * img.get_height() * 4
		after += res.atlas.get_width() * res.atlas.get_height() * 4
		res.atlas.save_png(dir + f)
		out[code] = Marshalls.raw_to_base64(res.data)
		n_ok += 1
	var fa := FileAccess.open(dir + "trim.json", FileAccess.WRITE)
	fa.store_string(JSON.stringify({"v": 1, "sheets": out}))
	fa.close()
	print("TRIM: %d sheet cắt, %d bỏ qua; ảnh giải nén %d MB → %d MB (%.1f lần) trong %.0f s" % [n_ok, n_skip,
		before / 1048576, after / 1048576, float(before) / maxf(1.0, float(after)), (Time.get_ticks_msec() - t0) / 1000.0])
	quit(0)


## Lưới ô client dùng khi vẽ ảnh này.
func _cell(ss, code: String, img: Image) -> Vector2:
	var w := img.get_width()
	var h := img.get_height()
	if code.begins_with("fx_"):
		return ss.fx_cell(code, w, h)  # SpriteSheets.fx_info / draw_fx
	if code.begins_with("prop_"):
		return Vector2(h, h) if code.ends_with("_anim") else Vector2(w, h)  # deco_view / entity_view._draw_prop_npc
	return ss.cell_size(_base(code), ImageTexture.create_from_image(img))


## Code client dùng khi tính ô: bỏ đuôi hướng (sheet theo hướng dùng chung bố cục của code gốc).
func _base(code: String) -> String:
	for d in DIRS:
		if code.ends_with(d):
			return code.left(-d.length())
		var i := code.find(d + "_")  # mount_x_side_fg
		if i > 0:
			return code.left(i)
	return code


## → {atlas: Image, data: PackedByteArray} hoặc null nếu cắt không lợi.
func _trim(img: Image, cw: int, ch: int):
	var cols := img.get_width() / cw
	var rows := img.get_height() / ch
	var cells: Array = []  # [i, Rect2i tuyệt đối trên ảnh gốc]
	var area := 0
	for r in rows:
		for c in cols:
			var u := img.get_region(Rect2i(c * cw, r * ch, cw, ch)).get_used_rect()
			var abs_r := Rect2i(Vector2i(c * cw, r * ch) + u.position, u.size)
			cells.append([r * cols + c, abs_r])
			if u.size.x > 0 and u.size.y > 0:
				area += (u.size.x + 2 * PAD) * (u.size.y + 2 * PAD)
	# mảnh trùng nhau (khung lặp lại) → dùng chung
	var uniq: Dictionary = {}  # key -> chỉ số mảnh trong `pieces`
	var pieces: Array = []  # [Rect2i nguồn, vị trí trong ảnh gọn]
	var piece_of: Dictionary = {}  # i ô -> chỉ số mảnh
	for e in cells:
		var rc: Rect2i = e[1]
		if rc.size.x <= 0 or rc.size.y <= 0:
			continue
		var data := img.get_region(rc).get_data()
		var key := "%d,%d,%d" % [rc.size.x, rc.size.y, hash(data)]
		var found := -1
		if uniq.has(key):
			for pi in uniq[key]:
				if img.get_region(pieces[pi][0]).get_data() == data:
					found = pi
					break
		if found < 0:
			found = pieces.size()
			pieces.append([rc, Vector2i.ZERO])
			if not uniq.has(key):
				uniq[key] = []
			uniq[key].append(found)
		piece_of[e[0]] = found
	if pieces.is_empty():
		return null
	# xếp kệ: cao trước, rộng ảnh ≈ căn bậc hai diện tích
	var order := range(pieces.size())
	order.sort_custom(func(a, b): return pieces[a][0].size.y > pieces[b][0].size.y)
	var maxw := 0
	for p in pieces:
		maxw = maxi(maxw, p[0].size.x + 2 * PAD)
	var aw := clampi(int(ceil(sqrt(float(area)) * 1.1)), maxw, MAX_W)
	aw = (aw + 3) / 4 * 4
	var x := 0
	var y := 0
	var shelf := 0
	for pi in order:
		var sz: Vector2i = pieces[pi][0].size + Vector2i(2 * PAD, 2 * PAD)
		if x + sz.x > aw:
			x = 0
			y += shelf
			shelf = 0
		pieces[pi][1] = Vector2i(x + PAD, y + PAD)
		x += sz.x
		shelf = maxi(shelf, sz.y)
	var ah := (y + shelf + 1) / 2 * 2  # chẵn: bản nửa thu đúng 2 lần, toạ độ mảnh không lệch
	if ah > MAX_W or aw * ah >= img.get_width() * img.get_height():
		return null  # không nhỏ hơn → giữ nguyên
	var atlas := Image.create_empty(aw, ah, false, Image.FORMAT_RGBA8)
	for p in pieces:
		atlas.blit_rect(img, p[0], p[1])
	var data := PackedByteArray()
	data.resize(12 + cols * rows * 12)
	for k in [[0, aw], [2, ah], [4, cw], [6, ch], [8, cols], [10, rows]]:
		data.encode_u16(k[0], k[1])
	for e in cells:
		var i: int = e[0]
		var o := 12 + i * 12
		if not piece_of.has(i):
			continue  # ô trống: rộng 0 (mảng đã đầy 0)
		var p = pieces[piece_of[i]]
		var rc: Rect2i = e[1]
		data.encode_u16(o, p[1].x)
		data.encode_u16(o + 2, p[1].y)
		data.encode_u16(o + 4, rc.size.x)
		data.encode_u16(o + 6, rc.size.y)
		data.encode_u16(o + 8, rc.position.x - (i % cols) * cw)
		data.encode_u16(o + 10, rc.position.y - (i / cols) * ch)
	return {"atlas": atlas, "data": data}


## Đọc lại đúng như client (data → vùng ảnh gọn + lệch trong ô): mỗi ô, phần có hình phải trùng từng byte với ô gốc.
func _verify(img: Image, atlas: Image, data: PackedByteArray, cw: int, ch: int) -> bool:
	var cols := data.decode_u16(8)
	var rows := data.decode_u16(10)
	if data.decode_u16(0) != atlas.get_width() or data.decode_u16(2) != atlas.get_height():
		return false
	for r in rows:
		for c in cols:
			var o := 12 + (r * cols + c) * 12
			var w := data.decode_u16(o + 4)
			var used := img.get_region(Rect2i(c * cw, r * ch, cw, ch)).get_used_rect()
			if w == 0:
				if used.size.x > 0 and used.size.y > 0:
					return false
				continue
			var h := data.decode_u16(o + 6)
			if used != Rect2i(data.decode_u16(o + 8), data.decode_u16(o + 10), w, h):
				return false
			var a := atlas.get_region(Rect2i(data.decode_u16(o), data.decode_u16(o + 2), w, h)).get_data()
			var b := img.get_region(Rect2i(c * cw + used.position.x, r * ch + used.position.y, w, h)).get_data()
			if a != b:
				return false
	return true
