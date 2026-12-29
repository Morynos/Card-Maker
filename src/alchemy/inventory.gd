class_name Inventory
extends RefCounted
## Zapas Papieru i składników.

var _counts: Dictionary[AlchemyItem, int] = {}


## Zlicza powtórzenia, np. [Kość, Jad, Kość] → {Kość: 2, Jad: 1}.
static func tally(items: Array[AlchemyItem]) -> Dictionary[AlchemyItem, int]:
	var counts: Dictionary[AlchemyItem, int] = {}
	for item in items:
		counts[item] = counts.get(item, 0) + 1
	return counts


func get_count(item: AlchemyItem) -> int:
	return _counts.get(item, 0)


func add(items: Dictionary[AlchemyItem, int]) -> void:
	for item in items:
		_counts[item] = get_count(item) + items[item]


func has_all(items: Dictionary[AlchemyItem, int]) -> bool:
	for item in items:
		if get_count(item) < items[item]:
			return false
	return true


## Zabiera wszystko albo, gdy czegoś brakuje, nic i zwraca false.
func remove(items: Dictionary[AlchemyItem, int]) -> bool:
	if not has_all(items):
		return false
	for item in items:
		_counts[item] -= items[item]
	return true
