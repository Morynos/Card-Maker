class_name CardDeck
extends RefCounted
## Zbiór kart do losowego dociągu.

var _cards: Array[CardInstance] = []


static func from_definitions(definitions: Array[UnitDefinition]) -> CardDeck:
	var deck := CardDeck.new()
	deck.reset(definitions)
	return deck


## Zastępuje całą zawartość nowymi egzemplarzami kart.
func reset(definitions: Array[UnitDefinition]) -> void:
	_cards.clear()
	for definition in definitions:
		_cards.append(CardInstance.new(definition))


func size() -> int:
	return _cards.size()


## Kopia zawartości, np. do podglądu.
func get_cards() -> Array[CardInstance]:
	return _cards.duplicate()


func has(card: CardInstance) -> bool:
	return _cards.has(card)


func add(cards: Array[CardInstance]) -> void:
	_cards.append_array(cards)


## Wyjmuje jeden egzemplarz danej karty albo zwraca null, gdy nie ma go w talii.
func take(definition: UnitDefinition) -> CardInstance:
	for i in _cards.size():
		if _cards[i].definition == definition:
			return _cards.pop_at(i)
	return null


## Wyjmuje losowe karty; gdy w talii jest ich mniej, zwraca wszystkie.
func draw(count: int, rng: RandomNumberGenerator) -> Array[CardInstance]:
	var drawn: Array[CardInstance] = []
	while drawn.size() < count and not _cards.is_empty():
		drawn.append(_cards.pop_at(rng.randi_range(0, _cards.size() - 1)))
	return drawn
