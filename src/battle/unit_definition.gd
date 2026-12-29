class_name UnitDefinition
extends Resource
## Niezmienna definicja karty/jednostki. Stan walki trzyma [BattleUnit].

enum Shape { CIRCLE, SQUARE, TRIANGLE, DIAMOND }

@export var id: StringName
@export var display_name: String
@export var race: StringName
## Cecha (trait). Samo "trait" jest słowem zastrzeżonym w GDScript.
@export var trait_id: StringName

@export_group("Statystyki")
@export_range(1, 9999) var hp: int = 100
@export_range(0, 999) var atk: int = 10
## Liczba ataków na sekundę.
@export_range(0.1, 10.0, 0.05) var attack_speed: float = 1.0
## Zasięg w polach (metryka Manhattan, bez skosów).
@export_range(1, 9) var range: int = 1
## Mana potrzebna do użycia umiejętności; 0 = brak umiejętności.
@export_range(0, 999) var mana: int = 50

@export_group("Placeholder")
@export var shape: Shape = Shape.CIRCLE
@export var color: Color = Color.WHITE
