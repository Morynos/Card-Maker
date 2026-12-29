class_name BattleTestFactory
extends RefCounted
## Szybkie tworzenie definicji na potrzeby testów, niezależnie od balansu w .tres.


static func unit(overrides: Dictionary = {}) -> UnitDefinition:
	var definition := UnitDefinition.new()
	definition.hp = 100
	definition.atk = 10
	definition.attack_speed = 1.0
	definition.range = 1
	definition.mana = 0
	for property: String in overrides:
		definition.set(property, overrides[property])
	return definition


static func default_synergies() -> Array[SynergyDefinition]:
	return [
		load("res://data/synergies/race_bond.tres"),
		load("res://data/synergies/trait_bond.tres"),
	]
