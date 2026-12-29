extends GutTest
## Sprawdza spięcie sceny z logiką; samo przeciąganie wymaga prawdziwego kursora.

const SCREEN := preload("res://scenes/match/match_screen.tscn")


func test_full_round_through_the_screen() -> void:
	var screen: MatchScreen = add_child_autofree(SCREEN.instantiate())
	screen.set_process(false)
	var card_match := screen.card_match
	assert_eq(screen.hand.get_card_count(), 8)
	assert_true(screen.fight_button.disabled)

	card_match.deploy(card_match.hand[0], Vector2i(0, 0))
	assert_false(screen.fight_button.disabled)
	assert_eq(screen.get_node("%DeployedLabel").text, "1/6")

	screen.fight_button.pressed.emit()
	assert_eq(card_match.phase, CardMatch.Phase.BATTLE)
	assert_false(screen.get_node("%EnemyCover").visible)
	assert_false(screen.results.visible)
	while card_match.phase == CardMatch.Phase.BATTLE:
		screen._process(0.25)
	assert_true(screen.results.visible)

	screen.next_button.pressed.emit()
	assert_false(screen.results.visible)
	assert_eq(screen.hand.get_card_count(), card_match.hand.size())
	assert_true(screen.get_node("%EnemyCover").visible)

	screen.reset_button.pressed.emit()
	assert_eq(card_match.hand.size() + card_match.deck.size(), 12)
	assert_eq(screen.hand.get_card_count(), 8)
	# Usunięte karty zwalniają się przez queue_free().
	await wait_process_frames(2)
	assert_no_new_orphans()
