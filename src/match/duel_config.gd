class_name DuelConfig
extends Resource
## Dane meczu trzyrundowego: talie obu stron i synergie.

## Talia gracza; ekran wyboru podmienia ją na zbudowaną przez gracza.
@export var player_deck: Array[UnitDefinition] = []
@export var enemy_deck: Array[UnitDefinition] = []
@export var synergies: Array[SynergyDefinition] = []
