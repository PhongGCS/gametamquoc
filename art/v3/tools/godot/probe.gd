extends Node
## In tên clip / độ dài của các GLB truyền vào: godot ... -- res://glb/a.glb res://glb/b.glb
func _ready() -> void:
	for f in OS.get_cmdline_user_args():
		var n: Node = (load(f) as PackedScene).instantiate()
		for ap in n.find_children("*", "AnimationPlayer", true, false):
			for a in ap.get_animation_list():
				print(f, " | ", a, " | ", snappedf(ap.get_animation(a).length, 0.01))
		n.free()
	get_tree().quit()
