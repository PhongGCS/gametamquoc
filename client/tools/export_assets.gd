extends SceneTree
## Tách ảnh / nhạc lớn ra khỏi index.pck của bản web — chạy LÚC BUILD trên BẢN SAO client, SAU tools/trim_sheets.gd:
##   godot --headless --path <bản sao client> --script res://tools/export_assets.gd -- <thư mục ra> <thư mục cache>
## Lý do: bản web giữ nguyên index.pck trong RAM suốt buổi chơi; pck chứa ảnh mọi map / quái / NPC / chân dung / nhạc
## (268 MB) → điện thoại bị giết tab. Client tải các file này khi cần (scripts/assets.gd).
## Ra:
##  - <ra>/<tên>.<12 ký tự SHA-256>.webp: ảnh (WebP không mất chất lượng) + <tên>.<băm>.h.webp bản nửa cho "Ảnh nhẹ";
##    <tên>.<băm>.ogg: nhạc; <ra>/list.txt: tên mọi file (service worker xoá file cũ khỏi cache theo danh sách này)
##  - res://assets/remote.json: { "v": 1, "f": { "res://…": [file, rộng, cao, file bản nửa | ""] } }
##  - res://assets/sprites/prop_metrics.json: số đo prop tính sẵn (SpriteSheets.prop_metrics) — client không đọc được
##    điểm ảnh của ảnh chưa tải
##  - thêm mẫu loại trừ vào export_presets.cfg (của bản sao) → các file này không vào index.pck
## Cache theo SHA-256 nội dung file nguồn (sau khi cắt viền): lần build sau chỉ mã hoá ảnh đổi.
## TQ_REMOTE_ASSETS=0 → không làm gì (build kiểu cũ, mọi thứ trong pck).

const SPRITES := "res://assets/sprites/"
## Sprite tách ra ngoài pck (theo tiền tố tên). Ở lại pck: terrain_ / decal_ (nền map dựng ngay khi vào map; nước đọc
## điểm ảnh), icon_ / skill_ (ô đồ, thanh chiêu: nhỏ, cần hiện ngay), node_, ui_, các file json.
const REMOTE_PREFIXES := ["hero_", "npc_", "mon_", "boss_", "mount_", "helm_", "hair_", "cape_", "weapon_", "portrait_",
	"prop_", "fx_"]
## Có thêm bản nửa kích thước: ảnh to mà nhoè chút khó thấy (hiệu ứng chiêu, nhà cửa / cây, chân dung) + tranh Sử Ký.
## Nhân vật / quái / NPC / boss / ngựa / đồ mặc giữ nguyên nét (đã cắt viền nên vốn nhỏ).
const HALF_PREFIXES := ["fx_", "prop_", "portrait_"]
const SU_KY := "res://assets/su_ky/"
const MUSIC := "res://assets/audio/music/"
const PRESETS := "res://export_presets.cfg"
const TRIM := "res://assets/sprites/trim.json"


