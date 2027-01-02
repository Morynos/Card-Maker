extends GutTest
## Wybór drużyny przed walką testową: limity, gotowe zestawy, podgląd synergii i zamrożenie na ekranie.

const GAME := preload("res://scenes/game/game.tscn")
const PICKER := preload("res://scenes/battle/test_deck_picker.tscn")
const CATALOG := preload("res://data/cards/all_cards.tres")
const SUCCUBI := preload("res://data/cards/succubi.tres")
const FROST := preload("res://data/cards/frost.tres")
const FROST_SUCCUBUS := preload("res://data/units/succubi/succubus_frost.tres")
const BRAWLER := preload("res://data/units/succubi/succubus_brawler.tres")
const Stage := MatchScreen.Stage

var picker: TestDeckPicker


func before_each() -> void:
	picker = PICKER.instantiate()
	add_child_autofree(picker)


func _tap(definition: UnitDefinition) -> void:
	picker.get_card(definition).pressed.emit()


func _get_title(group: String) -> String:
	return picker.get_node("%%Synergies/%s/Title" % group).text


func test_selection_keeps_between_one_and_six_different_cards() -> void:
	var selection := TeamSelection.new()
	watch_signals(selection)
	var cards := CATALOG.get_cards()
	assert_false(selection.can_start(), "pusta drużyna nie walczy")
	assert_true(selection.toggle(cards[0]))
	assert_true(selection.can_start())
	for i in range(1, 6):
		assert_true(selection.toggle(cards[i]))
	assert_true(selection.is_full() and selection.can_start())
	assert_false(selection.toggle(cards[6]), "siódma karta się nie mieści")
	assert_eq(selection.cards, cards.slice(0, 6))
	assert_signal_emit_count(selection, "changed", 6)
	assert_true(selection.toggle(cards[2]), "wybraną można zawsze odłożyć")
	assert_false(selection.has(cards[2]))
	assert_true(selection.toggle(cards[6]))
	selection.set_cards(cards)
	assert_eq(selection.cards.size(), 6, "zestaw też trzyma limit")
	selection.set_cards([cards[0], cards[0]] as Array[UnitDefinition])
	assert_eq(selection.cards.size(), 1, "bez powtórek")
	selection.clear()
	assert_true(selection.cards.is_empty())


func test_all_cards_are_shown_and_taps_toggle_them() -> void:
	assert_eq(picker.get_node("%Grid").get_child_count(), 11)
	assert_eq(picker.counter.text, "Wybrano: 0/6")
	assert_true(picker.start_button.disabled)
	_tap(FROST.cards[0])
	assert_true(picker.is_marked(FROST.cards[0]))
	assert_eq(picker.counter.text, "Wybrano: 1/6")
	assert_false(picker.start_button.disabled)
	_tap(FROST.cards[0])
	assert_false(picker.is_marked(FROST.cards[0]))
	assert_eq(picker.counter.text, "Wybrano: 0/6")
	assert_true(picker.start_button.disabled)


func test_seventh_card_is_refused_and_dimmed() -> void:
	picker.get_node("%Presets/Sukuby").pressed.emit()
	_tap(FROST.cards[0])
	assert_false(picker.is_marked(FROST.cards[0]))
	assert_eq(picker.counter.text, "Wybrano: 6/6")
	assert_eq(picker.get_card(FROST.cards[0]).modulate, TestDeckPicker.LOCKED_COLOR)
	_tap(SUCCUBI.cards[0])
	assert_eq(picker.get_card(FROST.cards[0]).modulate, Color.WHITE, "zwolniło się miejsce")


func test_synergies_follow_every_tap() -> void:
	assert_eq([_get_title("Sukuby"), _get_title("Lodowi")], ["Sukuby 0/6", "Lodowi 0/6"])
	_tap(FROST_SUCCUBUS)
	assert_eq([_get_title("Sukuby"), _get_title("Lodowi")], ["Sukuby 1/6", "Lodowi 1/6"], "Mroźny Sukub liczy się do obu")
	for i in 4:
		_tap(FROST.cards[i])
		assert_eq(_get_title("Lodowi"), "Lodowi %d/6" % (i + 2))
	_tap(SUCCUBI.cards[0])
	assert_eq([_get_title("Sukuby"), _get_title("Lodowi")], ["Sukuby 2/6", "Lodowi 5/6"])
	var tiers := picker.get_node("%Synergies/Lodowi")
	var colors := [2, 4, 6].map(func(n: int) -> Color: return tiers.get_node("Tier%d" % n).get_theme_color(&"font_color"))
	assert_eq(colors, [SynergyPanel.IDLE_COLOR, SynergyPanel.TEXT_COLOR, SynergyPanel.IDLE_COLOR], "świeci tylko próg, który działa")
	_tap(FROST_SUCCUBUS)
	assert_eq([_get_title("Sukuby"), _get_title("Lodowi")], ["Sukuby 1/6", "Lodowi 4/6"])


