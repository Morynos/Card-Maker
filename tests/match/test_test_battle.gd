extends GutTest
## Walka testowa Sukubów: talie, wejście z bazy, wyjście modeli z kart i przejęcie wroga.

const GAME := preload("res://scenes/game/game.tscn")
const CONFIG := preload("res://data/match/succubus_test_match.tres")
const SUCCUBI := preload("res://data/cards/succubi.tres")
const CATALOG := preload("res://data/cards/all_cards.tres")
const SCREEN := preload("res://scenes/match/match_screen.tscn")
const BRAWLER := preload("res://data/units/succubi/succubus_brawler.tres")
const PLAYER := BattleUnit.Team.PLAYER
const ENEMY := BattleUnit.Team.ENEMY
const Stage := MatchScreen.Stage


func _create_match() -> CardMatch:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	return CardMatch.new(CONFIG, rng)


func _deploy_succubi(card_match: CardMatch) -> void:
	for i in 6:
		assert_true(card_match.deploy(card_match.hand[0], Vector2i(2 - i / 4, i % 4)))


func _open_screen() -> MatchScreen:
	var screen: MatchScreen = SCREEN.instantiate()
	screen.config = CONFIG
	add_child_autofree(screen)
	screen.set_process(false)  # Czas etapów płynie tylko wtedy, gdy każe test.
	_deploy_succubi(screen.card_match)
	return screen


func _get_ids(definitions: Array) -> Array:
	var ids := definitions.map(func(d: UnitDefinition) -> StringName: return d.id)
	ids.sort()
	return ids


func test_new_game_deck_contains_every_card_from_the_collection() -> void:
	var game: Game = add_child_autofree(GAME.instantiate())
	assert_eq(CATALOG.get_cards().size(), 11)
	for definition in CATALOG.get_cards():
		var copies := game.player.deck.get_cards().filter(
			func(c: CardInstance) -> bool: return c.definition == definition
		)
		assert_eq(copies.size(), 1, definition.display_name)
	assert_eq(_get_ids(CONFIG.starting_deck), _get_ids(SUCCUBI.cards), "6 unikalnych kart")
	assert_eq(CONFIG.starting_deck.size(), 6)


func test_enemy_team_is_six_brawlers() -> void:
	var card_match := _create_match()
	card_match.start_round()
	_deploy_succubi(card_match)
	var enemies := card_match.start_battle().get_team(ENEMY)
	assert_eq(enemies.size(), 6)
	for enemy in enemies:
		assert_eq(enemy.definition, BRAWLER)


func test_full_set_is_in_hand_on_every_rematch() -> void:
	var player := PlayerState.new(load("res://data/alchemy/default_alchemy.tres"), [])
	var card_match := CardMatch.new(CONFIG, RandomNumberGenerator.new(), player)
	assert_true(card_match.start_round(), "zniszczone karty testowe wracają nawet do pustej talii")
	assert_eq(_get_ids(card_match.hand.map(func(c: CardInstance) -> UnitDefinition: return c.definition)), _get_ids(SUCCUBI.cards))
	_deploy_succubi(card_match)
	card_match.start_battle().run_to_end()
	assert_true(card_match.start_round())
	assert_eq(card_match.hand.size(), 6, "bez dodatkowych kopii")


func test_leaving_before_the_battle_returns_all_cards() -> void:
	var game: Game = add_child_autofree(GAME.instantiate())
	var before := game.player.deck.size()
	game.test_team.set_cards(SUCCUBI.cards)
	game.show_test_match()
	var screen: MatchScreen = game.screen
	screen.card_match.deploy(screen.card_match.hand[0], Vector2i(0, 0))
	screen.get_node("%LeaveButton").pressed.emit()
	assert_true(game.screen is TestDeckPicker, "przed walką można jeszcze zmienić drużynę")
	assert_eq(game.player.deck.size(), before)
	await wait_process_frames(2)


func test_both_buttons_open_the_test_battle_and_the_way_back_leads_to_the_table() -> void:
	var game: Game = add_child_autofree(GAME.instantiate())
	for path in ["%Collection/%TestButton", "%TestBattleButton"]:
		var button: Button = game.screen.get_node(path)
		assert_gte(button.custom_minimum_size.y, 64.0, "wygodny pod palec")
		button.pressed.emit()
		var picker: TestDeckPicker = game.screen
		picker.get_node("%Presets/Sukuby").pressed.emit()
		picker.start_button.pressed.emit()
		var screen: MatchScreen = game.screen
		assert_eq(screen.config.enemy_pool, CONFIG.enemy_pool)
		assert_eq(_get_ids(screen.config.starting_deck), _get_ids(SUCCUBI.cards))
		assert_eq(screen.next_button.text, "Rewanż")
		assert_eq(screen.hub_button.text, "Powrót do bazy")
		assert_false(screen.reset_button.visible)
		screen.hub_button.pressed.emit()
		assert_eq((game.screen as WorkshopRoom).start_at, &"deck")
	await wait_process_frames(2)


