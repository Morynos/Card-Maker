extends GutTest

const CONFIG := preload("res://data/alchemy/default_alchemy.tres")
const MATCH_CONFIG := preload("res://data/match/default_match.tres")
const PAPER := preload("res://data/alchemy/items/paper.tres")
const HERB := preload("res://data/alchemy/items/herb.tres")
const BONE := preload("res://data/alchemy/items/bone.tres")
const CRYSTAL := preload("res://data/alchemy/items/crystal.tres")
const VENOM := preload("res://data/alchemy/items/venom.tres")

var _player: PlayerState


func before_each() -> void:
	_player = _create_player()


func _create_player(rng_seed := 1234) -> PlayerState:
	var rng := RandomNumberGenerator.new()
	rng.seed = rng_seed
	return PlayerState.new(CONFIG, MATCH_CONFIG.starting_deck, rng)


func _stock(count: int) -> void:
	for item: AlchemyItem in [PAPER, HERB, BONE, CRYSTAL, VENOM]:
		_player.inventory.add({item: count})


## Wkłada Papier i składniki, po czym warzy.
func _brew(ingredients: Array[AlchemyItem]) -> BrewResult:
	_player.put_in_cauldron(PAPER)
	for item in ingredients:
		_player.put_in_cauldron(item)
	return _player.brew()


func _count_all_items(items: Dictionary[AlchemyItem, int]) -> int:
	var total := 0
	for item in items:
		total += items[item]
	return total


func _permutations(items: Array[AlchemyItem]) -> Array[Array]:
	if items.size() <= 1:
		return [items]
	var result: Array[Array] = []
	for i in items.size():
		var rest := items.duplicate()
		rest.remove_at(i)
		for tail in _permutations(rest):
			var permutation: Array[AlchemyItem] = [items[i]]
			permutation.append_array(tail)
			result.append(permutation)
	return result


func test_recipe_data_is_complete_and_unambiguous() -> void:
	assert_between(CONFIG.recipes.size(), 6, 8)
	assert_eq(CONFIG.ingredients.size(), 4)
	var results: Dictionary[UnitDefinition, bool] = {}
	var sizes: Dictionary[int, bool] = {}
	for recipe in CONFIG.recipes:
		var size := recipe.ingredients.size()
		assert_true(AlchemyConfig.is_valid_count(size))
		assert_false(recipe.ingredients.has(PAPER))
		assert_eq(CONFIG.find_recipe(recipe.ingredients), recipe, "receptura jest unikalna")
		results[recipe.result] = true
		sizes[size] = true
	assert_eq(results.size(), CONFIG.recipes.size(), "każda daje inną kartę")
	assert_eq(sizes.size(), 3, "są receptury z 2, 3 i 4 składników")
	for definition in MATCH_CONFIG.starting_deck:
		assert_true(results.has(definition), "prototyp %s ma recepturę" % definition.id)
	assert_between(results.size() - 4, 2, 4)


func test_recipes_ignore_ingredient_order() -> void:
	for recipe in CONFIG.recipes:
		for permutation in _permutations(recipe.ingredients):
			assert_eq(CONFIG.find_recipe(permutation), recipe)


func test_recipes_respect_ingredient_quantities() -> void:
	assert_eq(CONFIG.find_recipe([BONE, CRYSTAL]).result.id, &"clay_golem")
	assert_eq(CONFIG.find_recipe([BONE, CRYSTAL, CRYSTAL]).result.id, &"crossbow_automaton")
	assert_null(CONFIG.find_recipe([BONE, BONE, CRYSTAL]))


func test_brewing_requires_paper() -> void:
	_stock(5)
	_player.put_in_cauldron(HERB)
	_player.put_in_cauldron(BONE)
	assert_false(_player.cauldron.is_ready())
	assert_null(_player.brew())
	assert_eq(_player.deck.size(), 12)
	assert_eq(_player.cauldron.get_ingredients().size(), 2, "składniki zostają w kotle")
	_player.put_in_cauldron(PAPER)
	assert_true(_player.cauldron.is_ready())
	assert_not_null(_player.brew())


func test_brewing_requires_at_least_2_ingredients() -> void:
	_stock(5)
	_player.put_in_cauldron(PAPER)
	assert_null(_player.brew(), "0 składników")
	_player.put_in_cauldron(HERB)
	assert_null(_player.brew(), "1 składnik")
	_player.put_in_cauldron(BONE)
	assert_not_null(_player.brew(), "2 składniki")


func test_cauldron_holds_1_paper_and_at_most_4_ingredients() -> void:
	_stock(9)
	assert_true(_player.put_in_cauldron(PAPER))
	assert_false(_player.put_in_cauldron(PAPER))
	for i in 4:
		assert_true(_player.put_in_cauldron(HERB))
	assert_false(_player.put_in_cauldron(HERB))
	assert_eq(_player.inventory.get_count(PAPER), 8)
	assert_eq(_player.inventory.get_count(HERB), 5)


func test_cauldron_rejects_items_player_does_not_have() -> void:
	assert_false(_player.put_in_cauldron(PAPER))
	assert_false(_player.put_in_cauldron(HERB))
	assert_null(_player.cauldron.paper)
	assert_eq(_player.cauldron.get_ingredients().size(), 0)


