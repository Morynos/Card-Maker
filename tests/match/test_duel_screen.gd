extends GutTest
## Ekran meczu trzech rund: wejście z bazy, ręka i plansza, pokaz walki, fuzja, banery i wynik.

const GAME := preload("res://scenes/game/game.tscn")
const SCREEN := preload("res://scenes/battle/duel_screen.tscn")
const CONFIG := preload("res://data/match/test_duel.tres")
const CATALOG := preload("res://data/cards/all_cards.tres")
const SUCCUBI := preload("res://data/cards/succubi.tres")
const FROST := preload("res://data/cards/frost.tres")
const SERVANTS := preload("res://data/cards/servants.tres")
const MAJORDOMUS := preload("res://data/units/servants/majordomus.tres")
const BRAWLER := preload("res://data/units/succubi/succubus_brawler.tres")
const PLAYER := BattleUnit.Team.PLAYER
const ENEMY := BattleUnit.Team.ENEMY
const Stage := BattlePlayback.Stage

var screen: DuelScreen
var view: BattleBoardView


## Otwiera mecz talią z podanych kart; z [param unique] w ręce jest tyle różnych kart.
func _open(cards: Array, unique := 1, enemy_cards: Array = [BRAWLER]) -> void:
	var frame := Control.new()
	add_child_autofree(frame)
	frame.size = Vector2(1280, 720)
	screen = SCREEN.instantiate()
	screen.config = CONFIG.duplicate()
	screen.config.player_deck = _fill(cards)
	screen.config.enemy_deck = _fill(enemy_cards)
	frame.add_child(screen)
	screen.set_process(false)  # Czas etapów płynie tylko wtedy, gdy każe test.
	view = screen.battle_view
	for i in 500:
		if _get_unique_cards().size() >= unique:
			return
		screen.start_match()


func _fill(cards: Array) -> Array[UnitDefinition]:
	var deck: Array[UnitDefinition] = []
	for i in 30:
		deck.append(cards[i % cards.size()])
	return deck


func _get_unique_cards() -> Array:
	var cards: Dictionary[StringName, CardInstance] = {}
	for card in screen.duel.player.hand:
		cards[card.definition.id] = card
	return cards.values()


func _deploy(count: int) -> void:
	for card: CardInstance in _get_unique_cards().slice(0, count):
		assert_true(screen.duel.deploy(card, screen.duel.suggest_cell(card.definition)))


func _run_until(stage: Stage) -> void:
	for i in 4000:
		if screen.playback.stage == stage:
			return
		screen._process(BattleSimulation.TICK)
	fail_test("etap %s nie nadszedł" % Stage.find_key(stage))


func _finish_battle() -> void:
	screen.fight_button.pressed.emit()
	_run_until(Stage.IDLE)


## Kopie kart z podmienionymi statystykami.
func _change(cards: Array, hp: int, atk: int) -> Array:
	return cards.map(func(card: UnitDefinition) -> UnitDefinition:
		var changed: UnitDefinition = card.duplicate()
		changed.hp = hp
		changed.atk = atk
		return changed
	)


func test_both_buttons_lead_to_the_match_and_back_to_the_table() -> void:
	var game: Game = add_child_autofree(GAME.instantiate())
	for path in ["%Collection/%TestButton", "%TestBattleButton"]:
		var button: Button = game.screen.get_node(path)
		assert_gte(button.custom_minimum_size.y, 64.0, "wygodny pod palec")
		button.pressed.emit()
		var picker: TestDeckPicker = game.screen
		picker.get_node("%Presets/Sługusy").pressed.emit()
		picker.start_button.pressed.emit()
		screen = game.screen
		assert_eq(screen.config.player_deck.size(), 30)
		assert_eq(screen.config.enemy_deck, CONFIG.enemy_deck)
		assert_eq([screen.rematch_button.text, screen.hub_button.text], ["Rewanż", "Wróć do bazy"])
		screen.hub_button.pressed.emit()
		assert_eq((game.screen as WorkshopRoom).start_at, &"deck")
	await wait_process_frames(2)


