class_name CardDeck
extends RefCounted
## Zbiór kart do losowego dociągu.

var _cards: Array[CardInstance] = []


static func from_definitions(definitions: Array[UnitDefinition]) -> CardDeck:
	var deck := CardDeck.new()
	for definition in definitions:
		deck._cards.append(CardInstance.new(definition))
	return deck


func size() -> int:
	return _cards.size()


func has(card: CardInstance) -> bool:
	return _cards.has(card)


func add(cards: Array[CardInstance]) -> void:
	_cards.append_array(cards)


## Wyjmuje losowe karty; gdy w talii jest ich mniej, zwraca wszystkie.
func draw(count: int, rng: RandomNumberGenerator) -> Array[CardInstance]:
	var drawn: Array[CardInstance] = []
	while drawn.size() < count and not _cards.is_empty():
		drawn.append(_cards.pop_at(rng.randi_range(0, _cards.size() - 1)))
	return drawn
