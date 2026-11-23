extends Node
## Pilot 2: render GLB đã rig → khung PNG nền trong suốt theo job json. /out/<row>_<dir>_<f>.png + /out/meta.json
## Mỗi hàng: {"row","glb","clip","frames","mode":"loop|once","t0","t1","inplace","face_fix","yaw","yaw_win",
##   "src": "res://glb/x.glb" (lấy clip từ model khác → retarget theo tên xương), "mask_rest": [xương giữ tư thế bind],
##   "ride": {...} (chân cưỡi dựng tay), "horse": {"clip","t0","t1","mode"} (nếu job có "mount")}
## job: {"size","pitch","ortho","center_y","outline","dirs":{name:deg},"rows":[...],
##   "weapon": {"tex","grip":[px,px],"len": phần chiều cao nhân vật,"bone":"RightHand","want":[x,y,z]},
##   "mount": {"glb","scale","saddle_bone","saddle_off":[x,y,z]}}
var job: Dictionary
var vp: SubViewport
var cam: Camera3D
var pivot: Node3D
var cur: Node3D
var ap: AnimationPlayer
var sk: Skeleton3D
var srcs := {}          # path → {"node","ap","sk"}
var horse := {}         # {"node","ap","sk"}
var toon := preload("res://toon.gdshader")
var outl := preload("res://outline.gdshader")
var meta := {"frames": {}}
var d_local := Vector3.ZERO
var wcard: MeshInstance3D
var wsize := Vector2.ONE
var wgrip_off := Vector2.ZERO
var char_h := 1.7
var lift_y := 0.0
var cur_dir_deg := 0.0