func _init() -> void:
	if OS.get_environment("TQ_REMOTE_ASSETS") == "0":
		print("EXPORT_ASSETS: TQ_REMOTE_ASSETS=0 → giữ mọi file trong pck")
		quit(0)
		return
	var args := OS.get_cmdline_user_args()
	if args.size() < 2:
		printerr("EXPORT_ASSETS: cần <thư mục ra> <thư mục cache>")
		quit(1)
		return
	var out_dir: String = args[0]
	var cache: String = args[1]
	DirAccess.make_dir_recursive_absolute(out_dir)
	DirAccess.make_dir_recursive_absolute(cache)
	var t0 := Time.get_ticks_msec()
	var ss = load("res://scripts/sprite_sheet.gd")
	var excl := _preset_patterns("exclude_filter")
	var trim := {}
	if FileAccess.file_exists(TRIM):
		var tj = JSON.parse_string(FileAccess.get_file_as_string(TRIM))
		if tj is Dictionary and tj.get("sheets") is Dictionary:
			trim = tj.sheets
	# [đường dẫn res://, loại: "img" (sprite PNG) | "paint" (tranh WebP) | "raw" (nhạc), có bản nửa]
	var jobs: Array = []
	for f in DirAccess.get_files_at(SPRITES):
		if f.ends_with(".png") and REMOTE_PREFIXES.any(func(p): return f.begins_with(p)):
			jobs.append([SPRITES + f, "img", HALF_PREFIXES.any(func(p): return f.begins_with(p))])
	for f in DirAccess.get_files_at(SU_KY):
		if f.ends_with(".webp"):
			jobs.append([SU_KY + f, "paint", true])
	for f in DirAccess.get_files_at(MUSIC):
		if f.ends_with(".ogg"):
			jobs.append([MUSIC + f, "raw", false])
	var manifest := {}
	var names := PackedStringArray()
	var prop_pre := {}
	var n_new := 0
	var bytes_full := 0
	var bytes_half := 0
	for jb in jobs:
		var path: String = jb[0]
		var kind: String = jb[1]
		var half: bool = jb[2]
		if _excluded(path, excl):
			continue  # export_presets đã loại (đồ v1…): không vào pck thì cũng không phục vụ
		var src := ProjectSettings.globalize_path(path)
		var sha := FileAccess.get_sha256(src)
		if sha == "":
			printerr("EXPORT_ASSETS: không đọc được ", src)
			quit(1)
			return
		var ext := "ogg" if kind == "raw" else "webp"
		var c_full := cache.path_join(sha + "." + ext)
		var c_half := cache.path_join(sha + ".h.webp")
		var c_meta := cache.path_join(sha + ".json")
		var img: Image = null
		var meta = null
		if FileAccess.file_exists(c_meta):
			meta = JSON.parse_string(FileAccess.get_file_as_string(c_meta))
		if not (meta is Dictionary) or not FileAccess.file_exists(c_full) or (half and not FileAccess.file_exists(c_half)):
			n_new += 1
			meta = {"w": 0, "h": 0}
			if kind == "raw":
				_copy(src, c_full)
			else:
				img = _load(src)
				if img == null:
					quit(1)
					return
				meta = {"w": img.get_width(), "h": img.get_height()}
				if kind == "paint":
					_copy(src, c_full)  # tranh đã là WebP: giữ nguyên
				elif img.save_webp(c_full, false) != OK:
					printerr("EXPORT_ASSETS: ghi WebP lỗi ", c_full)
					quit(1)
					return
				if half and _save_half(img, c_half, kind == "paint") != OK:
					printerr("EXPORT_ASSETS: ghi bản nửa lỗi ", c_half)
					quit(1)
					return
			var fm := FileAccess.open(c_meta, FileAccess.WRITE)
			fm.store_string(JSON.stringify(meta))
			fm.close()
		var base := path.get_file().get_basename()
		var name := "%s.%s.%s" % [base, sha.left(12), ext]
		_copy(c_full, out_dir.path_join(name))
		names.append(name)
		bytes_full += _size(c_full)
		var hname := ""
		if half:
			hname = "%s.%s.h.webp" % [base, sha.left(12)]
			_copy(c_half, out_dir.path_join(hname))
			names.append(hname)
			bytes_half += _size(c_half)
		manifest[path] = [name, int(meta.w), int(meta.h), hname]
		# số đo prop: đo trên ảnh gọn + dữ liệu cắt viền, cache theo (băm ảnh, băm dữ liệu cắt)
		if kind == "img" and base.begins_with("prop_"):
			var tr_b64: String = str(trim.get(base, ""))
			var c_pm := cache.path_join("%s.%s.pm.json" % [sha, tr_b64.md5_text().left(8)])
			var pm = null
			if FileAccess.file_exists(c_pm):
				pm = JSON.parse_string(FileAccess.get_file_as_string(c_pm))
			if not (pm is Array):
				if img == null:
					img = _load(src)
					if img == null:
						quit(1)
						return
				var raw := Marshalls.base64_to_raw(tr_b64) if tr_b64 != "" else PackedByteArray()
				if raw.size() < 12 or raw.decode_u16(0) != img.get_width() or raw.decode_u16(2) != img.get_height():
					raw = PackedByteArray()  # giống SpriteSheets._trim_data: không khớp → coi như ảnh nguyên
				var sz := Vector2(img.get_width(), img.get_height())
				if not raw.is_empty():
					sz = Vector2(raw.decode_u16(4) * raw.decode_u16(8), raw.decode_u16(6) * raw.decode_u16(10))
				var m: Dictionary = ss.measure_prop(img, raw, sz)
				var u: Rect2 = m.used
				pm = [u.position.x, u.position.y, u.size.x, u.size.y, m.base0, m.base1]
				var fp := FileAccess.open(c_pm, FileAccess.WRITE)
				fp.store_string(JSON.stringify(pm))
				fp.close()
			prop_pre[base] = pm
	_write("res://assets/remote.json", JSON.stringify({"v": 1, "f": manifest}))
	_write(SPRITES + "prop_metrics.json", JSON.stringify(prop_pre))
	var fl := FileAccess.open(out_dir.path_join("list.txt"), FileAccess.WRITE)
	fl.store_string("\n".join(names) + "\n")
	fl.close()
	# loại các file đã tách khỏi index.pck (bản sao export_presets.cfg)
	var pats := PackedStringArray()
	for p in REMOTE_PREFIXES:
		pats.append("assets/sprites/%s*.png" % p)
	pats.append("assets/su_ky/*.webp")
	pats.append("assets/audio/music/*.ogg")
	var preset := FileAccess.get_file_as_string(PRESETS)
	var key := "\nexclude_filter=\""
	var at := preset.find(key)
	if at < 0:
		printerr("EXPORT_ASSETS: không thấy exclude_filter trong ", PRESETS)
		quit(1)
		return
	at += key.length()
	preset = preset.left(at) + ", ".join(pats) + ", " + preset.substr(at)
	_write(PRESETS, preset)
	print("EXPORT_ASSETS: %d file (%d mã hoá mới, %d prop đo sẵn), bản đủ %.1f MB + bản nửa %.1f MB → %s trong %.0f s" % [
		names.size(), n_new, prop_pre.size(), bytes_full / 1048576.0, bytes_half / 1048576.0, out_dir,
		(Time.get_ticks_msec() - t0) / 1000.0])
	quit(0)


