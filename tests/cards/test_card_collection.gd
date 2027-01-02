extends GutTest
## Karty Sukubów: dane, złożony widok karty i ekran kolekcji.

const COLLECTION := preload("res://data/cards/succubi.tres")
const CARD := preload("res://scenes/cards/card_view.tscn")
const OVERLAY := preload("res://scenes/cards/card_collection_overlay.tscn")
const Rarity := UnitDefinition.Rarity


## Dotknięcie karty; [param drag] to droga palca przed puszczeniem.
func _tap(card: CardView, drag := Vector2.ZERO) -> void:
	for is_press: bool in [true, false]:
		var event := InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.pressed = is_press
		event.global_position = Vector2(50, 50) + (Vector2.ZERO if is_press else drag)
		card._gui_input(event)


func _make_card(definition: UnitDefinition) -> CardView:
	var card: CardView = CARD.instantiate()
	card.definition = definition
	return add_child_autofree(card)


func test_succubi_have_complete_data() -> void:
	assert_eq(COLLECTION.cards.size(), 6)
	assert_eq(COLLECTION.cards.map(func(c: UnitDefinition) -> int: return c.rarity),
		[Rarity.LEGENDARY, Rarity.EPIC, Rarity.RARE, Rarity.COMMON, Rarity.COMMON, Rarity.COMMON])
	var ids := {}
	for card in COLLECTION.cards:
		ids[card.id] = true
		assert_true(card.get_races().has(&"Sukub"), card.display_name)
		assert_ne(card.unit_class, "")
		assert_gt(card.defense, 0)
		assert_eq(card.portrait.get_size(), Vector2(144, 132), "portret w proporcjach okienka")
	assert_eq(ids.size(), 6)


func test_strength_grows_with_rarity() -> void:
	# Średnia siła: ile obrażeń zada karta, zanim padnie od typowego ciosu za 12.
	var power: Dictionary[Rarity, float] = {}
	for rarity: Rarity in Rarity.values():
		var cards := COLLECTION.cards.filter(func(c: UnitDefinition) -> bool: return c.rarity == rarity)
		for card: UnitDefinition in cards:
			var hits := card.hp / float(12 - card.defense)
			power[rarity] = power.get(rarity, 0.0) + hits * card.atk * card.attack_speed / cards.size()
	assert_lt(power[Rarity.COMMON], power[Rarity.RARE])
	assert_lt(power[Rarity.RARE], power[Rarity.EPIC])
	assert_lt(power[Rarity.EPIC], power[Rarity.LEGENDARY])


func test_old_cards_keep_their_race() -> void:
	var wolf: UnitDefinition = load("res://data/units/dire_wolf.tres")
	assert_eq(wolf.get_races(), [&"beast"] as Array[StringName])
	assert_eq(wolf.defense, 0)
	var card := _make_card(wolf)
	assert_true(card.get_node("%Placeholder").visible, "bez portretu zostaje kształt")


func test_front_has_a_transparent_window_exactly_under_the_portrait() -> void:
	var front := (load("res://assets/cards/card_front.png") as Texture2D).get_image()
	assert_eq(Vector2(front.get_size()), CardView.CARD_SIZE)
	assert_eq(front.get_size().x * 3, front.get_size().y * 2, "proporcje 2:3")
	var card := _make_card(COLLECTION.cards[0])
	var portrait: Control = card.get_node("%Portrait")
	var window := Rect2i(portrait.position, portrait.size)
	assert_eq(window, Rect2i(24, 24, 144, 132))
	for point: Vector2i in [window.position + Vector2i(72, 0), window.position + Vector2i(0, 66), window.end - Vector2i(1, 3)]:
		assert_eq(front.get_pixelv(point).a, 0.0, str(point))
	for point: Vector2i in [window.position + Vector2i(72, -1), window.position + Vector2i(-1, 66), Vector2i(window.end.x, 90)]:
		assert_eq(front.get_pixelv(point).a, 1.0, str(point))


func test_card_shows_values_from_data() -> void:
	for definition in COLLECTION.cards:
		var card := _make_card(definition)
		assert_eq(card.get_node("%Name").text, definition.display_name)
		assert_eq(card.get_node("%Portrait").texture, definition.portrait)
		assert_eq(card.get_node("%Rarity").modulate, CardText.RARITY_COLORS[definition.rarity])
		for stat: Array in [["%Hp", definition.hp], ["%Atk", definition.atk], ["%Def", definition.defense], ["%Mp", definition.mana]]:
			assert_eq(card.get_node(stat[0]).text, str(stat[1]))


