extends "res://scripts/ui/base_panel.gd"
## Hội thoại NPC: lời thoại + các tab dịch vụ (nhiệm vụ, cửa hàng, rèn, kho, chợ, bang hội, thú cưỡi).

const ShopTab := preload("res://scripts/ui/shop_tab.gd")
const ForgeTab := preload("res://scripts/ui/forge_tab.gd")
const StorageTab := preload("res://scripts/ui/storage_tab.gd")
const MarketTab := preload("res://scripts/ui/market_tab.gd")
const GuildTab := preload("res://scripts/ui/guild_tab.gd")
const QuestTab := preload("res://scripts/ui/quest_tab.gd")
const TravelTab := preload("res://scripts/ui/travel_tab.gd")

var npc_id := ""
var tabs: TabContainer


func build() -> void:
	var n := G.npc_def(npc_id)
	set_title("%s%s" % [str(n.get("name", npc_id)), ("  ‹%s›" % n.get("title")) if str(n.get("title", "")) != "" else ""])
	var say := str(n.get("say", n.get("line", n.get("desc", "Chào khách quan, có việc gì cần ta giúp?"))))
	body.add_child(UI.paper("[b]%s:[/b] %s" % [str(n.get("name", "")), say]))
	tabs = TabContainer.new()
	tabs.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(tabs)
	var services = n.get("services", [])
	if not (services is Array):
		services = []
	var shops = G.defs.get("shops", {})
	var has_quests := G.available_quests(npc_id).size() > 0 or G.turnin_quests(npc_id, false).size() > 0
	if "quest" in services or has_quests:
		_add(QuestTab.new(npc_id), "Nhiệm vụ")
	if ("shop" in services or "mount" in services) and shops is Dictionary and shops.has(npc_id):
		_add(ShopTab.new(npc_id, "buy"), "Mua thú cưỡi" if "mount" in services else "Mua")
	if "shop" in services:
		_add(ShopTab.new(npc_id, "sell"), "Bán")
	if "forge" in services:
		_add(ForgeTab.new("craft"), "Chế đồ")
		_add(ForgeTab.new("merge"), "Hợp thành")
		_add(ForgeTab.new("refine"), "Nâng phẩm")
		_add(ForgeTab.new("socket"), "Khảm")
		_add(ForgeTab.new("enhance"), "Cường hóa")
	if "storage" in services:
		_add(StorageTab.new(), "Kho đồ")
	if "market" in services:
		_add(MarketTab.new(), "Chợ")
	if "guild" in services:
		_add(GuildTab.new(), "Bang hội")
	if "travel" in services:
		_add(TravelTab.new(), "Trạm dịch")
	if tabs.get_tab_count() == 0:
		_add(UI.label("…", 18), "Trò chuyện")
	G.me_changed.connect(refresh)
	G.market_changed.connect(refresh)
	G.guild_changed.connect(refresh)


func _add(c: Control, t: String) -> void:
	c.name = t
	tabs.add_child(c)


func refresh() -> void:
	if not is_inside_tree():
		return
	for c in tabs.get_children():
		if c.has_method("refresh"):
			c.refresh()
