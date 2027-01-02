extends GutTest
## Zasady meczu trzech rund: talie po 30 kart, dobór 8, punkty i los kart między rundami.

const PLAYER := BattleUnit.Team.PLAYER
const ENEMY := BattleUnit.Team.ENEMY
const Outcome := BattleResult.Outcome
const Phase := Duel.Phase
const CATALOG := preload("res://data/cards/all_cards.tres")
const SERVANTS := preload("res://data/cards/servants.tres")
const ENEMY_DUEL := preload("res://data/match/test_duel.tres")
const BRAWLER := preload("res://data/units/succubi/succubus_brawler.tres")

var _strong := BattleTestFactory.unit({"id": &"strong", "hp": 5000, "atk": 5000})
var _weak := BattleTestFactory.unit({"id": &"weak", "hp": 1, "atk": 0})


func _fill(definitions: Array, size := 30) -> Array[UnitDefinition]:
	var deck: Array[UnitDefinition] = []
	for i in size:
		deck.append(definitions[i % definitions.size()])
	return deck


func _create(player_deck: Array[UnitDefinition], enemy_deck: Array[UnitDefinition], owner: PlayerState = null) -> Duel:
	var config := DuelConfig.new()
	config.player_deck = player_deck
	config.enemy_deck = enemy_deck
	config.synergies = CATALOG.get_synergies()
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	return Duel.new(config, rng, owner)


## Sługusy bez szans: giną od pierwszego ciosu.
func _get_frail_servants() -> Array:
	return SERVANTS.cards.map(func(card: UnitDefinition) -> UnitDefinition:
		var frail: UnitDefinition = card.duplicate()
		frail.hp = 1
		frail.atk = 0
		frail.defense = 0
		return frail
	)


## Wystawia [param count] różnych kart z ręki, pomijając te, które już leżą na planszy.
func _deploy_unique(duel: Duel, count: int) -> void:
	var ids: Dictionary[StringName, bool] = {}
	for cell in duel.player.board:
		ids[duel.player.board[cell].definition.id] = true
	for card in duel.player.hand.duplicate():
		if ids.size() < count and not ids.has(card.definition.id):
			ids[card.definition.id] = true
			assert_true(duel.deploy(card, duel.suggest_cell(card.definition)))
	assert_eq(duel.player.board.size(), count, "ręka ma dość różnych kart")


func _play(duel: Duel, count := 6) -> void:
	while duel.player.board.size() < count:
		assert_true(duel.deploy(duel.player.hand[0], duel.suggest_cell(duel.player.hand[0].definition)))
	duel.start_battle().run_to_end()


func _count_cards(side: DuelSide) -> int:
	return side.deck.size() + side.hand.size() + side.board.size() + side.discard.size()


func test_match_needs_exactly_thirty_cards_on_both_sides() -> void:
	for sizes: Array in [[29, 30], [31, 30], [30, 29], [0, 30]]:
		var duel := _create(_fill([_strong], sizes[0]), _fill([_weak], sizes[1]))
		assert_false(duel.start(), str(sizes))
		assert_eq(duel.phase, Phase.IDLE)
	assert_true(_create(_fill([_strong]), _fill([_weak])).start())


func test_enemy_deck_is_thirty_brawlers() -> void:
	assert_eq(ENEMY_DUEL.enemy_deck.size(), 30)
	for card in ENEMY_DUEL.enemy_deck:
		assert_eq(card, BRAWLER)


func test_both_sides_draw_exactly_eight_every_round() -> void:
	var duel := _create(_fill([_strong]), _fill([_weak]))
	duel.start()
	for round_number in range(1, 4):
		assert_eq(duel.round_number, round_number)
		for side: DuelSide in [duel.player, duel.enemy]:
			assert_eq(side.deck.size(), 30 - 8 * round_number)
			assert_eq(side.hand.size(), 8 * round_number - 6 * (round_number - 1), "8 nowych i to, co zostało na ręce")
			assert_eq(_count_cards(side), 30, "żadna karta nie ginie")
		_play(duel)
		duel.next_round()


func test_deployment_limits_and_taking_a_card_back() -> void:
	var duel := _create(_fill([_strong]), _fill([_weak]))
	duel.start()
	assert_false(duel.can_start_battle(), "pusta plansza nie walczy")
	var card := duel.player.hand[0]
	assert_false(duel.deploy(card, Vector2i(3, 0)), "połowa wroga")
	assert_true(duel.deploy(card, Vector2i(2, 0)))
	assert_false(duel.deploy(duel.player.hand[0], Vector2i(2, 0)), "zajęte pole")
	assert_true(duel.return_to_hand(card))
	assert_eq([duel.player.hand.size(), duel.player.board.size()], [8, 0])
	for i in 6:
		assert_true(duel.deploy(duel.player.hand[0], duel.suggest_cell(_strong)))
	assert_false(duel.deploy(duel.player.hand[0], Vector2i(0, 3)), "najwyżej 6 kart")


