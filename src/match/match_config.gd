class_name MatchConfig
extends Resource
## Dane meczu: talia startowa, synergie i zasady losowania przeciwnika.

@export var starting_deck: Array[UnitDefinition] = []
@export var synergies: Array[SynergyDefinition] = []

@export_group("Przeciwnik")
@export var enemy_pool: Array[UnitDefinition] = []
@export_range(1, 6) var enemy_count_min: int = 3
@export_range(1, 6) var enemy_count_max: int = 5
