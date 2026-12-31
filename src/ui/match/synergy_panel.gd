class_name SynergyPanel
extends VBoxContainer
## Pasek synergii drużyny gracza: postęp nazwanych grup (np. „Sukuby 4/6”) z progami,
## a pod nim pozostałe aktywne synergie.

const FONT := preload("res://assets/fonts/jersey_10.ttf")
const ACTIVE_COLOR := Color("f6cf5e")
const TEXT_COLOR := Color("fdebbd")
const IDLE_COLOR := Color("7b7f92")
const PIP_COLOR := Color("ff6fc4")
const PIP_BACK := Color("2a2d3c")
const TITLE_SIZE := 32
const TEXT_SIZE := 16


func show_team(units: Array[BattleUnit], synergies: Array[SynergyDefinition]) -> void:
	for child in get_children():
		remove_child(child)
		child.queue_free()
	var groups: Dictionary[String, Array] = {}
	var others: Array[SynergyDefinition] = []
	for synergy in synergies:
		if synergy.group_name.is_empty():
			others.append(synergy)
		else:
			groups.get_or_add(synergy.group_name, []).append(synergy)
	for group_name in groups:
		_add_group(group_name, groups[group_name], units)
	var active := SynergySystem.find_active(units, others)
	if not active.is_empty():
		_add_label(BattleText.describe_synergies(active), TEXT_SIZE, TEXT_COLOR)


func _add_group(group_name: String, tiers: Array, units: Array[BattleUnit]) -> void:
	var goal := 0
	for tier: SynergyDefinition in tiers:
		goal = maxi(goal, tier.required_count)
	var count := mini(SynergySystem.count_members(units, tiers[0]), goal)
	var is_active := tiers.any(func(t: SynergyDefinition) -> bool: return count >= t.required_count)
	var title := _add_label("%s %d/%d" % [group_name, count, goal], TITLE_SIZE, ACTIVE_COLOR if is_active else IDLE_COLOR)
	title.name = "Title"
	title.add_theme_font_override(&"font", FONT)

	var pips := HBoxContainer.new()
	pips.add_theme_constant_override(&"separation", 4)
	add_child(pips)
	for i in goal:
		var pip := ColorRect.new()
		pip.custom_minimum_size = Vector2(0, 12)
		pip.size_flags_horizontal = SIZE_EXPAND_FILL
		pip.color = PIP_COLOR if i < count else PIP_BACK
		pips.add_child(pip)

	for tier: SynergyDefinition in tiers:
		_add_label(CardText.describe_tier(tier), TEXT_SIZE, TEXT_COLOR if count >= tier.required_count else IDLE_COLOR)


func _add_label(text: String, font_size: int, color: Color) -> Label:
	var label := Label.new()
	label.text = text
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_font_size_override(&"font_size", font_size)
	label.add_theme_color_override(&"font_color", color)
	add_child(label)
	return label
