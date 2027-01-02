class_name CardCatalog
extends Resource
## Wszystkie karty dostępne w grze, podzielone na zestawy. Jedno źródło dla kolekcji
## przy stole i wyboru drużyny.

@export var collections: Array[CardCollection] = []


func get_cards() -> Array[UnitDefinition]:
	var cards: Array[UnitDefinition] = []
	for collection in collections:
		cards.append_array(collection.cards)
	return cards


func get_synergies() -> Array[SynergyDefinition]:
	var synergies: Array[SynergyDefinition] = []
	for collection in collections:
		synergies.append_array(collection.synergies)
	return synergies


## Karty, które liczą się do synergii zestawu, także te z innych zestawów
## (Mroźny Sukub należy do Sukubów i do Lodowych).
func get_members(collection: CardCollection) -> Array[UnitDefinition]:
	return get_cards().filter(func(card: UnitDefinition) -> bool: return collection.counts(card))


## Zestawy, do których synergii liczy się karta.
func get_collections_of(card: UnitDefinition) -> Array[CardCollection]:
	return collections.filter(func(c: CardCollection) -> bool: return c.counts(card))
