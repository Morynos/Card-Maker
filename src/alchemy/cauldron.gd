class_name Cauldron
extends RefCounted
## Zawartość kotła: slot na Papier i sloty na składniki. Pusty slot to null.

var paper: AlchemyItem
var slots: Array[AlchemyItem] = []


func _init() -> void:
	clear()


func clear() -> void:
	paper = null
	slots.clear()
	slots.resize(AlchemyConfig.MAX_INGREDIENTS)


func get_ingredients() -> Array[AlchemyItem]:
	return slots.filter(func(item: AlchemyItem) -> bool: return item != null)


func is_ready() -> bool:
	return paper != null and AlchemyConfig.is_valid_count(get_ingredients().size())
