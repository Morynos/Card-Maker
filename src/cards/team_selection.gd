class_name TeamSelection
extends RefCounted
## Drużyna wybierana przed walką testową: od [constant MIN_CARDS] do [constant MAX_CARDS] różnych kart.

signal changed

const MIN_CARDS := 1
const MAX_CARDS := BattleSimulation.MAX_UNITS_PER_TEAM

var cards: Array[UnitDefinition] = []


func has(card: UnitDefinition) -> bool:
	return cards.has(card)


func is_full() -> bool:
	return cards.size() >= MAX_CARDS


func can_start() -> bool:
	return cards.size() >= MIN_CARDS and cards.size() <= MAX_CARDS


## Dodaje kartę albo ją usuwa. Zwraca false, gdy drużyna jest już pełna.
func toggle(card: UnitDefinition) -> bool:
	if has(card):
		cards.erase(card)
	elif is_full():
		return false
	else:
		cards.append(card)
	changed.emit()
	return true


## Zastępuje drużynę; powtórki i karty ponad limit odpadają.
func set_cards(new_cards: Array[UnitDefinition]) -> void:
	cards.clear()
	for card in new_cards:
		if not has(card) and not is_full():
			cards.append(card)
	changed.emit()


func clear() -> void:
	set_cards([])


## Jednostki do podglądu synergii; nie biorą udziału w walce.
func get_preview_units() -> Array[BattleUnit]:
	var units: Array[BattleUnit] = []
	for card in cards:
		units.append(BattleUnit.new(units.size(), card, BattleUnit.Team.PLAYER, Vector2i.ZERO))
	return units
