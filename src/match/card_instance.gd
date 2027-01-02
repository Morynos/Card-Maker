class_name CardInstance
extends RefCounted
## Konkretny egzemplarz karty w talii. Celowo nie przechowuje HP: każda walka
## tworzy świeżą [BattleUnit], więc ocalała karta zawsze wraca z pełnym HP.

var definition: UnitDefinition
## Poległa w tym meczu i wróciła na planszę dzięki synergii; zostaje w grze do końca meczu.
var is_spectral := false


func _init(p_definition: UnitDefinition) -> void:
	definition = p_definition
