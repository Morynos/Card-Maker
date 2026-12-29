class_name CardInstance
extends RefCounted
## Konkretny egzemplarz karty w talii. Celowo nie przechowuje HP: każda walka
## tworzy świeżą [BattleUnit], więc ocalała karta zawsze wraca z pełnym HP.

var definition: UnitDefinition


func _init(p_definition: UnitDefinition) -> void:
	definition = p_definition
