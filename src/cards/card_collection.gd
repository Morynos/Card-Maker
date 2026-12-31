class_name CardCollection
extends Resource
## Zestaw kart pokazywany razem w kolekcji, np. cała rasa z progami jej synergii.

@export var title: String
@export var cards: Array[UnitDefinition] = []
## Progi synergii zestawu, od najniższego.
@export var synergies: Array[SynergyDefinition] = []
