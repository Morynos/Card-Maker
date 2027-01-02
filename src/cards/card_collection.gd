class_name CardCollection
extends Resource
## Zestaw kart pokazywany razem w kolekcji, np. cała rasa z progami jej synergii.

@export var title: String
@export var cards: Array[UnitDefinition] = []
## Progi synergii zestawu, od najniższego.
@export var synergies: Array[SynergyDefinition] = []


## Czy karta liczy się do synergii tego zestawu.
func counts(card: UnitDefinition) -> bool:
	return synergies.any(func(s: SynergyDefinition) -> bool: return not s.get_keys(card).is_empty())
