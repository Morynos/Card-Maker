class_name SynergyDefinition
extends Resource
## Bonus dla każdej grupy jednostek dzielących tę samą rasę lub cechę.

enum Source { RACE, TRAIT }
enum Stat { HP, ATK }

@export var display_name: String
@export var source: Source = Source.RACE
@export_range(2, 6) var required_count: int = 2
@export var stat: Stat = Stat.HP
## Ułamek wartości bazowej, np. 0.25 = +25%.
@export var bonus: float = 0.25


func get_key(definition: UnitDefinition) -> StringName:
	return definition.race if source == Source.RACE else definition.trait_id
