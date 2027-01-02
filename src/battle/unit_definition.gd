class_name UnitDefinition
extends Resource
## Niezmienna definicja karty/jednostki. Stan walki trzyma [BattleUnit].

enum Shape { CIRCLE, SQUARE, TRIANGLE, DIAMOND }
enum Rarity { COMMON, RARE, EPIC, LEGENDARY }

@export var id: StringName
@export var display_name: String
@export var race: StringName
## Cecha (trait). Samo "trait" jest słowem zastrzeżonym w GDScript.
@export var trait_id: StringName

@export_group("Karta")
@export var rarity: Rarity = Rarity.COMMON
## Rasy karty, np. ["Sukub", "Lodowy"]. Starsze karty mają tylko [member race];
## obie wersje czyta się przez [method get_races].
@export var races: Array[String] = []
## Klasy karty, np. ["Sługus", "Mag"]. Starsze karty mają tylko [member unit_class];
## obie wersje czyta się przez [method get_unit_classes].
@export var unit_classes: Array[String] = []
@export var unit_class: String = ""
## 144×132 px, czyli okienko w assets/cards/card_front.png.
@export var portrait: Texture2D

@export_group("Statystyki")
@export_range(1, 9999) var hp: int = 100
@export_range(0, 999) var atk: int = 10
## Odejmowana od każdego otrzymanego trafienia (zostaje co najmniej 1 obrażenie).
@export_range(0, 999) var defense: int = 0
## Liczba ataków na sekundę.
@export_range(0.1, 10.0, 0.05) var attack_speed: float = 1.0
## Zasięg w polach (metryka Manhattan, bez skosów).
@export_range(1, 9) var range: int = 1
## Mana potrzebna do użycia umiejętności; 0 = brak umiejętności.
@export_range(0, 999) var mana: int = 50
## Część obrażeń ciosu, którą dostają też wrogowie na polach obok celu; 0 = tylko cel.
@export_range(0.0, 1.0, 0.05) var splash: float = 0.0

@export_group("Model na planszy")
## Scena z [AnimatedSprite2D] i klipami idle, walk, attack; bez niej walczy kolorowy kształt.
@export var battle_model: PackedScene
## Wysokość modelu w pikselach planszy, od stóp do czubka głowy.
@export var model_height: float = 72.0
## Pocisk lecący do celu, narysowany w prawo. Karta bez pocisku atakuje wypadem.
@export var projectile: Texture2D
@export var projectile_color: Color = Color.WHITE

@export_group("Placeholder")
@export var shape: Shape = Shape.CIRCLE
@export var color: Color = Color.WHITE


func get_races() -> Array[StringName]:
	var result: Array[StringName] = []
	for entry in races:
		result.append(StringName(entry))
	if result.is_empty() and race != &"":
		result.append(race)
	return result


func get_unit_classes() -> Array[StringName]:
	var result: Array[StringName] = []
	for entry in unit_classes:
		result.append(StringName(entry))
	if result.is_empty() and unit_class != "":
		result.append(StringName(unit_class))
	return result