func test_new_game_deck_contains_every_card_from_the_collection() -> void:
	var game: Game = add_child_autofree(GAME.instantiate())
	for definition in CATALOG.get_cards():
		var copies := game.player.deck.get_cards().filter(
			func(c: CardInstance) -> bool: return c.definition == definition
		)
		assert_eq(copies.size(), 1, definition.display_name)


func test_deployment_shows_hand_and_counters() -> void:
	_open(SERVANTS.cards)
	assert_eq(screen.get_node("%RoundLabel").text, "Runda 1 / 3")
	assert_eq(screen.get_node("%ScoreLabel").text, "Gracz 0 : 0 Wróg")
	assert_eq(screen.get_node("%DeckLabel").text, "Talia: 22")
	assert_eq(screen.hand.get_child_count(), 8)
	assert_true(screen.fight_button.disabled)
	assert_false(screen.banner.visible or screen.summary.visible or screen.message.visible)
	await wait_process_frames(3)
	var bounds := (screen.get_parent() as Control).get_global_rect()
	for card: HandCard in screen.hand.get_children():
		assert_true(bounds.encloses(card.get_global_rect()), "osiem kart widać bez przewijania")
	for node: Control in [screen.deploy_board, screen.fight_button, screen.change_deck_button, screen.get_node("%HandScroll")]:
		assert_true(bounds.encloses(node.get_global_rect()), str(node.name))


func test_tapping_moves_cards_between_hand_and_board() -> void:
	_open(SERVANTS.cards, 2)
	var cards := _get_unique_cards()
	var card: CardInstance = cards[0]
	screen.deploy_board.cell_pressed.emit(Vector2i(1, 1))
	assert_true(screen.duel.player.board.is_empty(), "bez wybranej karty pole nic nie robi")
	screen.select(card)
	assert_eq(screen.selected, card)
	assert_true(screen.deploy_board.is_choosing)
	screen.deploy_board.cell_pressed.emit(Vector2i(1, 1))
	assert_eq(screen.duel.player.board[Vector2i(1, 1)], card)
	assert_null(screen.selected)
	assert_false(screen.fight_button.disabled)
	assert_eq(screen.hand.get_child_count(), 7)
	# Drugie dotknięcie tej samej karty samo wybiera pole.
	screen.select(cards[1])
	screen.select(cards[1])
	assert_eq(screen.duel.player.board.size(), 2)
	assert_eq(screen.get_node("%Synergies/Sługusy/Title").text, "Sługusy 2/6", "podgląd na żywo")
	screen.deploy_board.cell_pressed.emit(Vector2i(1, 1))
	assert_eq([screen.duel.player.board.size(), screen.hand.get_child_count()], [1, 7])
	assert_eq(screen.get_node("%Synergies/Sługusy/Title").text, "Sługusy 1/6")


func test_cards_turn_into_models_before_anyone_moves() -> void:
	_open(SUCCUBI.cards, 4)
	_deploy(4)
	screen.fight_button.pressed.emit()
	assert_eq(screen.playback.stage, Stage.REVEAL)
	assert_false(screen.deploy_board.visible)
	var simulation := screen.duel.simulation
	assert_eq(simulation.get_team(ENEMY).size(), 6)
	assert_eq(view.get_children().filter(func(n: Node) -> bool: return n is CardReveal).size(), 10, "karty obu stron")
	for unit in simulation.units:
		assert_false(view.get_view(unit).visible, "model jest jeszcze w karcie")
	var duration := screen.playback.time_left
	assert_between(duration, 0.8, 1.2)
	screen._process(duration * 0.9)
	assert_eq([screen.playback.stage, simulation.elapsed], [Stage.REVEAL, 0.0], "symulacja czeka na modele")
	await wait_seconds(duration + 0.1)
	assert_eq(view.get_children().filter(func(n: Node) -> bool: return n is CardReveal).size(), 0)
	screen._process(duration * 0.2)
	assert_eq(screen.playback.stage, Stage.FIGHT)
	for unit in simulation.units:
		var model := view.get_view(unit).model
		assert_true(view.get_view(unit).visible)
		assert_eq([model.position, model.scale], [Vector2.ZERO, Vector2.ONE])
	screen._process(0.25)
	assert_gt(simulation.elapsed, 0.0)


