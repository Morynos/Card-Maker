class_name SynergyDefinition
extends Resource
## Bonus dla grupy jednostek dzielących tę samą rasę lub cechę. Domyślnie dotyczy każdej
## takiej grupy i wzmacnia jej członków; [member only_key] i [member target] to zmieniają.

enum Source { RACE, TRAIT }
enum Stat { HP, ATK, DEF }
enum Target { MEMBERS, ENEMIES }
enum Effect {
	## Zmienia [member stat] o [member bonus].
	STAT,
	## Pierwszy zaatakowany przeciwnik przechodzi na stronę grupy do końca walki.
	CAPTURE_FIRST_ATTACKED,
}

@export var display_name: String
@export var source: Source = Source.RACE
## Jedyna rasa lub cecha, której dotyczy synergia; pusta = każda.
@export var only_key: StringName
## Wspólna nazwa progów tej samej grupy, np. "Sukuby". Synergie z nazwą pokazują postęp (4/6).
@export var group_name: String
@export_range(2, 6) var required_count: int = 2
## Liczy różne karty, a nie kopie tej samej.
@export var unique_only: bool = false
@export var effect: Effect = Effect.STAT
@export var target: Target = Target.MEMBERS
@export var stat: Stat = Stat.HP
## Ułamek wartości bazowej, np. 0.25 = +25%.
@export var bonus: float = 0.25


## Grupy, do których należy karta. Synergie ogólne patrzą na pole [member UnitDefinition.race],
## a synergie konkretnej rasy także na [member UnitDefinition.races].
func get_keys(definition: UnitDefinition) -> Array[StringName]:
	var keys: Array[StringName] = []
	if source == Source.TRAIT:
		keys.append(definition.trait_id)
	elif only_key == &"":
		keys.append(definition.race)
	else:
		keys.assign(definition.get_races())
	return keys.filter(func(key: StringName) -> bool: return key != &"" and only_key in [&"", key])
