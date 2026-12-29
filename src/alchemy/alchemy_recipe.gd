class_name AlchemyRecipe
extends Resource
## Kombinacja składników dająca konkretną kartę. Papier jest wymagany zawsze,
## więc receptura go nie wymienia.

## Kolejność nie ma znaczenia; ten sam składnik może wystąpić kilka razy.
@export var ingredients: Array[AlchemyItem] = []
@export var result: UnitDefinition


func matches(p_ingredients: Array[AlchemyItem]) -> bool:
	return Inventory.tally(ingredients) == Inventory.tally(p_ingredients)
