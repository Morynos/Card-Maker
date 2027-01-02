extends GutTest
## Budowanie talii 30 kart przed meczem: kopie, gotowe talie, dopełnianie i podgląd synergii.

const GAME := preload("res://scenes/game/game.tscn")
const PICKER := preload("res://scenes/battle/test_deck_picker.tscn")
const CATALOG := preload("res://data/cards/all_cards.tres")
const SUCCUBI := preload("res://data/cards/succubi.tres")
const FROST := preload("res://data/cards/frost.tres")
const SERVANTS := preload("res://data/cards/servants.tres")
const FROST_SUCCUBUS := preload("res://data/units/succubi/succubus_frost.tres")

var picker: TestDeckPicker


func before_each() -> void:
	picker = PICKER.instantiate()
	add_child_autofree(picker)


func _add(definition: UnitDefinition) -> void:
	picker.get_tile(definition).add_button.pressed.emit()


func _remove(definition: UnitDefinition) -> void:
	picker.get_tile(definition).remove_button.pressed.emit()


func _get_title(group: String) -> String:
	return picker.get_node("%%Synergies/%s/Title" % group).text


func test_selection_holds_copies_up_to_thirty() -> void:
	var selection := DeckSelection.new()
	watch_signals(selection)
	var cards := CATALOG.get_cards()
	assert_false(selection.remove(cards[0]), "nie ma czego zdjąć")
	for i in 30:
		assert_false(selection.can_start(), "%d kart to za mało" % i)
		assert_true(selection.add(cards[0]))
	assert_true(selection.is_full() and selection.can_start())
	assert_false(selection.add(cards[1]), "trzydziesta pierwsza się nie mieści")
	assert_eq(selection.get_cards().size(), 30)
	assert_signal_emit_count(selection, "changed", 30)
	assert_true(selection.remove(cards[0]))
	assert_false(selection.can_start())
	assert_true(selection.add(cards[1]))
	assert_eq([selection.get_count(cards[0]), selection.get_count(cards[1])], [29, 1])
	assert_eq(selection.get_preview_units().size(), 2, "synergie liczą różne karty")
	selection.clear()
	assert_eq(selection.size(), 0)


func test_random_fill_keeps_chosen_cards() -> void:
	var selection := DeckSelection.new()
	for i in 7:
		selection.add(FROST_SUCCUBUS)
	selection.fill_randomly(SERVANTS.cards)
	assert_eq([selection.size(), selection.get_count(FROST_SUCCUBUS)], [30, 7])


func test_all_cards_have_plus_and_minus() -> void:
	assert_eq(picker.get_node("%Grid").get_child_count(), 17)
	assert_eq(picker.counter.text, "Talia: 0 / 30")
	assert_true(picker.start_button.disabled)
	for card in CATALOG.get_cards():
		var tile := picker.get_tile(card)
		assert_true(tile.remove_button.disabled)
		_add(card)
		_add(card)
		assert_eq(tile.count_label.text, "2", card.display_name)
		_remove(card)
		assert_eq(tile.count_label.text, "1", card.display_name)
	assert_eq(picker.counter.text, "Talia: 17 / 30")
	assert_true(picker.start_button.disabled, "17 kart to jeszcze nie talia")


func test_full_deck_blocks_adding_and_allows_the_match() -> void:
	picker.get_node("%FillButton").pressed.emit()
	assert_eq(picker.counter.text, "Talia: 30 / 30")
	assert_false(picker.start_button.disabled)
	for card in CATALOG.get_cards():
		assert_true(picker.get_tile(card).add_button.disabled)
	_remove(picker.selection.get_cards()[0])
	assert_eq(picker.counter.text, "Talia: 29 / 30")
	assert_true(picker.start_button.disabled)
	assert_false(picker.get_tile(FROST_SUCCUBUS).add_button.disabled)