func test_models_walk_without_jumps_and_the_view_agrees_with_the_result() -> void:
	_open(SUCCUBI.cards, 4)
	_deploy(4)
	screen.fight_button.pressed.emit()
	screen._process(5.0)
	assert_eq(screen.playback.stage, Stage.FIGHT, "spóźniona animacja nie blokuje walki")
	var simulation := screen.duel.simulation
	var step := 1.0 / 60.0
	# Zapas na zaokrąglenia: pełna prędkość to jedno pole na MOVE_DURATION.
	var limit := BattleBoardView.CELL_SIZE / BattleSimulation.MOVE_DURATION * step * 1.05
	var before: Dictionary[int, Vector2] = {}
	var longest := 0.0
	while screen.playback.stage == Stage.FIGHT:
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
	_open(SUCCUBI.cards, 6)
	_deploy(6)
	screen.fight_button.pressed.emit()
	screen._process(5.0)
	var simulation := screen.duel.simulation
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


func test_frozen_enemies_wear_ice_until_it_cracks() -> void:
	_open(CATALOG.get_members(FROST), 6)
	_deploy(6)
	screen.fight_button.pressed.emit()
	var simulation := screen.duel.simulation
	var enemies := simulation.get_team(ENEMY)
	for enemy in enemies:
		assert_false(view.get_view(enemy).is_frozen(), "lód pojawia się dopiero po wyjściu z kart")
	screen._process(5.0)
	assert_eq(screen.playback.stage, Stage.FIGHT)
	for unit in simulation.units:
		assert_eq(view.get_view(unit).is_frozen(), unit in enemies)
	var sample := view.get_view(enemies[0])
	assert_eq(sample.ice.stage, 0)
	assert_false(sample.model.sprite.is_playing(), "model zastyga")
	assert_gt(sample.ice.find_children("*", "CPUParticles2D", true, false).size(), 0, "szron w powietrzu")
	sample.ice.set_time_left(0.3)
	assert_eq(sample.ice.stage, 2, "pod koniec lód jest popękany")
	while simulation.elapsed < 5.0 - BattleSimulation.TIME_EPSILON:
		screen._process(BattleSimulation.TICK)
	for enemy in enemies:
		if enemy.is_alive():
			assert_false(view.get_view(enemy).is_frozen())
			assert_true(view.get_view(enemy).model.sprite.is_playing())
	await wait_process_frames(2)


func test_six_servants_fuse_on_screen_before_the_fight() -> void:
	# Wrogowie żyją dość długo, żeby obstąpić olbrzyma.
	_open(SERVANTS.cards, 6, _change([BRAWLER], 300, 1))
	_deploy(6)
	screen.fight_button.pressed.emit()
	var simulation := screen.duel.simulation
	var members := simulation.get_team(PLAYER)
	screen._process(5.0)
	assert_eq(screen.playback.stage, Stage.FUSION, "fuzja po wyjściu modeli z kart")
	assert_eq(simulation.elapsed, 0.0, "walka czeka na fuzję")
	assert_eq(view.find_children("*", "FusionVortex", true, false).size(), 1)
	var fused := simulation.get_team(PLAYER)[0]
	assert_eq(fused.definition, MAJORDOMUS)
	assert_eq(screen.get_node("%Synergies/Sługusy/Title").text, "Sługusy 6/6")
	await wait_seconds(FusionVortex.DURATION + 0.2)
	for member in members:
		assert_null(view.get_view(member), "wciągnięty w wir")
	assert_true(view.get_view(fused).visible)
	screen._process(5.0)
	assert_eq(screen.playback.stage, Stage.FIGHT)
	var had_splash := [false]
	simulation.unit_splashed.connect(func(_a: BattleUnit, _t: BattleUnit, _d: int) -> void: had_splash[0] = true)
	_run_until(Stage.IDLE)
	assert_true(had_splash[0], "ręce sięgają po kilku wrogów")
	assert_eq(screen.duel.outcomes, [BattleResult.Outcome.PLAYER_WIN] as Array[BattleResult.Outcome])


