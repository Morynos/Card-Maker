extends GutTest

const Phase := CardMatch.Phase
const CONFIG := preload("res://data/match/default_match.tres")
const CELLS: Array[Vector2i] = [
	Vector2i(0, 0), Vector2i(1, 0), Vector2i(2, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(2, 1)
]


func _create_match(p_config: MatchConfig = CONFIG) -> CardMatch:
	var rng := RandomNumberGenerator.new()
	rng.seed = 1234
	var card_match := CardMatch.new(p_config, rng)
	card_match.start_round()
	return card_match


## Talia [param deck_size] jednakowych kart przeciwko jednemu wrogowi.
func _create_config(card: Dictionary, enemy: Dictionary, deck_size := 12) -> MatchConfig:
	var config := MatchConfig.new()
	var definition := BattleTestFactory.unit(card)
	for i in deck_size:
		config.starting_deck.append(definition)
	config.enemy_pool = [BattleTestFactory.unit(enemy)]
	config.enemy_count_min = 1
	config.enemy_count_max = 1
	return config


func _deploy(card_match: CardMatch, count: int) -> Array[CardInstance]:
	var deployed: Array[CardInstance] = []
	for i in count:
		deployed.append(card_match.hand[0])
		card_match.deploy(card_match.hand[0], CELLS[i])
	return deployed


func test_starting_deck_has_12_cards_of_4_prototypes() -> void:
	var counts: Dictionary[StringName, int] = {}
	for definition in CONFIG.starting_deck:
		counts[definition.id] = counts.get(definition.id, 0) + 1
	assert_eq(CONFIG.starting_deck.size(), 12)
	assert_eq(counts.size(), 4)


func test_round_starts_with_8_unique_cards_from_deck() -> void:
	var card_match := _create_match()
	assert_eq(card_match.phase, Phase.SETUP)
	assert_eq(card_match.hand.size(), 8)
	assert_eq(card_match.deck.size(), 4)
	for card in card_match.hand:
		assert_eq(card_match.hand.count(card), 1)
		assert_false(card_match.deck.has(card))


func test_draw_is_random() -> void:
	var hands: Dictionary[String, bool] = {}
	for i in 10:
		var rng := RandomNumberGenerator.new()
		rng.seed = i
		var card_match := CardMatch.new(CONFIG, rng)
		card_match.start_round()
		hands[str(card_match.hand.map(func(c: CardInstance) -> StringName: return c.definition.id))] = true
	assert_gt(hands.size(), 1)


func test_round_with_less_than_8_cards_draws_all_of_them() -> void:
	var card_match := _create_match(_create_config({}, {}, 5))
	assert_eq(card_match.hand.size(), 5)
	assert_eq(card_match.deck.size(), 0)
	assert_eq(card_match.phase, Phase.SETUP)


func test_round_does_not_start_with_empty_deck() -> void:
	var card_match := _create_match(_create_config({}, {}, 0))
	assert_false(card_match.start_round())
	assert_eq(card_match.phase, Phase.IDLE)


func test_deploy_rules() -> void:
	var card_match := _create_match()
	var card := card_match.hand[0]
	assert_false(card_match.deploy(card, Vector2i(3, 0)), "połowa przeciwnika")
	assert_false(card_match.deploy(card, Vector2i(-1, 0)), "poza siatką")
	assert_true(card_match.deploy(card, Vector2i(0, 0)))
	assert_eq(card_match.hand.size(), 7)
	assert_false(card_match.deploy(card_match.hand[0], Vector2i(0, 0)), "zajęte pole")
	assert_false(card_match.deploy(CardInstance.new(card.definition), Vector2i(1, 1)), "obca karta")


func test_at_most_6_cards_but_deployed_ones_can_still_move() -> void:
	var card_match := _create_match()
	var deployed := _deploy(card_match, 6)
	assert_false(card_match.deploy(card_match.hand[0], Vector2i(0, 3)))
	assert_true(card_match.deploy(deployed[0], Vector2i(0, 3)))
	assert_eq(card_match.board.size(), 6)
	assert_eq(card_match.get_cell(deployed[0]), Vector2i(0, 3))
	assert_false(card_match.board.has(CELLS[0]), "poprzednie pole jest wolne")


func test_deployed_card_can_return_to_hand() -> void:
	var card_match := _create_match()
	var card := _deploy(card_match, 1)[0]
	assert_true(card_match.return_to_hand(card))
	assert_eq(card_match.board.size(), 0)
	assert_eq(card_match.hand.size(), 8)
	assert_false(card_match.return_to_hand(card), "karta jest już na ręce")


func test_synergy_preview_follows_board() -> void:
	var config := _create_config({"race": &"beast"}, {})
	config.synergies = BattleTestFactory.default_synergies()
	var card_match := _create_match(config)
	_deploy(card_match, 1)
	assert_eq(card_match.get_active_synergies().size(), 0)
	var second := card_match.hand[0]
	card_match.deploy(second, Vector2i(2, 3))
	var active := card_match.get_active_synergies()
	assert_eq(active.size(), 1)
	assert_eq(active[0].key, &"beast")
	card_match.return_to_hand(second)
	assert_eq(card_match.get_active_synergies().size(), 0)


func test_battle_needs_at_least_one_card() -> void:
	var card_match := _create_match()
	assert_false(card_match.can_start_battle())
	assert_null(card_match.start_battle())
	_deploy(card_match, 1)
	assert_true(card_match.can_start_battle())


func test_unplayed_cards_return_to_deck_when_battle_starts() -> void:
	var card_match := _create_match()
	var deployed := _deploy(card_match, 3)
	var unplayed := card_match.hand.duplicate()
	var simulation := card_match.start_battle()
	assert_eq(card_match.phase, Phase.BATTLE)
	assert_eq(card_match.hand.size(), 0)
	assert_eq(card_match.deck.size(), 9)
	for card: CardInstance in unplayed:
		assert_true(card_match.deck.has(card))
	for card in deployed:
		assert_false(card_match.deck.has(card))
	var enemies := simulation.get_team(BattleUnit.Team.ENEMY).size()
	assert_between(enemies, CONFIG.enemy_count_min, CONFIG.enemy_count_max)
	assert_false(card_match.deploy(card_match.deck._cards[0], Vector2i(0, 0)), "walka trwa")


func test_destroyed_cards_leave_the_deck_for_good() -> void:
	var card_match := _create_match(_create_config({"hp": 1, "atk": 0}, {"hp": 9999}))
	var deployed := _deploy(card_match, 6)
	card_match.start_battle().run_to_end()
	assert_eq(card_match.phase, Phase.RESULTS)
	assert_eq(card_match.outcome, BattleResult.Outcome.ENEMY_WIN)
	assert_eq(card_match.destroyed.size(), 6)
	assert_eq(card_match.survivors.size(), 0)
	assert_eq(card_match.deck.size(), 6)
	card_match.start_round()
	assert_eq(card_match.hand.size(), 6, "druga runda z niepełną ręką")
	for card in deployed:
		assert_false(card_match.hand.has(card))


func test_wounded_survivor_returns_with_full_hp() -> void:
	# Jedyna karta w talii, więc na pewno wróci na rękę w kolejnej rundzie.
	var card_match := _create_match(_create_config({"hp": 100, "atk": 50}, {"hp": 100}, 1))
	var card := _deploy(card_match, 1)[0]
	var simulation := card_match.start_battle()
	simulation.run_to_end()
	assert_lt(simulation.units[0].hp, 100, "karta została ranna")
	assert_eq(card_match.survivors, [card] as Array[CardInstance])
	assert_true(card_match.deck.has(card))
	card_match.start_round()
	card_match.deploy(card, Vector2i(0, 0))
	assert_eq(card_match.start_battle().units[0].hp, 100)


func test_mixed_result_splits_cards_correctly() -> void:
	var card_match := _create_match()
	var deployed := _deploy(card_match, 6)
	card_match.start_battle().run_to_end()
	assert_eq(card_match.survivors.size() + card_match.destroyed.size(), 6)
	for card in deployed:
		assert_ne(card_match.survivors.has(card), card_match.destroyed.has(card))
		assert_eq(card_match.deck.has(card), card_match.survivors.has(card))
	assert_eq(card_match.deck.size(), 6 + card_match.survivors.size())


func test_losing_every_card_blocks_next_round_until_reset() -> void:
	var card_match := _create_match(_create_config({"hp": 1, "atk": 0}, {"hp": 9999}, 4))
	_deploy(card_match, 4)
	card_match.start_battle().run_to_end()
	assert_eq(card_match.deck.size(), 0)
	assert_false(card_match.start_round())
	card_match.reset_deck()
	assert_eq(card_match.phase, Phase.SETUP)
	assert_eq(card_match.hand.size() + card_match.deck.size(), 4)
