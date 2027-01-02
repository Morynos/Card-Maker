class_name DeckSelection
extends RefCounted
## Talia budowana przed meczem: dowolne kopie kart, razem dokładnie [constant Duel.DECK_SIZE].

signal changed

var _counts: Dictionary[UnitDefinition, int] = {}


func get_count(card: UnitDefinition) -> int:
	return _counts.get(card, 0)


func size() -> int:
	var total := 0
	for card in _counts:
		total += _counts[card]
	return total


func is_full() -> bool:
	return size() >= Duel.DECK_SIZE


func can_start() -> bool:
	return size() == Duel.DECK_SIZE


## Dokłada jedną kopię. Zwraca false, gdy talia jest już pełna.
func add(card: UnitDefinition) -> bool:
	if is_full():
		return false
	_counts[card] = get_count(card) + 1
	changed.emit()
	return true


## Zdejmuje jedną kopię. Zwraca false, gdy karty nie ma w talii.
func remove(card: UnitDefinition) -> bool:
	if get_count(card) == 0:
		return false
	_counts[card] -= 1
	if _counts[card] == 0:
		_counts.erase(card)
	changed.emit()
	return true


func clear() -> void:
	_counts.clear()
	changed.emit()


## Zastępuje talię pełną talią z podanych kart, po równo kopii każdej.
func fill_evenly(cards: Array[UnitDefinition]) -> void:
	_counts.clear()
	for i in Duel.DECK_SIZE:
		var card := cards[i % cards.size()]
		_counts[card] = get_count(card) + 1
	changed.emit()


## Dokłada losowe kopie podanych kart do pełnej talii; wybrane wcześniej zostają.
func fill_randomly(cards: Array[UnitDefinition], rng := RandomNumberGenerator.new()) -> void:
	while not is_full():
		var card := cards[rng.randi_range(0, cards.size() - 1)]
		_counts[card] = get_count(card) + 1
	changed.emit()


## Wszystkie karty talii, z powtórkami.
func get_cards() -> Array[UnitDefinition]:
	var cards: Array[UnitDefinition] = []
	for card in _counts:
		for i in _counts[card]:
			cards.append(card)
	return cards


## Po jednej jednostce na kartę, do podglądu synergii, które ta talia może złożyć.
func get_preview_units() -> Array[BattleUnit]:
	var units: Array[BattleUnit] = []
	for card in _counts:
		units.append(BattleUnit.new(units.size(), card, BattleUnit.Team.PLAYER, Vector2i.ZERO))
	return units