func test_cards_turn_into_models_before_anyone_moves() -> void:
	var screen := _open_screen()
	var view: BattleBoardView = screen.get_node("%BattleView")
	assert_eq(screen.stage, Stage.SETUP)
	screen.fight_button.pressed.emit()
	assert_eq(screen.stage, Stage.REVEAL)
	var simulation := screen.card_match.simulation
	var cells := simulation.units.map(func(u: BattleUnit) -> Vector2i: return u.cell)
	assert_eq(view.get_children().filter(func(n: Node) -> bool: return n is CardReveal).size(), 12, "karty obu stron")
	for unit in simulation.units:
		assert_false(view.get_view(unit).visible, "model jest jeszcze w karcie")
	var duration := screen._stage_time_left
	assert_between(duration, 0.8, 1.2)

	screen._process(duration * 0.9)
	assert_eq(screen.stage, Stage.REVEAL)
	assert_eq(simulation.elapsed, 0.0, "symulacja czeka na modele")
	assert_eq(simulation.units.map(func(u: BattleUnit) -> Vector2i: return u.cell), cells)

	await wait_seconds(duration + 0.1)
	assert_eq(view.get_children().filter(func(n: Node) -> bool: return n is CardReveal).size(), 0)
	screen._process(duration * 0.2)
	assert_eq(screen.stage, Stage.FIGHT)
	for unit in simulation.units:
		var model := view.get_view(unit).model
		assert_true(view.get_view(unit).visible)
		assert_eq([model.position, model.scale], [Vector2.ZERO, Vector2.ONE])
	screen._process(0.25)
	assert_gt(simulation.elapsed, 0.0)


func test_battle_starts_complete_even_when_the_animation_lags() -> void:
	var screen := _open_screen()
	screen.fight_button.pressed.emit()
	screen._process(5.0)
	assert_eq(screen.stage, Stage.FIGHT)
	var view: BattleBoardView = screen.get_node("%BattleView")
	for unit in screen.card_match.simulation.units:
		assert_true(view.get_view(unit).visible)
	await wait_process_frames(2)


func test_models_walk_without_jumps_and_the_view_agrees_with_the_result() -> void:
	var screen := _open_screen()
	screen.fight_button.pressed.emit()
	screen._process(5.0)
	var view: BattleBoardView = screen.get_node("%BattleView")
	var simulation := screen.card_match.simulation
	var step := 1.0 / 60.0
	# Zapas na zaokrąglenia: pełna prędkość to jedno pole na MOVE_DURATION.
	var limit := BattleBoardView.CELL_SIZE / BattleSimulation.MOVE_DURATION * step * 1.05
	var before: Dictionary[int, Vector2] = {}
	var longest := 0.0
	screen.set_process(false)
	while screen.stage == Stage.FIGHT:
		for unit in simulation.units:
			if view.get_view(unit):
				before[unit.id] = view.get_view(unit).position
		screen._process(step)
		for unit in simulation.units:
			if view.get_view(unit):
				longest = maxf(longest, before[unit.id].distance_to(view.get_view(unit).position))
	assert_gt(longest, 0.0)
	assert_lte(longest, limit, "bez teleportowania między polami")
	await wait_seconds(1.0)
	for unit in simulation.units:
		if unit.is_alive():
			assert_eq(view.get_view(unit).shown_hp, unit.hp, "wszystkie ciosy dotarły")
			assert_eq(view.get_view(unit).shown_team, unit.team)
		else:
			assert_null(view.get_view(unit), "pokonany zniknął")


func test_charmed_brawler_changes_colors_and_loses_debuff_icons() -> void:
	var screen := _open_screen()
	screen.fight_button.pressed.emit()
	screen._process(5.0)
	var view: BattleBoardView = screen.get_node("%BattleView")
	var simulation := screen.card_match.simulation
	var captured: Array[BattleUnit] = []
	simulation.unit_captured.connect(func(u: BattleUnit, _c: BattleUnit) -> void: captured.append(u))
	assert_eq(view.get_view(simulation.get_team(ENEMY)[0]).status.debuffs,
		[SynergyDefinition.Stat.DEF, SynergyDefinition.Stat.ATK] as Array[SynergyDefinition.Stat])
	assert_true(view.get_view(simulation.get_team(PLAYER)[0]).status.debuffs.is_empty())
	while captured.is_empty():
		screen._process(BattleSimulation.TICK)
	var charmed := view.get_view(captured[0])
	assert_eq(captured[0].definition, BRAWLER)
	assert_eq(charmed.shown_team, ENEMY, "kolor zmienia się dopiero po trafieniu")
	await wait_seconds(0.9)
	assert_eq(charmed.shown_team, PLAYER)
	assert_true(charmed.status.is_charmed)
	assert_eq(charmed.status.color, UnitView.TEAM_COLORS[PLAYER])


