class_name ActiveSynergy
extends RefCounted
## Synergia aktywna dla konkretnej rasy/cechy w jednej drużynie.

var definition: SynergyDefinition
var key: StringName
var count: int


func _init(p_definition: SynergyDefinition, p_key: StringName, p_count: int) -> void:
	definition = p_definition
	key = p_key
	count = p_count