func _ready() -> void:
	var jf := "res://job.json"
	for a in OS.get_cmdline_user_args():
		if a.ends_with(".json"):
			jf = a
	job = JSON.parse_string(FileAccess.get_file_as_string(jf))
	var size := int(job.get("size", 512))
	vp = SubViewport.new()
	vp.size = Vector2i(size, size)
	vp.transparent_bg = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.own_world_3d = true
	add_child(vp)
	var env := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_CLEAR_COLOR
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.environment = e
	vp.add_child(env)
	pivot = Node3D.new()
	vp.add_child(pivot)
	cam = Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = float(job.get("ortho", 2.4))
	cam.near = 0.05
	cam.far = 80.0
	var pitch := deg_to_rad(float(job.get("pitch", 22)))
	var cy := float(job.get("center_y", 0.85))
	cam.position = Vector3(0, cy + 20.0 * sin(pitch), 20.0 * cos(pitch))
	vp.add_child(cam)
	cam.look_at(Vector3(0, cy, 0), Vector3.UP)
	cam.current = true
	await get_tree().process_frame
	meta["origin_px"] = _v2a(cam.unproject_position(Vector3.ZERO))
	meta["unit_px"] = _v2a(cam.unproject_position(Vector3(0, 1, 0)) - cam.unproject_position(Vector3.ZERO))
	meta["size"] = size
	if job.has("mount"):
		_load_mount()
	var loaded := ""
	for r in job.rows:
		if r.glb != loaded:
			_load(r.glb)
			loaded = r.glb
		var src_path := str(r.get("src", ""))
		var s_ap := ap
		var s_sk := sk
		if src_path != "":
			var s := _src(src_path)
			s_ap = s.ap
			s_sk = s.sk
			ap.active = false
		else:
			ap.active = true
		var clip := _find_clip(s_ap, str(r.clip))
		if clip == "":
			push_error("no clip " + str(r.clip) + ": " + str(s_ap.get_animation_list()))
			continue
		var an: Animation = s_ap.get_animation(clip)
		_fix_root(an, bool(r.get("inplace", true)), clip, str(r.get("root_bone", "Hips")))
		s_ap.active = true
		s_ap.play(clip)
		s_ap.speed_scale = 0.0
		var yaw := 0.0
		if bool(r.get("face_fix", true)):
			yaw = _mean_yaw(an, r.get("yaw_win", [0.0, 1.0]), s_ap, s_sk)
		yaw -= deg_to_rad(float(r.get("yaw", 0.0)))
		meta["yaw_" + str(r.row)] = rad_to_deg(yaw)
		var h_an: Animation = null
		var hr: Dictionary = r.get("horse", {})
		if not horse.is_empty() and not hr.is_empty() and str(hr.get("glb", job.mount.glb)) != _horse_glb:
			_load_mount(str(hr.get("glb", job.mount.glb)))
		if not horse.is_empty() and not hr.is_empty():
			var hc := _find_clip(horse.ap, str(hr.clip))
			h_an = horse.ap.get_animation(hc)
			pass  # ngựa: giữ tại chỗ theo không gian thế giới (_horse_inplace)
			horse.ap.play(hc)
			horse.ap.speed_scale = 0.0
		var n := int(r.frames)
		cur.position = Vector3(0, lift_y, 0)
		for dir in job.dirs:
			cur_dir_deg = float(job.dirs[dir])
			pivot.rotation = Vector3(0, deg_to_rad(float(job.dirs[dir])) - yaw, 0)
			var fr := []
			for i in n:
				var t := _t(r, an.length, i, n)
				s_ap.active = true
				s_ap.seek(t, true)
				if src_path != "":
					s_ap.active = false
					retarget_mirror = bool(r.get("mirror", false))
					_retarget(s_sk, r.get("mask_rest", []))
				else:
					s_ap.active = false
				for rb in r.get("rest_bones", []):
					var rbi := sk.find_bone(str(rb))
					if rbi >= 0:
						sk.set_bone_pose_rotation(rbi, sk.get_bone_rest(rbi).basis.get_rotation_quaternion())
				var bsc: Dictionary = r.get("bone_scale", job.get("bone_scale", {}))
				for bn in bsc:
					var bsi := sk.find_bone(str(bn))
					if bsi >= 0:
						sk.set_bone_pose_scale(bsi, Vector3.ONE * float(bsc[bn]))
				if r.has("face_clamp"):
					_face_clamp(r.face_clamp)
				if r.has("ride"):
					_apply_ride(r.ride, i)
				if h_an != null:
					horse.ap.active = true
					horse.ap.seek(_t(hr, h_an.length, i, n), true)
					horse.ap.active = false
					_horse_inplace(i == 0, bool(hr.get("inplace", true)))
					_seat_rider()
				if r.has("inplace_world"):
					_inplace_world(str(r.inplace_world), i == 0, bool(r.get("keep_motion", false)))
				var procs: Array = r.get("proc_dir", {}).get(dir, r.get("proc", []))
				if procs.size() > 0:
					_apply_proc(procs[mini(i, procs.size() - 1)], i == 0)
				_place_weapon(r)
				await RenderingServer.frame_post_draw
				await RenderingServer.frame_post_draw
				vp.get_texture().get_image().save_png("/out/%s_%s_%d.png" % [r.row, dir, i])
				fr.append(_bones())
			meta.frames["%s_%s" % [r.row, dir]] = fr
		print("done ", r.row, " (", clip, " len=", an.length, ")")
	var f := FileAccess.open("/out/meta.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(meta, " "))
	f.close()
	get_tree().quit()

var _p0 := Vector3.ZERO
## giữ tâm thân (trung điểm các xương trong `bones`, vd "hips,chest") ở gốc; inplace=false: chỉ dời theo khung đầu (giữ lao tới / ngã)
func _inplace_world(bones: String, first: bool, keep_motion := false) -> void:
	cur.position = Vector3(0, lift_y, 0)
	var p := Vector3.ZERO
	var names := bones.split(",")
	for bn in names:
		p += pivot.to_local((sk.global_transform * sk.get_bone_global_pose(sk.find_bone(bn))).origin)
	p /= float(names.size())
	if first:
		_p0 = p
	var q := _p0 if keep_motion else p
	cur.position = Vector3(-q.x, lift_y, -q.z)

func _t(r: Dictionary, length: float, i: int, n: int) -> float:
	var t0 := float(r.get("t0", 0.0)) * length
	var t1 := float(r.get("t1", 1.0)) * length
	var t: float
	if str(r.get("mode", "loop")) == "loop":
		t = t0 + (t1 - t0) * float(i) / float(n)
	else:
		t = t0 + (t1 - t0) * float(i) / float(maxi(n - 1, 1))
	return minf(t, length - 0.001)

func _v2a(v: Vector2) -> Array:
	return [snappedf(v.x, 0.01), snappedf(v.y, 0.01)]

func _materials(root: Node, outline: float) -> void:
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		var m = mi.mesh.surface_get_material(0)
		var sm := ShaderMaterial.new()
		sm.shader = toon
		if m is StandardMaterial3D and m.albedo_texture != null:
			sm.set_shader_parameter("tex", m.albedo_texture)
		if outline > 0.0:
			var ol := ShaderMaterial.new()
			ol.shader = outl
			ol.set_shader_parameter("width", outline)
			sm.next_pass = ol
		mi.material_override = sm

func _load(path: String) -> void:
	if cur != null:
		cur.queue_free()
	var ps: PackedScene = load(path)
	cur = ps.instantiate()
	pivot.add_child(cur)
	ap = cur.find_children("*", "AnimationPlayer", true, false)[0]
	sk = cur.find_children("*", "Skeleton3D", true, false)[0]
	var aabb := AABB()
	for mi in cur.find_children("*", "MeshInstance3D", true, false):
		aabb = mi.get_aabb() if aabb.size == Vector3.ZERO else aabb.merge(mi.get_aabb())
	char_h = aabb.size.y
	lift_y = -aabb.position.y if aabb.position.y < -0.05 else 0.0
	cur.position = Vector3(0, lift_y, 0)
	var ms: Array = job.get("model_scale", [1, 1, 1])
	cur.scale = Vector3(float(ms[0]), float(ms[1]), float(ms[2]))
	meta["aabb"] = [aabb.position.x, aabb.position.y, aabb.position.z, aabb.size.x, aabb.size.y, aabb.size.z]
	meta["bones"] = []
	for b in sk.get_bone_count():
		meta.bones.append(sk.get_bone_name(b))
	_materials(cur, float(job.get("outline", 0.03)))
	if job.has("weapon") and wcard == null:
		_make_weapon()

func _src(path: String) -> Dictionary:
	if srcs.has(path):
		return srcs[path]
	var ps: PackedScene = load(path)
	var n: Node3D = ps.instantiate()
	n.visible = false
	add_child(n)  # ngoài viewport: chỉ lấy tư thế xương
	var d := {"node": n, "ap": n.find_children("*", "AnimationPlayer", true, false)[0], "sk": n.find_children("*", "Skeleton3D", true, false)[0]}
	srcs[path] = d
	return d

func _find_clip(p: AnimationPlayer, c: String) -> String:
	for a in p.get_animation_list():
		if a == c:
			return a
	for a in p.get_animation_list():
		if a.to_lower().contains(c.to_lower()):
			return a
	return ""

var _fixed := {}
func _fix_root(an: Animation, inplace: bool, key: String, root_bone: String) -> void:
	var k := key + str(an.get_instance_id())
	if _fixed.has(k) or not inplace:
		return
	_fixed[k] = true
	for t in an.get_track_count():
		if an.track_get_type(t) != Animation.TYPE_POSITION_3D:
			continue
		var p := str(an.track_get_path(t))
		if root_bone != "" and not p.ends_with(":" + root_bone):
			continue
		if root_bone == "" and an.track_get_key_count(t) < 2:
			continue
		var k0: Vector3 = an.track_get_key_value(t, 0)
		for i in an.track_get_key_count(t):
			var v: Vector3 = an.track_get_key_value(t, i)
			v.x = k0.x
			v.z = k0.z
			an.track_set_key_value(t, i, v)
		if root_bone == "":
			break  # quadruped: track vị trí đầu tiên = xương gốc

## Hướng mặt trung bình của clip (so với tư thế nghỉ) → xoay bù.
func _mean_yaw(an: Animation, win: Array, p: AnimationPlayer, s: Skeleton3D) -> float:
	var acc := Vector2.ZERO
	var names := []
	for bn in ["Hips", "Spine02", "Head"]:
		if s.find_bone(bn) >= 0:
			names.append(bn)
	if names.is_empty():
		return 0.0
	for k in 24:
		var t := an.length * (float(win[0]) + (float(win[1]) - float(win[0])) * float(k) / 23.0)
		p.seek(minf(t, an.length - 0.001), true)
		for bn in names:
			var b := s.find_bone(bn)
			var rel := s.get_bone_global_pose(b).basis.orthonormalized() * s.get_bone_global_rest(b).basis.orthonormalized().inverse()
			var f := rel * Vector3(0, 0, 1)
			var h := Vector2(f.x, f.z)
			if h.length() > 0.2:
				acc += h.normalized()
	return atan2(acc.x, acc.y)

## Retarget theo tên xương: delta xoay toàn cục (so với rest) của nguồn áp lên rest của đích; hông dời theo tỉ lệ chiều cao hông.
var retarget_mirror := false
const MIR := Basis(Vector3(-1, 0, 0), Vector3(0, 1, 0), Vector3(0, 0, 1))
func _mirror_name(n: String) -> String:
	if n.begins_with("Left"):
		return "Right" + n.substr(4)
	if n.begins_with("Right"):
		return "Left" + n.substr(5)
	return n

func _retarget(s: Skeleton3D, mask: Array) -> void:
	var hs := s.find_bone("Hips")
	var ht := sk.find_bone("Hips")
	var ratio := sk.get_bone_global_rest(ht).origin.y / maxf(0.001, s.get_bone_global_rest(hs).origin.y)
	for b in sk.get_bone_count():
		var bn := sk.get_bone_name(b)
		var sb := s.find_bone(_mirror_name(bn) if retarget_mirror else bn)
		if sb < 0 or bn in mask:
			sk.set_bone_pose_rotation(b, sk.get_bone_rest(b).basis.get_rotation_quaternion())
			continue
		var delta := s.get_bone_global_pose(sb).basis.orthonormalized() * s.get_bone_global_rest(sb).basis.orthonormalized().inverse()
		if retarget_mirror:
			delta = MIR * delta * MIR
		var tg := delta * sk.get_bone_global_rest(b).basis.orthonormalized()
		var par := sk.get_bone_parent(b)
		var local := tg
		if par >= 0:
			local = sk.get_bone_global_pose(par).basis.orthonormalized().inverse() * tg
		sk.set_bone_pose_rotation(b, local.get_rotation_quaternion())
		if b == ht:
			var dp := s.get_bone_global_pose(sb).origin - s.get_bone_global_rest(sb).origin
			if retarget_mirror:
				dp.x = -dp.x
			sk.set_bone_pose_position(b, sk.get_bone_rest(b).origin + dp * ratio)

func _apply_ride(cfg: Dictionary, f: int) -> void:
	var lift := float(cfg.get("lift", 75.0))
	var spread := float(cfg.get("spread", 24.0))
	var knee := float(cfg.get("knee", 82.0))
	var swing: Array = cfg.get("swing", [])
	var sw := float(swing[f % swing.size()]) if swing.size() > 0 else 0.0
	for side in [["Left", 1.0], ["Right", -1.0]]:
		_rot_g(side[0] + "UpLeg", Vector3(0, 0, 1), spread * side[1])
		_rot_g(side[0] + "UpLeg", Vector3(1, 0, 0), -lift)
		_rot_g(side[0] + "Leg", Vector3(1, 0, 0), knee + sw * side[1])

## Động tác dựng tay theo khung: {"move":[x,y,z] (hệ model), "rot":{xương:[ax,ay,az,độ]} (trục hệ model), "roll": độ (lăn ngang quanh trục dọc thân)}
var _cy0 := 0.0
func _apply_proc(p: Dictionary, first: bool) -> void:
	var rots: Dictionary = p.get("rot", {})
	for bn in rots:
		var v: Array = rots[bn]
		_rot_m(str(bn), Vector3(float(v[0]), float(v[1]), float(v[2])), float(v[3]))
	var mv: Array = p.get("move", [0, 0, 0])
	cur.position += Vector3(float(mv[0]), float(mv[1]), float(mv[2]))
	var roll := deg_to_rad(float(p.get("roll", 0.0)))
	var pit := deg_to_rad(float(p.get("pitch", 0.0)))
	cur.rotation = Vector3(0, 0, 0)
	var cy := _center_y()
	if first:
		_cy0 = cy
	if roll != 0.0 or pit != 0.0:
		cur.rotation = Vector3(pit, 0, roll)
		var target := lerpf(_cy0, float(p.get("lie_h", 0.22)), maxf(sin(absf(roll)), sin(absf(pit))))
		cur.position.y += target - _center_y()
	if bool(p.get("center", false)):
		var c := Vector3.ZERO
		var n := 0
		for bn in ["Hips", "Spine02", "Head", "hips", "chest", "head"]:
			var b := sk.find_bone(bn)
			if b >= 0:
				c += pivot.to_local((sk.global_transform * sk.get_bone_global_pose(b)).origin)
				n += 1
		c /= maxf(1.0, float(n))
		cur.position.x -= c.x
		cur.position.z -= c.z

func _center_y() -> float:
	var c := 0.0
	var n := 0
	for bn in ["hips", "chest", "Hips", "Spine02"]:
		var b := sk.find_bone(bn)
		if b >= 0:
			c += pivot.to_local((sk.global_transform * sk.get_bone_global_pose(b)).origin).y
			n += 1
	return c / maxf(1.0, float(n))

func _rot_m(bone: String, axis_model: Vector3, deg: float) -> void:
	var aw := (pivot.global_transform.basis * axis_model).normalized()
	var ask := (sk.global_transform.basis.orthonormalized().inverse() * aw).normalized()
	_rot_g(bone, ask, deg)

## Kẹp hướng thân / đầu (hệ model: +Z = hướng mặt, +X = bên trái nhân vật = phía XA camera ở hướng nghiêng):
## yaw mỗi xương (Hips→Spine*→neck→Head) trong [yaw_min, yaw_max], đầu cúi tối đa pitch_max. Bỏ qua khi thân đã nằm.
const CLAMP_BONES := ["Hips", "Spine02", "Spine01", "Spine", "neck", "Head"]
func _fwd_model(b: int) -> Vector3:
	var rel := sk.get_bone_global_pose(b).basis.orthonormalized() * sk.get_bone_global_rest(b).basis.orthonormalized().inverse()
	var fw := sk.global_transform.basis.orthonormalized() * (rel * Vector3(0, 0, 1))
	return (cur.global_transform.basis.orthonormalized().inverse() * fw).normalized()

func _upright() -> float:
	var h := sk.find_bone("Hips")
	var hd := sk.find_bone("Head")
	if h < 0 or hd < 0:
		return 1.0
	var d := (sk.global_transform * sk.get_bone_global_pose(hd)).origin - (sk.global_transform * sk.get_bone_global_pose(h)).origin
	return d.normalized().y

func _face_clamp(c: Dictionary) -> void:
	if _upright() < float(c.get("min_upright", 0.6)):
		return
	var lo := deg_to_rad(float(c.get("yaw_min", -35.0)))
	var hi := deg_to_rad(float(c.get("yaw_max", 15.0)))
	var pmax := deg_to_rad(float(c.get("pitch_max", 25.0)))
	var up_sk := (sk.global_transform.basis.orthonormalized().inverse() * (cur.global_transform.basis.orthonormalized() * Vector3.UP)).normalized()
	for bn in CLAMP_BONES:
		var b := sk.find_bone(bn)
		if b < 0:
			continue
		var f := _fwd_model(b)
		if Vector2(f.x, f.z).length() > 0.2:
			var yaw := atan2(f.x, f.z)
			var cy := clampf(yaw, lo, hi)
			if absf(cy - yaw) > 0.002:
				_rot_g(bn, up_sk, rad_to_deg(cy - yaw))
		if bn in ["neck", "Head"]:
			f = _fwd_model(b)
			var pitch := asin(clampf(-f.y, -1.0, 1.0))
			if pitch > pmax:
				var ax_m := Vector3(f.z, 0, -f.x).normalized()
				var ax_sk := (sk.global_transform.basis.orthonormalized().inverse() * (cur.global_transform.basis.orthonormalized() * ax_m)).normalized()
				_rot_g(bn, ax_sk, -rad_to_deg(pitch - pmax))

func _rot_g(bone: String, axis: Vector3, deg: float) -> void:
	var b := sk.find_bone(bone)
	if b < 0:
		return
	var gp := sk.get_bone_global_pose(b)
	var ng := Transform3D(Basis(axis, deg_to_rad(deg)) * gp.basis, gp.origin)
	var par := sk.get_bone_parent(b)
	var local := sk.get_bone_global_pose(par).affine_inverse() * ng if par >= 0 else ng
	sk.set_bone_pose_rotation(b, local.basis.get_rotation_quaternion())

# ---------------------------------------------------------------- ngựa (boss cưỡi)
var _horse_glb := ""
func _load_mount(path := "") -> void:
	var m: Dictionary = job.mount
	if path == "":
		path = str(m.glb)
	if not horse.is_empty():
		horse.node.queue_free()
	_horse_glb = path
	var ps: PackedScene = load(path)
	var n: Node3D = ps.instantiate()
	pivot.add_child(n)
	n.scale = Vector3.ONE * float(m.get("scale", 1.0))
	_materials(n, float(m.get("outline", job.get("outline", 0.03))))
	horse = {"node": n, "ap": n.find_children("*", "AnimationPlayer", true, false)[0], "sk": n.find_children("*", "Skeleton3D", true, false)[0]}
	var hap: AnimationPlayer = horse.ap
	for extra in m.get("extra", []):
		var en: Node = (load(str(extra)) as PackedScene).instantiate()
		var eap: AnimationPlayer = en.find_children("*", "AnimationPlayer", true, false)[0]
		var lib: AnimationLibrary = hap.get_animation_library("")
		for a in eap.get_animation_list():
			var an: Animation = eap.get_animation(a).duplicate()
			# đường dẫn track theo cây node của glb phụ → đổi sang skeleton của ngựa
			var skp := str(hap.get_node(hap.root_node).get_path_to(horse.sk))
			for t in an.get_track_count():
				var tp := str(an.track_get_path(t))
				var bone := tp.get_slice(":", 1)
				an.track_set_path(t, NodePath(skp + ":" + bone))
			lib.add_animation("x_" + a, an)
		en.free()
	var hb: Skeleton3D = horse.sk
	var names := []
	for b in hb.get_bone_count():
		names.append(hb.get_bone_name(b))
	meta["horse_bones"] = names

var _hp0 := Vector3.ZERO
func _horse_inplace(first: bool, on: bool) -> void:
	var hn: Node3D = horse.node
	var hsk: Skeleton3D = horse.sk
	var hl := float(job.mount.get("lift", 0.0))
	hn.position = Vector3(0, hl, 0)
	var p := pivot.to_local((hsk.global_transform * hsk.get_bone_global_pose(hsk.find_bone("hips"))).origin)
	p = (p + pivot.to_local((hsk.global_transform * hsk.get_bone_global_pose(hsk.find_bone("chest"))).origin)) * 0.5
	if first:
		_hp0 = p
	var q := p if on else _hp0
	hn.position = Vector3(-q.x, hl, -q.z)

func _seat_rider() -> void:
	var m: Dictionary = job.mount
	var hsk: Skeleton3D = horse.sk
	var sb: Array = m.get("saddle_mix", ["hips", "chest", 0.5])
	var ga := (hsk.global_transform * hsk.get_bone_global_pose(hsk.find_bone(str(sb[0])))).origin
	var gb := (hsk.global_transform * hsk.get_bone_global_pose(hsk.find_bone(str(sb[1])))).origin
	var off: Array = m.get("saddle_off", [0, 0, 0])
	var saddle := ga.lerp(gb, float(sb[2])) + pivot.global_transform.basis * Vector3(float(off[0]), float(off[1]), float(off[2]))
	cur.position = Vector3.ZERO
	var hip := (sk.global_transform * sk.get_bone_global_pose(sk.find_bone("Hips"))).origin
	cur.global_position += saddle - hip

# ---------------------------------------------------------------- vũ khí: thẻ phẳng gắn xương tay, xoay quanh trục cán để hướng camera
func _make_weapon() -> void:
	var w: Dictionary = job.weapon
	var tex: Texture2D = load(str(w.tex))
	var tw := float(tex.get_width())
	var th := float(tex.get_height())
	var L := float(w.get("len", 0.9)) * char_h
	wsize = Vector2(L * tw / th * float(w.get("wscale", 1.0)), L)
	var g: Array = w.get("grip", [tw / 2, th * 0.7])
	wgrip_off = Vector2((float(g[0]) - tw / 2.0) / tw * wsize.x, (th / 2.0 - float(g[1])) / th * wsize.y)
	var q := QuadMesh.new()
	q.size = wsize
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	mat.alpha_scissor_threshold = 0.4
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.albedo_texture = tex
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	q.material = mat
	wcard = MeshInstance3D.new()
	wcard.mesh = q
	vp.add_child(wcard)

func _place_weapon(r: Dictionary) -> void:
	if wcard == null:
		return
	var w: Dictionary = job.weapon
	wcard.visible = not (str(r.row) in w.get("hide_rows", []))
	var hb := sk.find_bone(str(w.get("bone", "RightHand")))
	var hx := sk.global_transform * sk.get_bone_global_pose(hb)
	var elbow := (sk.global_transform * sk.get_bone_global_pose(sk.get_bone_parent(hb))).origin
	var palm := hx.origin + (hx.origin - elbow) * float(w.get("palm", 0.3))
	var basis := hx.basis.orthonormalized()
	if d_local == Vector3.ZERO:
		var want: Array = w.get("want", [0, 1, 0.25])
		d_local = basis.inverse() * (pivot.global_transform.basis * Vector3(float(want[0]), float(want[1]), float(want[2])).normalized())
	var y := (basis * d_local).normalized()
	var aim := str(w.get("aim", {}).get(str(r.row), "hand"))
	var face_w := (pivot.global_transform.basis * Vector3(0, 0, 1)).normalized()
	var arm_a := (hx.origin - elbow).normalized()
	if aim == "level":  # đâm thương: cán nằm ngang hướng về phía trước theo cẳng tay
		var hz := Vector3(arm_a.x, 0, arm_a.z) + face_w * 0.8
		y = (hz if hz.length() > 0.05 else face_w).normalized()
	elif aim == "arm":  # chém: lưỡi nối dài đường vai → tay
		var sh := (sk.global_transform * sk.get_bone_global_pose(sk.get_bone_parent(sk.get_bone_parent(hb)))).origin
		y = (hx.origin - sh).normalized()
	elif aim == "perp_up":  # cung / gậy: vuông góc cẳng tay, gần thẳng đứng nhất
		var u := Vector3.UP - arm_a * Vector3.UP.dot(arm_a)
		y = (u if u.length() > 0.05 else Vector3.UP).normalized()
	var damp := float(w.get("damp", {}).get(str(r.row), 1.0)) if aim == "hand" else 1.0
	if damp < 1.0:
		var rest_dir := (pivot.global_transform.basis * Vector3(0, 1, 0.25)).normalized()
		y = rest_dir.slerp(y, damp).normalized()
	var to_cam := cam.global_transform.basis.z
	var z := (to_cam - y * to_cam.dot(y))
	if z.length() < 0.01:
		z = cam.global_transform.basis.x
	z = z.normalized()
	# thân đã nằm (chết): vũ khí rơi nằm ngang trên đất
	if _upright() < 0.6 and absf(y.y) < 0.98:
		y = Vector3(y.x, 0.0, y.z).normalized()
		z = (to_cam - y * to_cam.dot(y)).normalized()
	var x := y.cross(z).normalized()
	var origin := palm - x * wgrip_off.x - y * wgrip_off.y
	# không cho phần nào của vũ khí chui xuống dưới mặt đất (y thế giới < 0.02)
	var hx2 := wsize.x * 0.5
	var hy2 := wsize.y * 0.5
	var lowest := INF
	for cx in [-1.0, 1.0]:
		for cy in [-1.0, 1.0]:
			lowest = minf(lowest, (origin + x * cx * hx2 + y * cy * hy2).y)
	if lowest < 0.02:
		origin.y += 0.02 - lowest
	wcard.global_transform = Transform3D(Basis(x, y, z), origin)

func _facing() -> Dictionary:
	var o := {}
	var hd := sk.find_bone("Head")
	var hp := sk.find_bone("Hips")
	if hd < 0 or hp < 0:
		return o
	var to_cam := cam.global_transform.basis.z
	var tc := Vector2(to_cam.x, to_cam.z).normalized()
	var fh := cur.global_transform.basis.orthonormalized() * _fwd_model(hd)
	var fb := cur.global_transform.basis.orthonormalized() * _fwd_model(hp)
	var want := Basis(Vector3.UP, deg_to_rad(cur_dir_deg)) * Vector3(0, 0, 1)
	var hh := Vector2(fh.x, fh.z)
	var hb := Vector2(fb.x, fb.z)
	o["head_cam"] = snappedf(rad_to_deg(hh.normalized().angle_to(tc)) if hh.length() > 0.05 else 0.0, 0.1)
	o["head_cam"] = absf(o["head_cam"])
	o["head_up"] = snappedf(fh.y, 0.01)
	o["hips_dev"] = snappedf(absf(rad_to_deg(hb.normalized().angle_to(Vector2(want.x, want.z)))) if hb.length() > 0.05 else 0.0, 0.1)
	o["upright"] = snappedf(_upright(), 0.01)
	return o

func _bones() -> Dictionary:
	var o := _facing()
	for b in ["Hips", "Head", "head_end", "Spine02", "RightHand", "LeftHand", "LeftFoot", "RightFoot"]:
		var bi := sk.find_bone(b)
		if bi < 0:
			continue
		var p := (sk.global_transform * sk.get_bone_global_pose(bi)).origin
		var s := cam.unproject_position(p)
		o[b] = [snappedf(s.x, 0.01), snappedf(s.y, 0.01), snappedf((cam.global_transform.affine_inverse() * p).z, 0.0001)]
	return o