func test_presets_and_clear() -> void:
	var frost: Button = picker.get_node("%Presets/Lodowi")
	assert_eq([picker.get_node("%Presets/Sukuby").text, frost.text], ["6× Sukuby", "6× Lodowi"])
	picker.get_node("%Presets/Sukuby").pressed.emit()
	assert_eq(_get_title("Sukuby"), "Sukuby 6/6")
	frost.pressed.emit()
	assert_eq(_get_title("Lodowi"), "Lodowi 6/6")
	assert_eq(picker.selection.cards.size(), 6)
	assert_true(picker.selection.has(FROST_SUCCUBUS))
	for card in FROST.cards:
		assert_true(picker.is_marked(card), card.display_name)
	picker.get_node("%ClearButton").pressed.emit()
	assert_eq(picker.counter.text, "Wybrano: 0/6")
	assert_eq(_get_title("Lodowi"), "Lodowi 0/6")


func test_everything_fits_the_screen_and_buttons_suit_a_finger() -> void:
	var frame := Control.new()
	add_child_autofree(frame)
	frame.size = Vector2(1280, 720)
	var framed: TestDeckPicker = PICKER.instantiate()
	frame.add_child(framed)
	framed.get_node("%Presets/Lodowi").pressed.emit()
	await wait_process_frames(3)
	framed.get_node("%Presets/Lodowi").pressed.emit()
	await wait_process_frames(2)
	var screen := frame.get_global_rect()
	for button: Button in framed.find_children("*", "Button", true, false):
		assert_true(screen.encloses(button.get_global_rect()), str(button.name))
		assert_gte(button.size.y, 64.0, str(button.name))
	assert_true(screen.encloses(framed.counter.get_global_rect()))
	var list: Rect2 = framed.get_node("%Scroll").get_global_rect()
	assert_gt(framed.get_node("%Grid").size.y, list.size.y, "karty się przewijają")
	for card in framed.selection.cards:
		assert_true(list.encloses(framed.get_card(card).get_global_rect()), "cały zestaw widać naraz: " + card.display_name)
	var synergies: Control = framed.get_node("%Synergies")
	assert_lte(synergies.size.y, (synergies.get_parent() as Control).size.y, "synergie mieszczą się bez przewijania")


func test_team_is_remembered_between_battles() -> void:
	var game: Game = add_child_autofree(GAME.instantiate())
	game.show_test_picker()
	assert_eq((game.screen as TestDeckPicker).counter.text, "Wybrano: 0/6")
	game.screen.get_node("%Presets/Lodowi").pressed.emit()
	(game.screen as TestDeckPicker).start_button.pressed.emit()
	var screen: MatchScreen = game.screen
	assert_eq(screen.card_match.hand.size(), 6)
	for i in 6:
		assert_true(screen.card_match.deploy(screen.card_match.hand[0], Vector2i(2 - i / 4, i % 4)))
	var simulation := screen.card_match.start_battle()
	for enemy in simulation.get_team(BattleUnit.Team.ENEMY):
		assert_eq(enemy.definition, BRAWLER)
	simulation.run_to_end()
	assert_true(screen.change_team_button.visible)
	screen.next_button.pressed.emit()
	assert_eq(screen.card_match.hand.size(), 6, "rewanż tą samą drużyną")
	screen.change_team_button.pressed.emit()
	var back: TestDeckPicker = game.screen
	assert_eq(back.counter.text, "Wybrano: 6/6", "drużyna czeka na zmianę jednej karty")
	back.get_card(FROST_SUCCUBUS).pressed.emit()
	back.get_card(SUCCUBI.cards[0]).pressed.emit()
	back.get_node("%BackButton").pressed.emit()
	assert_true(game.screen is WorkshopRoom)
	game.show_test_picker()
	assert_true((game.screen as TestDeckPicker).is_marked(SUCCUBI.cards[0]))
	assert_false((game.screen as TestDeckPicker).is_marked(FROST_SUCCUBUS))
	await wait_process_frames(2)


func test_frozen_enemies_wear_ice_until_it_cracks() -> void:
	var game: Game = add_child_autofree(GAME.instantiate())
	game.test_team.set_cards(CATALOG.get_members(FROST))
	game.show_test_match()
	var screen: MatchScreen = game.screen
	screen.set_process(false)
	for i in 6:
		screen.card_match.deploy(screen.card_match.hand[0], Vector2i(0 + i / 4, i % 4))
	screen.fight_button.pressed.emit()
	var view: BattleBoardView = screen.get_node("%BattleView")
	var simulation := screen.card_match.simulation
	var enemies := simulation.get_team(BattleUnit.Team.ENEMY)
	for enemy in enemies:
		assert_false(view.get_view(enemy).is_frozen(), "lód pojawia się dopiero po wyjściu z kart")
	screen._process(5.0)
	assert_eq(screen.stage, Stage.FIGHT)
	for unit in simulation.units:
		assert_eq(view.get_view(unit).is_frozen(), unit in enemies)
	var sample := view.get_view(enemies[0])
	assert_eq(sample.ice.stage, 0)
	assert_false(sample.model.sprite.is_playing(), "model zastyga")
	assert_gt(sample.ice.find_children("*", "CPUParticles2D", true, false).size(), 0, "szron w powietrzu")
	var ice := sample.ice
	ice.set_time_left(0.3)
	assert_eq(ice.stage, 2, "pod koniec lód jest popękany")
	while simulation.elapsed < 5.0 - BattleSimulation.TIME_EPSILON:
		screen._process(BattleSimulation.TICK)
	for enemy in enemies:
		if enemy.is_alive():
			assert_false(view.get_view(enemy).is_frozen())
			assert_true(view.get_view(enemy).model.sprite.is_playing())
	await wait_process_frames(2)