func test_items_taken_out_of_cauldron_return_to_inventory() -> void:
	_stock(1)
	_player.put_in_cauldron(PAPER)
	_player.put_in_cauldron(HERB)
	_player.put_in_cauldron(BONE)
	_player.take_ingredient_from_cauldron(0)
	_player.take_ingredient_from_cauldron(0)
	_player.take_paper_from_cauldron()
	_player.take_paper_from_cauldron()
	assert_eq(_player.inventory.get_count(HERB), 1)
	assert_eq(_player.inventory.get_count(PAPER), 1)
	assert_eq(_player.cauldron.slots[1], BONE, "pozostałe sloty się nie przesuwają")
	_player.put_in_cauldron(VENOM)
	assert_eq(_player.cauldron.slots[0], VENOM, "zwolniony slot jest używany ponownie")


func test_brewing_known_combination_adds_card_and_consumes_items() -> void:
	_stock(3)
	var result := _brew([VENOM, CRYSTAL, VENOM])
	assert_eq(result.card.definition.id, &"crystal_spider")
	assert_true(_player.deck.has(result.card))
	assert_eq(_player.deck.size(), 13)
	assert_eq(_player.inventory.get_count(PAPER), 2)
	assert_eq(_player.inventory.get_count(CRYSTAL), 2)
	assert_eq(_player.inventory.get_count(VENOM), 1)
	assert_eq(_player.inventory.get_count(HERB), 3)
	assert_null(_player.cauldron.paper)
	assert_eq(_player.cauldron.get_ingredients().size(), 0)


func test_every_unknown_combination_gives_scaled_homunculus() -> void:
	_stock(9)
	var previous: UnitDefinition
	for count: int in [2, 3, 4]:
		var ingredients: Array[AlchemyItem] = []
		ingredients.resize(count)
		ingredients.fill(HERB)
		var result := _brew(ingredients)
		var definition := result.card.definition
		assert_null(result.recipe)
		assert_eq(definition.display_name, "Homunkulus")
		assert_true(_player.deck.has(result.card))
		if previous:
			assert_gt(definition.hp, previous.hp)
			assert_gt(definition.atk, previous.atk)
		previous = definition
	assert_eq(_player.deck.size(), 15)
	assert_eq(_player.discovered_recipes.size(), 0, "Homunkulus nie jest recepturą")


func test_recipe_is_discovered_once() -> void:
	_stock(9)
	var first := _brew([HERB, BONE])
	assert_true(first.is_new_discovery)
	assert_eq(_player.discovered_recipes, [first.recipe] as Array[AlchemyRecipe])
	var second := _brew([BONE, HERB])
	assert_false(second.is_new_discovery)
	assert_eq(second.recipe, first.recipe)
	assert_ne(second.card, first.card, "każda karta to osobny egzemplarz")
	assert_eq(_player.discovered_recipes.size(), 1)


func test_quick_brew_uses_discovered_recipe() -> void:
	_stock(3)
	var recipe := _brew([BONE, CRYSTAL, CRYSTAL]).recipe
	assert_false(_player.can_quick_brew(recipe), "został 1 kryształ z 2")
	assert_null(_player.quick_brew(recipe))
	assert_eq(_player.inventory.get_count(BONE), 2, "nieudana próba nic nie zużywa")
	assert_eq(_player.inventory.get_count(PAPER), 2)

	_player.inventory.add({CRYSTAL: 1})
	var result := _player.quick_brew(recipe)
	assert_eq(result.card.definition.id, &"crossbow_automaton")
	assert_true(_player.deck.has(result.card))
	assert_eq(_player.deck.size(), 14)
	assert_eq(_player.inventory.get_count(PAPER), 1)
	assert_eq(_player.inventory.get_count(BONE), 1)
	assert_eq(_player.inventory.get_count(CRYSTAL), 0)


func test_quick_brew_requires_paper() -> void:
	_stock(1)
	var recipe := _brew([HERB, BONE]).recipe
	_player.inventory.add({HERB: 5, BONE: 5})
	assert_false(_player.can_quick_brew(recipe))
	_player.inventory.add({PAPER: 1})
	assert_true(_player.can_quick_brew(recipe))


func test_quick_brew_rejects_undiscovered_recipe() -> void:
	_stock(9)
	assert_null(_player.quick_brew(CONFIG.recipes[0]))
	assert_eq(_player.deck.size(), 12)


func test_expedition_and_victory_loot_ranges() -> void:
	var seen: Dictionary[String, bool] = {}
	for i in 60:
		var player := _create_player(i)
		var loot := player.expedition()
		var papers := loot[PAPER]
		var ingredients := _count_all_items(loot) - papers
		assert_between(papers, 1, 2)
		assert_between(ingredients, 4, 5)
		seen["wyprawa: papier %d" % papers] = true
		seen["wyprawa: składniki %d" % ingredients] = true
		for item in loot:
			assert_eq(player.inventory.get_count(item), loot[item])

		var reward := player.grant_victory_reward()
		assert_eq(reward[PAPER], 1)
		assert_between(_count_all_items(reward) - 1, 3, 4)
		assert_eq(player.inventory.get_count(PAPER), papers + 1)
		seen["nagroda: składniki %d" % (_count_all_items(reward) - 1)] = true
	assert_eq(seen.size(), 6, "wypadają obie skrajne wartości każdego zakresu")