func test_suggested_cells_put_shooters_behind_fighters() -> void:
	var duel := _create(_fill([_strong]), _fill([_weak]))
	duel.start()
	assert_eq(duel.suggest_cell(_strong), Vector2i(2, 0))
	assert_eq(duel.suggest_cell(BattleTestFactory.unit({"range": 3})), Vector2i(0, 0))


func test_used_cards_go_to_the_discard_pile_and_the_rest_stays_in_hand() -> void:
	var duel := _create(_fill([_strong]), _fill([_weak]))
	duel.start()
	var kept := duel.player.hand.slice(6)
	_play(duel)
	assert_eq(duel.player.hand, kept)
	assert_eq([duel.player.discard.size(), duel.player.board.size()], [6, 0], "także ocalałe")
	assert_eq(duel.player.pending_bonus, 0)


func test_winning_rounds_gives_points_and_the_match() -> void:
	var duel := _create(_fill([_strong]), _fill([_weak]))
	duel.start()
	assert_false(duel.next_round(), "najpierw walka")
	for i in 3:
		_play(duel)
		assert_eq(duel.get_score(PLAYER), i + 1)
		assert_eq(duel.phase, Phase.FINISHED if i == 2 else Phase.ROUND_END)
		assert_eq(duel.next_round(), i < 2)
	assert_eq(duel.round_number, 3, "czwartej rundy nie ma")
	assert_eq(duel.outcomes, [Outcome.PLAYER_WIN, Outcome.PLAYER_WIN, Outcome.PLAYER_WIN] as Array[BattleResult.Outcome])
	assert_eq([duel.get_score(PLAYER), duel.get_score(ENEMY), duel.get_outcome()], [3, 0, Outcome.PLAYER_WIN])


func test_losing_and_mixed_results() -> void:
	var duel := _create(_fill([_weak]), _fill([_strong]))
	duel.start()
	for i in 3:
		_play(duel)
		duel.next_round()
	assert_eq([duel.get_score(PLAYER), duel.get_score(ENEMY), duel.get_outcome()], [0, 3, Outcome.ENEMY_WIN])
	for case: Array in [
		[[Outcome.PLAYER_WIN, Outcome.ENEMY_WIN, Outcome.PLAYER_WIN], Outcome.PLAYER_WIN],
		[[Outcome.PLAYER_WIN, Outcome.ENEMY_WIN, Outcome.DRAW], Outcome.DRAW],
		[[Outcome.DRAW, Outcome.ENEMY_WIN, Outcome.DRAW], Outcome.ENEMY_WIN],
	]:
		duel.outcomes.assign(case[0])
		assert_eq(duel.get_outcome(), case[1])


func test_only_a_won_match_gives_a_reward_and_the_home_deck_is_untouched() -> void:
	for case: Array in [[_strong, _weak, true], [_weak, _strong, false]]:
		var player := PlayerState.new(load("res://data/alchemy/default_alchemy.tres"), _fill([_weak], 3))
		var duel := _create(_fill([case[0]]), _fill([case[1]]), player)
		duel.start()
		for i in 3:
			assert_true(duel.reward.is_empty(), "łup dopiero po trzeciej rundzie")
			_play(duel)
			duel.next_round()
		assert_eq(not duel.reward.is_empty(), case[2])
		assert_eq(player.deck.size(), 3)


func test_rematch_starts_from_a_clean_match() -> void:
	var duel := _create(_fill(_get_frail_servants()), _fill([_strong]))
	duel.start()
	_deploy_unique(duel, 4)
	_play(duel, 4)
	duel.next_round()
	assert_true(duel.start())
	assert_eq([duel.round_number, duel.outcomes.size(), duel.player.hand.size(), duel.player.deck.size()], [1, 0, 8, 22])
	assert_eq([duel.player.board.size(), duel.player.discard.size(), duel.player.bonus_drawn], [0, 0, 0])
	for card in duel.player.hand:
		assert_false(card.is_spectral)


func test_two_servants_draw_one_extra_card_for_each_fallen() -> void:
	var duel := _create(_fill(_get_frail_servants()), _fill([_strong]))
	duel.start()
	_deploy_unique(duel, 3)
	_play(duel, 3)
	assert_eq(duel.player.pending_bonus, 3)
	assert_eq(duel.player.discard.size(), 3, "bez progu (4) polegli odchodzą")
	duel.next_round()
	assert_eq(duel.player.bonus_drawn, 3)
	assert_eq([duel.player.hand.size(), duel.player.deck.size()], [5 + 8 + 3, 22 - 11])
	assert_eq(duel.enemy.bonus_drawn, 0)