func test_synergies_follow_different_cards_in_the_deck() -> void:
	assert_eq([_get_title("Sukuby"), _get_title("Lodowi"), _get_title("Sługusy")], ["Sukuby 0/6", "Lodowi 0/6", "Sługusy 0/6"])
	_add(FROST_SUCCUBUS)
	_add(FROST_SUCCUBUS)
	assert_eq([_get_title("Sukuby"), _get_title("Lodowi")], ["Sukuby 1/6", "Lodowi 1/6"], "kopia się nie liczy, ale karta działa w obu")
	for i in 4:
		_add(SERVANTS.cards[i])
		assert_eq(_get_title("Sługusy"), "Sługusy %d/6" % (i + 1))
	var tiers := picker.get_node("%Synergies/Sługusy")
	var colors := [2, 4, 6].map(func(n: int) -> Color: return tiers.get_node("Tier%d" % n).get_theme_color(&"font_color"))
	assert_eq(colors, [SynergyPanel.TEXT_COLOR, SynergyPanel.TEXT_COLOR, SynergyPanel.IDLE_COLOR], "progi Sługusów działają razem")


func test_presets_and_clear() -> void:
	for case: Array in [
		["Sługusy", "Talia Sługusów (30)", SERVANTS], ["Sukuby", "Talia Sukubów (30)", SUCCUBI], ["Lodowi", "Talia Lodowych (30)", FROST],
	]:
		var button: Button = picker.get_node("%Presets/" + case[0])
		assert_eq(button.text, case[1])
		button.pressed.emit()
		assert_eq(picker.counter.text, "Talia: 30 / 30")
		assert_eq(_get_title(case[0]), case[0] + " 6/6")
		for card in CATALOG.get_members(case[2]):
			assert_eq(picker.selection.get_count(card), 5, card.display_name)
	picker.get_node("%ClearButton").pressed.emit()
	assert_eq(picker.counter.text, "Talia: 0 / 30")
	assert_eq(_get_title("Lodowi"), "Lodowi 0/6")


func test_everything_fits_the_screen_and_buttons_suit_a_finger() -> void:
	var frame := Control.new()
	add_child_autofree(frame)
	frame.size = Vector2(1280, 720)
	var framed: TestDeckPicker = PICKER.instantiate()
	frame.add_child(framed)
	await wait_process_frames(2)
	framed.get_node("%Presets/Sługusy").pressed.emit()
	await wait_process_frames(3)
	var screen := frame.get_global_rect()
	var list: Rect2 = framed.get_node("%Scroll").get_global_rect()
	var grid: Control = framed.get_node("%Grid")
	for button: Button in framed.find_children("*", "Button", true, false):
		assert_gte(button.size.y, 64.0, str(button.name))
		# Kafelki dalszych kart są przewinięte poza ekran.
		if not grid.is_ancestor_of(button):
			assert_true(screen.encloses(button.get_global_rect()), str(button.name))
	assert_true(screen.encloses(framed.counter.get_global_rect()))
	assert_gt(grid.size.y, list.size.y, "karty się przewijają")
	assert_lte(grid.size.x, list.size.x, "ale tylko w pionie")
	for card in SERVANTS.cards:
		assert_true(list.encloses(framed.get_tile(card).get_global_rect()), "cały zestaw widać naraz: " + card.display_name)
	var synergies: Control = framed.get_node("%Synergies")
	assert_lte(synergies.size.y, (synergies.get_parent() as Control).size.y, "synergie mieszczą się bez przewijania")
	# Dwucyfrowa liczba kopii mieści się między przyciskami.
	framed.selection.clear()
	for i in 30:
		framed.selection.add(SERVANTS.cards[0])
	await wait_process_frames(2)
	var tile := framed.get_tile(SERVANTS.cards[0])
	assert_eq(tile.count_label.text, "30")
	assert_eq(tile.size.x, DeckCardTile.WIDTH)


func test_deck_is_remembered_between_matches() -> void:
	var game: Game = add_child_autofree(GAME.instantiate())
	game.show_test_picker()
	picker = game.screen
	picker.get_node("%Presets/Lodowi").pressed.emit()
	picker.start_button.pressed.emit()
	var screen: DuelScreen = game.screen
	assert_eq(screen.config.player_deck.size(), 30)
	screen.change_deck_button.pressed.emit()
	picker = game.screen
	assert_eq(picker.counter.text, "Talia: 30 / 30", "talia czeka na zmianę jednej karty")
	_remove(FROST_SUCCUBUS)
	_add(SERVANTS.cards[0])
	picker.get_node("%BackButton").pressed.emit()
	assert_true(game.screen is WorkshopRoom)
	game.show_test_picker()
	picker = game.screen
	assert_eq([picker.selection.get_count(FROST_SUCCUBUS), picker.selection.get_count(SERVANTS.cards[0])], [4, 1])
	await wait_process_frames(2)