func test_fallen_servants_bring_cards_and_return_as_ghosts() -> void:
	_open(_change(SERVANTS.cards, 1, 0), 4, _change([BRAWLER], 5000, 5000))
	_deploy(4)
	_finish_battle()
	assert_eq(screen.get_node("%BannerLabel").text, "Runda 1 — Przegrana")
	assert_eq(screen.get_node("%ScoreLabel").text, "Gracz 0 : 1 Wróg")
	screen.next_button.pressed.emit()
	assert_eq(screen.get_node("%RoundLabel").text, "Runda 2 / 3")
	assert_true(screen.message.visible)
	assert_eq(screen.message.text, "+4 dodatkowe karty za poległych Sługusów!")
	assert_eq(screen.hand.get_child_count(), 4 + 8 + 4)
	assert_eq(screen.get_node("%DeployedLabel").text, "4 / 6")
	screen.fight_button.pressed.emit()
	for unit in screen.duel.simulation.get_team(PLAYER):
		assert_true(unit.is_spectral)
		assert_gt(view.get_view(unit).find_children("*", "CPUParticles2D", true, false).size(), 0, "duchowa poświata")
	await wait_process_frames(2)


func test_bonus_message_uses_polish_plurals() -> void:
	assert_eq(BattleText.describe_bonus_cards(1), "+1 dodatkowa karta za poległego Sługusa!")
	assert_eq(BattleText.describe_bonus_cards(3), "+3 dodatkowe karty za poległych Sługusów!")
	assert_eq(BattleText.describe_bonus_cards(6), "+6 dodatkowych kart za poległych Sługusów!")


func test_three_rounds_end_with_a_summary_and_a_rematch() -> void:
	_open(_change([SUCCUBI.cards[0]], 5000, 5000), 1, _change([BRAWLER], 1, 0))
	for round_number in range(1, 4):
		_deploy(1)
		_finish_battle()
		assert_true(screen.banner.visible)
		assert_eq(screen.get_node("%BannerLabel").text, "Runda %d — Wygrana!" % round_number)
		assert_eq(screen.next_button.text, "Podsumowanie" if round_number == 3 else "Następna runda")
		if round_number == 1:
			screen.next_button.pressed.emit()
		else:
			screen._process(DuelScreen.BANNER_TIME + 0.1)
		assert_false(screen.banner.visible, "także bez klikania po chwili")
	assert_true(screen.summary.visible)
	assert_eq(screen.get_node("%SummaryScore").text, "Gracz 3 : 0 Wróg")
	assert_string_contains(screen.get_node("%SummaryTitle").text, "WYGRANA")
	assert_eq(screen.get_node("%SummaryRounds").text.split("\n").size(), 3)
	screen.rematch_button.pressed.emit()
	assert_false(screen.summary.visible)
	assert_eq(screen.get_node("%RoundLabel").text, "Runda 1 / 3")
	assert_eq(screen.get_node("%ScoreLabel").text, "Gracz 0 : 0 Wróg")
	assert_eq(screen.hand.get_child_count(), 8)
	watch_signals(screen)
	screen.hub_button.pressed.emit()
	assert_signal_emitted(screen, "hub_requested")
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