func test_every_card_name_fits_on_the_banner() -> void:
	var card := _make_card(COLLECTION.cards[0])
	var label: Label = card.get_node("%Name")
	var config: AlchemyConfig = load("res://data/alchemy/default_alchemy.tres")
	var cards := COLLECTION.cards.duplicate()
	for recipe in config.recipes:
		cards.append(recipe.result)
	for definition in cards:
		var width := label.label_settings.font.get_string_size(
			definition.display_name, HORIZONTAL_ALIGNMENT_LEFT, -1, label.label_settings.font_size
		).x
		assert_lte(width, label.size.x, definition.display_name)


func test_flip_shows_the_back_and_returns() -> void:
	var card := _make_card(COLLECTION.cards[0])
	var flip: Control = card.get_node("Body/Flip")
	card.flip()
	await wait_seconds(CardView.HALF_FLIP_TIME * 0.6)
	assert_between(flip.scale.x, 0.0, 0.95, "karta zwęża się w trakcie obrotu")
	await wait_for_signal(card.flipped, 1.0)
	assert_eq([card.get_node("%Front").visible, card.get_node("%Back").visible], [false, true])
	assert_eq(flip.scale, Vector2.ONE)
	card.flip()
	card.flip()
	card.flip()
	await wait_for_signal(card.flipped, 1.0)
	assert_eq([card.get_node("%Front").visible, card.get_node("%Back").visible], [true, false])
	assert_eq(flip.scale, Vector2.ONE)


func test_collection_opens_a_card_and_goes_back() -> void:
	var overlay: CardCollectionOverlay = add_child_autofree(OVERLAY.instantiate())
	overlay.open()
	var cards := overlay.get_node("%Grid").get_children()
	assert_eq(cards.size(), 17, "6 Sukubów, 5 Lodowych i 6 Sługusów")
	_tap(cards[2], Vector2(0, -60))
	assert_false(overlay.get_node("%Details").visible, "przeciągnięcie przewija listę, a nie otwiera kartę")
	_tap(cards[2], Vector2(3, 2))
	assert_true(overlay.get_node("%Details").visible)
	assert_false(overlay.get_node("%Gallery").visible)
	assert_eq(overlay.get_node("%Races").text, "Rasy: Sukub, Lodowy")
	assert_eq(overlay.get_node("%UnitClass").text, "Klasa: Wędkarz")
	for group in ["Sukuby", "Lodowi"]:
		for tier in ["(2)", "(4)", "(6)"]:
			assert_string_contains(overlay.get_node("%Synergies/" + group).text, tier)
	var preview: CardView = overlay.get_node("%Preview")
	overlay.get_node("%FlipButton").pressed.emit()
	assert_false(preview.is_face_up)
	overlay.go_back()
	assert_true(overlay.get_node("%Gallery").visible)
	overlay.show_card(COLLECTION.cards[0])
	assert_true(preview.is_face_up, "nowy podgląd zaczyna od przodu")
	overlay.go_back()
	overlay.go_back()
	assert_false(overlay.visible)


func test_gallery_and_details_fit_the_screen() -> void:
	var frame := Control.new()
	add_child_autofree(frame)
	frame.size = Vector2(1280, 720)
	var overlay: CardCollectionOverlay = OVERLAY.instantiate()
	frame.add_child(overlay)
	overlay.open()
	await wait_process_frames(3)
	var screen := frame.get_global_rect()
	# 17 kart to trzy rzędy: każdy da się przewinąć w całości na ekran.
	var scroll: ScrollContainer = overlay.get_node("%Gallery")
	for card: CardView in overlay.get_node("%Grid").get_children():
		scroll.ensure_control_visible(card)
		await wait_process_frames(1)
		assert_true(screen.encloses(card.get_global_rect()), str(card.get_global_rect()))
	for definition in overlay.catalog.get_cards():
		overlay.show_card(definition)
		await wait_process_frames(2)
		for path in ["%Title", "%Preview", "%RarityLabel", "%Synergies", "%FlipButton"]:
			var rect: Rect2 = overlay.get_node(path).get_global_rect()
			assert_true(screen.encloses(rect), "%s %s %s" % [definition.display_name, path, rect])


func test_preview_has_no_empty_row_after_the_removed_description() -> void:
	var overlay: CardCollectionOverlay = add_child_autofree(OVERLAY.instantiate())
	overlay.open()
	for definition in overlay.catalog.get_cards():
		overlay.show_card(definition)
		var info: Control = overlay.get_node("%RarityLabel").get_parent()
		assert_eq(info.get_children().map(func(n: Node) -> String: return n.name),
			["RarityLabel", "Races", "UnitClass", "Synergies", "FlipButton"])
		for label: Label in info.find_children("*", "Label", true, false):
			assert_ne(label.text.strip_edges(), "", definition.display_name)
