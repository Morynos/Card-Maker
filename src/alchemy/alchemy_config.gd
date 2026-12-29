class_name AlchemyConfig
extends Resource
## Dane alchemii: zasoby, receptury, karty zastępcze i wielkość łupów.

const MIN_INGREDIENTS := 2
const MAX_INGREDIENTS := 4

@export var paper: AlchemyItem
@export var ingredients: Array[AlchemyItem] = []
@export var recipes: Array[AlchemyRecipe] = []
## Karta zastępcza dla każdej dozwolonej liczby składników.
@export var homunculi: Dictionary[int, UnitDefinition] = {}

@export_group("Wyprawa")
@export var expedition_ingredients_min: int = 4
@export var expedition_ingredients_max: int = 5
@export var expedition_paper_min: int = 1
@export var expedition_paper_max: int = 2

@export_group("Nagroda za wygraną")
@export var victory_ingredients_min: int = 3
@export var victory_ingredients_max: int = 4
@export var victory_paper: int = 1


static func is_valid_count(ingredient_count: int) -> bool:
	return ingredient_count >= MIN_INGREDIENTS and ingredient_count <= MAX_INGREDIENTS


## Zwraca null, gdy kombinacja nie jest żadną recepturą.
func find_recipe(p_ingredients: Array[AlchemyItem]) -> AlchemyRecipe:
	for recipe in recipes:
		if recipe.matches(p_ingredients):
			return recipe
	return null
