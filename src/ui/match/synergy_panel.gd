class_name SynergyPanel
extends VBoxContainer
## Pasek synergii drużyny gracza: postęp nazwanych grup (np. „Sukuby 4/6”) z progami,
## a pod nim pozostałe aktywne synergie.

const FONT := preload("res://assets/fonts/jersey_10.ttf")
const ACTIVE_COLOR := Color("f6cf5e")
const TEXT_COLOR := Color("fdebbd")
const IDLE_COLOR := Color("7b7f92")
const PIP_BACK := Color("2a2d3c")
const TITLE_SIZE := 32

## Rozmiar opisów progów.
@export var text_size := 16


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
		var tiers: Array[SynergyDefinition] = []
		tiers.assign(groups[group_name])
		_add_group(group_name, tiers, units)
	var active := SynergySystem.find_active(units, others)
	if not active.is_empty():
		_add_label(self, BattleText.describe_synergies(active), text_size, TEXT_COLOR)


## Grupa to osobny węzeł nazwany jak ona, np. „Lodowi”.
func _add_group(group_name: String, tiers: Array[SynergyDefinition], units: Array[BattleUnit]) -> void:
	var box := VBoxContainer.new()
	box.name = group_name
	box.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(box)
	var goal := 0
	for tier in tiers:
		goal = maxi(goal, tier.required_count)
	var count := mini(SynergySystem.count_members(units, tiers[0]), goal)
	var active := SynergySystem.find_active(units, tiers).map(
		func(synergy: ActiveSynergy) -> SynergyDefinition: return synergy.definition
	)
	var title := _add_label(
		box, "%s %d/%d" % [group_name, count, goal], TITLE_SIZE,
		IDLE_COLOR if active.is_empty() else ACTIVE_COLOR
	)
	title.name = "Title"
	title.add_theme_font_override(&"font", FONT)
	_add_pips(box, count, goal, tiers[0].group_color)
	# Grupa bez żadnej karty zostaje jako sam pasek, żeby zmieściły się pozostałe.
	if count == 0:
		return
	for tier in tiers:
		var label := _add_label(box, CardText.describe_tier(tier), text_size, TEXT_COLOR if tier in active else IDLE_COLOR)
		label.name = "Tier%d" % tier.required_count


func _add_pips(box: VBoxContainer, count: int, goal: int, color: Color) -> void:
	var pips := HBoxContainer.new()
	pips.mouse_filter = MOUSE_FILTER_IGNORE
	pips.add_theme_constant_override(&"separation", 4)
	box.add_child(pips)
	for i in goal:
		var pip := ColorRect.new()
		pip.custom_minimum_size = Vector2(0, 12)
		pip.size_flags_horizontal = SIZE_EXPAND_FILL
		pip.mouse_filter = MOUSE_FILTER_IGNORE
		pip.color = color if i < count else PIP_BACK
		pips.add_child(pip)


func _add_label(parent: Node, text: String, font_size: int, color: Color) -> Label:
	var label := Label.new()
	label.text = text
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_font_size_override(&"font_size", font_size)
	label.add_theme_color_override(&"font_color", color)
	parent.add_child(label)
	return label