func test_survivors_and_a_single_servant_give_no_extra_cards() -> void:
	var lonely := _create(_fill(_get_frail_servants()), _fill([_strong]))
	lonely.start()
	_play(lonely, 1)
	assert_eq(lonely.player.pending_bonus, 0, "jeden Sługus to za mało")
	var winning := _create(_fill(SERVANTS.cards), _fill([_weak]))
	winning.start()
	_deploy_unique(winning, 3)
	_play(winning, 3)
	assert_eq(winning.player.pending_bonus, 0, "nikt nie zginął")


func test_extra_cards_stop_at_the_end_of_the_deck() -> void:
	var side := DuelSide.new(PLAYER, _fill([_weak], 10))
	side.pending_bonus = 6
	side.draw_round(RandomNumberGenerator.new())
	assert_eq([side.hand.size(), side.bonus_drawn, side.deck.size()], [10, 2, 0])


func test_four_servants_stay_and_the_fallen_come_back_as_ghosts() -> void:
	var duel := _create(_fill(_get_frail_servants()), _fill([_strong]))
	duel.start()
	_deploy_unique(duel, 4)
	var board := duel.player.board.duplicate()
	_play(duel, 4)
	assert_eq(duel.player.board, board, "zostają na swoich polach")
	assert_true(duel.player.discard.is_empty())
	duel.next_round()
	for cell in board:
		assert_true(board[cell].is_spectral)
	assert_eq(duel.player.bonus_drawn, 4, "widma liczą się też do dobierania")
	assert_true(duel.can_start_battle(), "są od razu gotowe do walki")
	var simulation := duel.start_battle()
	assert_eq(simulation.get_team(PLAYER).size(), 4)
	for unit in simulation.get_team(PLAYER):
		assert_true(unit.is_spectral)
		assert_eq(unit.hp, unit.max_hp, "z pełnym HP")
	simulation.run_to_end()
	assert_eq(duel.player.pending_bonus, 4, "polegli drugi raz znowu dają karty")
	duel.next_round()
	assert_eq(duel.player.board.size(), 4)
	assert_eq(_count_cards(duel.player), 30)


func test_surviving_servants_stay_without_becoming_ghosts() -> void:
	var duel := _create(_fill(SERVANTS.cards), _fill([_weak]))
	duel.start()
	_deploy_unique(duel, 4)
	_play(duel, 4)
	assert_eq(duel.player.board.size(), 4)
	for cell in duel.player.board:
		assert_false(duel.player.board[cell].is_spectral)


func test_fallen_majordomus_counts_as_six_and_comes_back_every_round() -> void:
	var duel := _create(_fill(_get_frail_servants()), _fill([_strong]))
	# Szóstka różnych kart musi być w pierwszej ręce.
	duel.start()
	while duel.player.hand.map(func(c: CardInstance) -> StringName: return c.definition.id).reduce(
		func(ids: Dictionary, id: StringName) -> Dictionary:
			ids[id] = true
			return ids
	, {}).size() < 6:
		duel.start()
	_deploy_unique(duel, 6)
	for round_number in range(1, 4):
		var simulation := duel.start_battle()
		assert_true(simulation.has_pending_fusion(), "runda %d" % round_number)
		simulation.run_to_end()
		assert_eq(duel.outcomes.back(), Outcome.ENEMY_WIN)
		assert_eq(duel.player.board.size(), 6)
		if round_number < 3:
			assert_eq(duel.player.pending_bonus, 6)
			duel.next_round()
	assert_eq(duel.phase, Phase.FINISHED)
	assert_eq(duel.player.deck.size(), 0, "8 + 14 + reszta talii")
	assert_eq(_count_cards(duel.player), 30)


func test_six_succubi_beat_the_brawlers_and_capture_one() -> void:
	var duel := _create(_fill(load("res://data/cards/succubi.tres").cards), ENEMY_DUEL.enemy_deck)
	for i in 500:
		duel.start()
		var ids: Dictionary[StringName, bool] = {}
		for card in duel.player.hand:
			ids[card.definition.id] = true
		if ids.size() == 6:
			break
	_deploy_unique(duel, 6)
	var simulation := duel.start_battle()
	watch_signals(simulation)
	simulation.run_to_end()
	assert_signal_emit_count(simulation, "unit_captured", 1)
	assert_eq(duel.outcomes, [Outcome.PLAYER_WIN] as Array[BattleResult.Outcome])
	assert_eq(_count_cards(duel.player), 30, "przejęty wróg nie trafia do talii gracza")
	assert_eq(_count_cards(duel.enemy), 30)
