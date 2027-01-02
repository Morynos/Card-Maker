class_name SynergyDefinition
extends Resource
## Bonus dla grupy jednostek dzielących tę samą rasę, cechę lub klasę. Domyślnie dotyczy każdej
## takiej grupy i wzmacnia jej członków; [member only_key] i [member target] to zmieniają.

enum Source { RACE, TRAIT, CLASS }
enum Stat { HP, ATK, DEF }
enum Target {
	## Jednostki z grupy.
	MEMBERS,
	ENEMIES,
	## Cała drużyna, także jednostki spoza grupy.
	TEAM,
}
enum Effect {
	## Zmienia [member stat] o [member bonus].
	STAT,
	## Pierwszy zaatakowany przeciwnik przechodzi na stronę grupy do końca walki.
	CAPTURE_FIRST_ATTACKED,
	## Zamraża wszystkich przeciwników na początku walki na [member duration] sekund.
	FREEZE_ENEMIES,
	## Za każdego poległego z grupy gracz dobiera dodatkową kartę w następnej rundzie meczu.
	DRAW_FOR_FALLEN,
	## Grupa zostaje na planszy do końca meczu, a polegli wracają w następnej rundzie jako widma.
	KEEP_FALLEN,
	## Cała grupa łączy się na początku walki w [member fusion_unit].
	FUSE,
}

@export var display_name: String
@export var source: Source = Source.RACE
## Jedyna rasa, cecha lub klasa, której dotyczy synergia; pusta = każda.
@export var only_key: StringName
## Wspólna nazwa progów tej samej grupy, np. "Sukuby". Synergie z nazwą pokazują postęp (4/6).
## Wyższy próg grupy zastępuje niższy, jeśli zmieniają tę samą statystykę tych samych jednostek.
@export var group_name: String
@export var group_color: Color = Color("ff6fc4")
@export_range(2, 6) var required_count: int = 2
## Liczy różne karty, a nie kopie tej samej.
@export var unique_only: bool = false
@export var effect: Effect = Effect.STAT
@export var target: Target = Target.MEMBERS
@export var stat: Stat = Stat.HP
## Ułamek wartości bazowej, np. 0.25 = +25%. Przy [constant Effect.FUSE] premia do sumy statystyk.
@export var bonus: float = 0.25
## Czas działania w sekundach; używa go [constant Effect.FREEZE_ENEMIES].
@export var duration: float = 0.0
@export var fusion_unit: UnitDefinition


## Czy ten próg działa zamiast progu [param other] tej samej grupy.
func replaces(other: SynergyDefinition) -> bool:
	return (
		group_name != ""
		and group_name == other.group_name
		and required_count > other.required_count
		and effect == Effect.STAT
		and other.effect == Effect.STAT
		and target == other.target
		and stat == other.stat
	)


## Grupy, do których należy karta. Ogólne synergie ras patrzą na pole [member UnitDefinition.race],
## a synergie konkretnej rasy także na [member UnitDefinition.races].
func get_keys(definition: UnitDefinition) -> Array[StringName]:
	var keys: Array[StringName] = []
	if source == Source.TRAIT:
		keys.append(definition.trait_id)
	elif source == Source.CLASS:
		keys.assign(definition.get_unit_classes())
	elif only_key == &"":
		keys.append(definition.race)
	else:
		keys.assign(definition.get_races())
	return keys.filter(func(key: StringName) -> bool: return key != &"" and only_key in [&"", key])
