extends Node
## Chạy thử headless không cần server: `Godot --headless --path client -- --smoke`
## Bơm message giả theo PROTOCOL.md, mở mọi cửa sổ, bắn mọi loại hiệu ứng rồi thoát. In "SMOKE OK" nếu xong.

var main = null


func _emit(d: Dictionary) -> void:
	Net.message.emit(str(d.get("t", "")), d)


func _wait(sec: float) -> void:
	await get_tree().create_timer(sec).timeout


func run(m) -> void:
	main = m
	print("SMOKE start")
	_emit({"t": "welcome", "id": 1, "defs": FakeData.defs(), "map": FakeData.map(), "maps": FakeData.maps()})
	await _wait(0.1)
	for cls in ["chien"]:
		_emit(FakeData.me(cls))
	for i in 6:
		_emit(FakeData.snap(i * 0.1))
		await _wait(0.1)
	var w = G.world
	assert(w != null, "world not created")
	# hiệu ứng
	for sk in ["c_basic", "c_1", "c_2", "c_3", "c_4", "m_basic", "m_1", "m_2", "m_3", "m_4", "k_basic", "k_2", "k_4", "mon_atk", "boss_slam"]:
		_emit({"t": "fx", "k": "skill", "src": 1 if sk.begins_with("c") else (104 if sk.begins_with("boss") else 2), "skill": sk, "x": 1500, "y": 1450, "tid": 101})
	_emit({"t": "fx", "k": "dmg", "id": 101, "v": 123, "crit": true, "heal": false})
	_emit({"t": "fx", "k": "dmg", "id": 1, "v": 40, "crit": false, "heal": false})
	_emit({"t": "fx", "k": "dmg", "id": 1, "v": 60, "crit": false, "heal": true})
	_emit({"t": "fx", "k": "miss", "id": 101})
	_emit({"t": "fx", "k": "lvup", "id": 1})
	# thanh kỹ năng + auto battle (docs/AUTO_BATTLE.md)
	var h2 = G.hud
	assert(h2.skill_bar.slot_skills().size() == 4, "skill bar slots")
	h2.skill_bar.press_slot(0)
	_emit({"t": "cast_res", "req": 1, "skill": "c_1", "ok": false, "reason": "mp", "msg": "Không đủ nội lực", "ms": 0})
	_emit({"t": "cast_res", "req": 2, "skill": "c_1", "ok": true, "cd": 5000, "mp": 10})
	h2.auto.set_enabled(true)
	await _wait(0.5)
	print("SMOKE auto status=%s target=%d" % [h2.auto.status, w.target_id])
	h2.auto.set_enabled(false)
	_emit({"t": "toast", "msg": "Thử thông báo", "kind": "good"})
	_emit({"t": "loot", "items": [["quang_sat", 2]], "gold": 15})
	_emit({"t": "chat", "ch": "world", "from": "A", "text": "Xin chào [b]"})
	_emit({"t": "chat", "ch": "guild", "from": "B", "text": "Bang ơi"})
	_emit({"t": "market", "listings": [{"id": 1, "seller": "X", "item": {"item": "dao_sat", "qty": 1, "plus": 2}, "price": 500}],
		"mine": [{"id": 2, "seller": "TuongQuan", "item": {"item": "quang_sat", "qty": 5, "plus": 0}, "price": 50}]})
	_emit({"t": "guild_info", "name": "Đào Viên", "leader": "TuongQuan", "lv": 2, "exp": 1500, "exp_next": 3000, "notice": "Kết nghĩa!",
		"members": [{"name": "TuongQuan", "rank": "leader", "contrib": 100, "online": true, "lv": 6}, {"name": "B", "rank": "member", "contrib": 5, "online": false, "lv": 3}],
		"applicants": ["C"]})
	_emit({"t": "guild_list", "list": [{"name": "Đào Viên", "lv": 2, "members": 2, "leader": "TuongQuan"}]})
	# kỹ năng + chạm
	w.cast("c_basic")
	w.cast("c_2")
	w.cast("c_3")
	w._tap(Vector2(1450, 1410))
	w._tap(Vector2(1620, 1320))
	w._tap(Vector2(2500, 2000))
	w.go_to_npc("tap_hoa")
	await _wait(0.4)
	# mọi cửa sổ
	var hud = G.hud
	for p in ["inventory", "skills", "quests", "chat", "market", "guild", "channels", "worldmap"]:
		hud.open_panel(p)
		await _wait(0.15)
	for n in G.npcs():
		_emit({"t": "npc_open", "npc": n.id})
		await _wait(0.15)
		var cp = hud.current_panel
		if cp and cp.get("tabs"):
			for i in cp.tabs.get_tab_count():
				cp.tabs.current_tab = i
				await _wait(0.05)
	# forge enhance chọn món +6 trong túi (dùng stone_high)
	_emit({"t": "npc_open", "npc": "tho_ren"})
	await _wait(0.1)
	var fp = hud.current_panel
	fp.tabs.current_tab = 1
	var ft = fp.tabs.get_child(1)
	ft.sel = 2
	ft.refresh()
	assert(ft.info.text.contains("Đá Cường Hóa Cao"), "stone_high not used")
	hud.open_panel("inventory")
	var ip = hud.current_panel
	ip._select("bag", 5)
	assert(ip.detail.text.contains("30%"), "heal_pct not shown")
	ip._select("equip", "weapon")
	# guild khi không có bang
	var me2 := FakeData.me("chien")
	me2["guild"] = null
	me2["dead"] = true
	me2["riding"] = true
	_emit(me2)
	hud.open_panel("guild")
	await _wait(0.2)
	hud.close_panel()
	# sang bản đồ khác qua cổng
	var m2 := FakeData.map()
	m2["id"] = "rung_dong"
	m2["name"] = "Rừng Đông"
	m2["safe"] = [0, 0, 0, 0]
	_emit({"t": "map_change", "map": m2, "x": 230, "y": 1200, "ch": 1})
	_emit(FakeData.snap(0.0))
	await _wait(0.8)
	assert(G.map_id() == "rung_dong" and w.npc_views.is_empty(), "map_change not applied")
	# lớp khác
	_emit(FakeData.me("muu"))
	await _wait(0.2)
	print("SMOKE OK")
	get_tree().quit(0)
