extends GutTest
## Sprawdza spięcie Bazy z walką: wspólną talię, nagrody i przełączanie ekranów.

const GAME := preload("res://scenes/game/game.tscn")
const ALCHEMY := preload("res://data/alchemy/default_alchemy.tres")
const HERB := preload("res://data/alchemy/items/herb.tres")
const BONE := preload("res://data/alchemy/items/bone.tres")


func _create_match(card: Dictionary, enemy: Dictionary) -> Dictionary:
	var config := MatchConfig.new()
	config.starting_deck = [BattleTestFactory.unit(card)]
	config.enemy_pool = [BattleTestFactory.unit(enemy)]
	config.enemy_count_min = 1
	config.enemy_count_max = 1
	var player := PlayerState.new(ALCHEMY, config.starting_deck)
	var card_match := CardMatch.new(config, RandomNumberGenerator.new(), player)
	return {"player": player, "match": card_match}


func _fight(card_match: CardMatch) -> void:
	card_match.start_round()
	card_match.deploy(card_match.hand[0], Vector2i(0, 0))
	card_match.start_battle().run_to_end()


func test_victory_grants_reward_and_keeps_survivor_in_player_deck() -> void:
	var setup := _create_match({"hp": 9999, "atk": 500}, {"hp": 1, "atk": 0})
	var player: PlayerState = setup["player"]
	var card_match: CardMatch = setup["match"]
	_fight(card_match)
	assert_eq(card_match.outcome, BattleResult.Outcome.PLAYER_WIN)
	assert_eq(card_match.reward[ALCHEMY.paper], 1)
	for item in card_match.reward:
		assert_eq(player.inventory.get_count(item), card_match.reward[item])
	assert_eq(player.deck.size(), 1)
	card_match.start_round()
	assert_true(card_match.reward.is_empty(), "nowa runda czyści nagrodę")


func test_defeat_gives_nothing_and_destroys_card_in_player_deck() -> void:
	var setup := _create_match({"hp": 1, "atk": 0}, {"hp": 9999, "atk": 500})
	var player: PlayerState = setup["player"]
	var card_match: CardMatch = setup["match"]
	_fight(card_match)
	assert_eq(card_match.outcome, BattleResult.Outcome.ENEMY_WIN)
	assert_true(card_match.reward.is_empty())
	assert_eq(player.inventory.get_count(ALCHEMY.paper), 0)
	assert_eq(player.deck.size(), 0)
	card_match.reset_deck()
	assert_eq(card_match.hand.size(), 1)
	assert_eq(player.deck, card_match.deck, "reset nie odłącza talii gracza")


func test_full_loop_room_hub_match_room() -> void:
	var game: Game = add_child_autofree(GAME.instantiate())
	(game.screen as WorkshopRoom).alchemy_requested.emit()
	var hub: AlchemyHub = game.screen
	assert_true(hub.brew_button.disabled)
	assert_eq(hub.get_node("%DeckLabel").text, "Talia: 18 kart", "12 kart i komplet Sukubów do testów")

	hub.expedition_button.pressed.emit()
	assert_gt(game.player.inventory.get_count(ALCHEMY.paper), 0)
	game.player.inventory.add({ALCHEMY.paper: 1, HERB: 2, BONE: 2})

	hub.backpack_buttons[ALCHEMY.paper].pressed.emit()
	hub.backpack_buttons[HERB].pressed.emit()
	assert_true(hub.brew_button.disabled, "tylko 1 składnik")
	hub.backpack_buttons[BONE].pressed.emit()
	assert_false(hub.brew_button.disabled)
	hub.ingredient_slots[1].pressed.emit()
	assert_true(hub.brew_button.disabled, "kość wyjęta ze slotu")
	hub.backpack_buttons[BONE].pressed.emit()
	hub.brew_button.pressed.emit()
	assert_eq(hub.card_preview.get_child_count(), 1)
	assert_string_contains(hub.message_label.text, "Wilkor")
	assert_eq(hub.get_node("%DeckLabel").text, "Talia: 19 kart")

	assert_eq(hub.recipe_rows.size(), 1)
	var row: RecipeRow = hub.recipe_rows.values()[0]
	assert_false(row.brew_button.disabled)
	row.brew_button.pressed.emit()
	assert_eq(game.player.deck.size(), 20)

	hub.fight_button.pressed.emit()
	var match_screen: MatchScreen = game.screen
	match_screen.set_process(false)
	var card_match := match_screen.card_match
	assert_eq(card_match.hand.size() + game.player.deck.size(), 20, "walka używa talii gracza")
	card_match.deploy(card_match.hand[0], Vector2i(0, 0))
	match_screen.fight_button.pressed.emit()
	while not match_screen.results.visible:
		match_screen._process(0.25)
	assert_true(match_screen.hub_button.visible)
	assert_eq(match_screen.get_node("%RewardLabel").visible, not card_match.reward.is_empty())

	var cards_left := game.player.deck.size()
	assert_eq(cards_left, 20 - card_match.destroyed.size())
	match_screen.hub_button.pressed.emit()
	var room: WorkshopRoom = game.screen
	assert_eq(room.start_at, &"exit", "po walce gracz staje przy drzwiach")
	room.alchemy_requested.emit()
	hub = game.screen
	assert_eq(game.player.deck.size(), cards_left)
	assert_eq(hub.recipe_rows.size(), 1, "receptury przetrwały walkę")
	hub.room_button.pressed.emit()
	assert_eq((game.screen as WorkshopRoom).start_at, &"cauldron")
	await wait_process_frames(2)
	assert_no_new_orphans()


func test_hub_blocks_fight_with_empty_deck() -> void:
	var game: Game = add_child_autofree(GAME.instantiate())
	game.player.deck.reset([])
	game.show_hub()
	assert_true((game.screen as AlchemyHub).fight_button.disabled)
	await wait_process_frames(2)