func test_captured_brawler_can_win_the_battle_alone() -> void:
	# Pierwszy cios (z daleka) przejmuje wroga, zanim słaba drużyna gracza padnie.
	var simulation := BattleSimulation.new(CONFIG.synergies)
	for i in 6:
		var races: Array[String] = ["Sukub"]
		simulation.place_unit(BattleTestFactory.unit({
			"id": StringName("weak_%d" % i), "races": races, "hp": 1, "atk": 1, "range": 9 if i == 0 else 1,
		}), PLAYER, Vector2i(2 - i / 4, i % 4))
	var strong: UnitDefinition = BRAWLER.duplicate()
	strong.hp = 2000
	strong.atk = 200
	var captive := simulation.place_unit(strong, ENEMY, Vector2i(3, 0))
	for i in 5:
		simulation.place_unit(BRAWLER, ENEMY, Vector2i(3 + (i + 1) / 4, (i + 1) % 4))
	watch_signals(simulation)
	var result := simulation.run_to_end()
	assert_signal_emit_count(simulation, "unit_captured", 1)
	assert_eq([captive.team, captive.owner_team], [PLAYER, ENEMY])
	assert_eq(result.outcome, BattleResult.Outcome.PLAYER_WIN)
	for unit in simulation.units:
		if unit.is_alive():
			assert_eq(unit.team, PLAYER, "zostały tylko jednostki po stronie gracza")
	assert_true(captive.is_alive())
	assert_false(result.survivors.has(captive), "zauroczona karta nie trafia do talii")


func test_real_test_battle_ends_with_a_win_and_a_capture() -> void:
	var card_match := _create_match()
	card_match.start_round()
	_deploy_succubi(card_match)
	var simulation := card_match.start_battle()
	watch_signals(simulation)
	simulation.run_to_end()
	assert_signal_emit_count(simulation, "unit_captured", 1)
	assert_eq(card_match.outcome, BattleResult.Outcome.PLAYER_WIN)
	assert_eq(card_match.survivors.size() + card_match.destroyed.size(), 6, "przejęty nie liczy się do kart gracza")


func test_synergy_panel_counts_different_succubi() -> void:
	var screen: MatchScreen = SCREEN.instantiate()
	screen.config = CONFIG
	add_child_autofree(screen)
	var card_match := screen.card_match
	var panel: SynergyPanel = screen.get_node("%Synergies")
	assert_eq(panel.get_node("Sukuby/Title").text, "Sukuby 0/6")
	for i in 6:
		card_match.deploy(card_match.hand[0], Vector2i(2 - i / 4, i % 4))
		assert_eq(panel.get_node("Sukuby/Title").text, "Sukuby %d/6" % (i + 1))
	screen.fight_button.pressed.emit()
	assert_eq(panel.get_node("Sukuby/Title").text, "Sukuby 6/6", "także w trakcie walki")
	await wait_process_frames(2)


func test_every_succubus_has_an_animated_model() -> void:
	var melee: Array[StringName] = [&"succubus_brawler", &"succubus_tavern", &"succubus_frost"]
	for definition in SUCCUBI.cards:
		var sprite: AnimatedSprite2D = autofree(definition.battle_model.instantiate())
		assert_between(sprite.sprite_frames.get_frame_count(&"idle"), 2, 4)
		assert_eq(sprite.sprite_frames.get_frame_count(&"walk"), 4)
		assert_between(sprite.sprite_frames.get_frame_count(&"attack"), 2, 3)
		assert_false(sprite.sprite_frames.get_animation_loop(&"attack"))
		assert_eq(sprite.texture_filter, CanvasItem.TEXTURE_FILTER_NEAREST)
		# Pivot na środku klatki, więc flip_h nie przesuwa stóp.
		assert_eq(-sprite.offset.x * 2.0, float(sprite.sprite_frames.get_frame_texture(&"idle", 0).get_width()))
		assert_eq(definition.projectile == null, definition.id in melee, definition.display_name)
		assert_eq(definition.range == 1, definition.id in melee, "zasięg zgodny ze stylem walki")
	assert_true((autofree(BattleBoardView.new()) as BattleBoardView).y_sort_enabled)
