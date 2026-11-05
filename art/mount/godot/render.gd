extends SceneTree
## Render mọi animation của các scene trong manifest ra PNG từng frame (ô 640×512 = 4x ô thú cưỡi 160×128, nền trong suốt).
## Chạy: godot --path . --rendering-driver opengl3 --script render.gd -- manifest_<code>.json [out_dir]
## Kết quả: <out_dir>/<scene>/<anim>_<frame>.png

func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var manifest_path := "res://" + args[0]
	var out_dir := args[1] if args.size() > 1 else "res://frames"
	var data = JSON.parse_string(FileAccess.get_file_as_string(manifest_path))
	var vp := SubViewport.new()
	vp.size = Vector2i(640, 512)
	vp.transparent_bg = true
	vp.disable_3d = true
	vp.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_LINEAR
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	for entry in data:
		var scene: PackedScene = load("res://" + entry["scene"])
		var inst := scene.instantiate()
		vp.add_child(inst)
		var player: AnimationPlayer = inst.get_node("AnimationPlayer")
		var dir: String = out_dir + "/" + entry["name"]
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(dir))
		for a in entry["anims"]:
			var aname: String = a["name"]
			var frames := int(a["frames"])
			var fps := float(a["fps"])
			for f in frames:
				player.play(aname)
				player.seek(f / fps, true)
				player.pause()
				await process_frame
				await RenderingServer.frame_post_draw
				var img := vp.get_texture().get_image()
				img.save_png("%s/%s_%d.png" % [dir, aname, f])
			print(entry["name"], " ", aname, " x", frames)
		inst.queue_free()
		await process_frame
	quit()
