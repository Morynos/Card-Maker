class_name PlayerState
extends RefCounted
## Stan gracza utrzymywany między Bazą a walkami: talia, zasoby, kocioł,
## odkryte receptury i pora dnia.

signal changed

var config: AlchemyConfig
var deck: CardDeck
var inventory := Inventory.new()
var cauldron := Cauldron.new()
var discovered_recipes: Array[AlchemyRecipe] = []
var day_cycle := DayCycle.new()

var _rng: RandomNumberGenerator


func _init(
	p_config: AlchemyConfig,
	starting_deck: Array[UnitDefinition],
	rng := RandomNumberGenerator.new()
) -> void:
	config = p_config
	deck = CardDeck.from_definitions(starting_deck)
	_rng = rng


## Przekłada sztukę z ekwipunku do pierwszego pasującego wolnego slotu kotła.
func put_in_cauldron(item: AlchemyItem) -> bool:
	var is_paper := item == config.paper
	var slot := cauldron.slots.find(null)
	var has_free_slot := cauldron.paper == null if is_paper else slot != -1
	if not has_free_slot or not inventory.remove({item: 1}):
		return false
	if is_paper:
		cauldron.paper = item
	else:
		cauldron.slots[slot] = item
	changed.emit()
	return true


func take_paper_from_cauldron() -> void:
	if cauldron.paper == null:
		return
	inventory.add({cauldron.paper: 1})
	cauldron.paper = null
	changed.emit()


func take_ingredient_from_cauldron(slot: int) -> void:
	if cauldron.slots[slot] == null:
		return
	inventory.add({cauldron.slots[slot]: 1})
	cauldron.slots[slot] = null
	changed.emit()


## Zużywa zawartość kotła. Zwraca null, gdy brakuje Papieru lub składników.
func brew() -> BrewResult:
	if not cauldron.is_ready():
		return null
	var ingredients := cauldron.get_ingredients()
	cauldron.clear()
	var result := BrewResult.new()
	result.recipe = config.find_recipe(ingredients)
	if result.recipe and not discovered_recipes.has(result.recipe):
		discovered_recipes.append(result.recipe)
		result.is_new_discovery = true
	result.card = _add_card(
		result.recipe.result if result.recipe else config.homunculi[ingredients.size()]
	)
	return result


## Pełny koszt receptury razem z Papierem.
func get_cost(recipe: AlchemyRecipe) -> Dictionary[AlchemyItem, int]:
	var cost: Dictionary[AlchemyItem, int] = {config.paper: 1}
	cost.merge(Inventory.tally(recipe.ingredients))
	return cost


func can_quick_brew(recipe: AlchemyRecipe) -> bool:
	return discovered_recipes.has(recipe) and inventory.has_all(get_cost(recipe))


## Warzy odkrytą recepturę prosto z ekwipunku, z pominięciem kotła.
## Zwraca null, gdy receptura jest nieznana albo brakuje zasobów.
func quick_brew(recipe: AlchemyRecipe) -> BrewResult:
	if not can_quick_brew(recipe):
		return null
	inventory.remove(get_cost(recipe))
	var result := BrewResult.new()
	result.recipe = recipe
	result.card = _add_card(recipe.result)
	return result


## Tymczasowe źródło zasobów w MVP. Zwraca zdobyty łup.
func expedition() -> Dictionary[AlchemyItem, int]:
	return _grant_loot(
		_rng.randi_range(config.expedition_paper_min, config.expedition_paper_max),
		_rng.randi_range(config.expedition_ingredients_min, config.expedition_ingredients_max)
	)


func grant_victory_reward() -> Dictionary[AlchemyItem, int]:
	return _grant_loot(
		config.victory_paper,
		_rng.randi_range(config.victory_ingredients_min, config.victory_ingredients_max)
	)


func _grant_loot(paper_count: int, ingredient_count: int) -> Dictionary[AlchemyItem, int]:
	var picked: Array[AlchemyItem] = []
	for i in ingredient_count:
		picked.append(config.ingredients[_rng.randi_range(0, config.ingredients.size() - 1)])
	var loot: Dictionary[AlchemyItem, int] = {config.paper: paper_count}
	loot.merge(Inventory.tally(picked))
	inventory.add(loot)
	changed.emit()
	return loot


func _add_card(definition: UnitDefinition) -> CardInstance:
	var card := CardInstance.new(definition)
	deck.add([card])
	changed.emit()
	return card