func _load(src: String) -> Image:
	var img := Image.load_from_file(src)
	if img == null or img.is_empty():
		printerr("EXPORT_ASSETS: đọc ảnh lỗi ", src)
		return null
	if img.is_compressed():
		img.decompress()
	return img


## Bản nửa kích thước: loang màu mép vào vùng trong suốt (khỏi viền tối khi trung bình 2×2) rồi thu nhỏ 2 lần.
## Sprite: WebP không mất chất lượng (giữ alpha sạch); tranh: WebP nén 85%.
func _save_half(img: Image, dst: String, paint: bool) -> int:
	var h: Image = img.duplicate()
	if not paint and h.get_format() != Image.FORMAT_RGBA8:
		h.convert(Image.FORMAT_RGBA8)
	h.fix_alpha_edges()  # chỉ tác dụng với RGBA8
	h.shrink_x2()
	return h.save_webp(dst, paint, 0.85)


func _size(p: String) -> int:
	var f := FileAccess.open(p, FileAccess.READ)
	return 0 if f == null else int(f.get_length())


func _copy(a: String, b: String) -> void:
	if DirAccess.copy_absolute(a, b) != OK:
		printerr("EXPORT_ASSETS: chép lỗi %s → %s" % [a, b])


func _write(res_path: String, text: String) -> void:
	var f := FileAccess.open(res_path, FileAccess.WRITE)
	f.store_string(text)
	f.close()


## Mẫu lọc của preset Web (dòng `<key>="a, b, c"`), dạng Godot so khớp: "res://" + mẫu.
func _preset_patterns(key: String) -> PackedStringArray:
	var out := PackedStringArray()
	for line in FileAccess.get_file_as_string(PRESETS).split("\n"):
		if line.begins_with(key + "=\""):
			for p in line.trim_prefix(key + "=\"").trim_suffix("\"").split(","):
				p = p.strip_edges()
				if p != "":
					out.append(p if p.begins_with("res://") else "res://" + p)
			break
	return out


func _excluded(path: String, pats: PackedStringArray) -> bool:
	for p in pats:
		if path.matchn(p) or path.get_file().matchn(p):
			return true
	return false
