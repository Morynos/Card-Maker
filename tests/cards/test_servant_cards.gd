extends GutTest
## Karty Sługusów: dane z projektu, portrety, modele na planszę i Majordomus tylko z fuzji.

const CATALOG := preload("res://data/cards/all_cards.tres")
const SERVANTS := preload("res://data/cards/servants.tres")
const MAJORDOMUS := preload("res://data/units/servants/majordomus.tres")
const Rarity := UnitDefinition.Rarity


func _get_models() -> Array[UnitDefinition]:
	var units := SERVANTS.cards.duplicate()
	units.append(MAJORDOMUS)
	return units


func test_servant_cards_match_the_design() -> void:
	var expected := {
		&"goblin_steward": ["Goblin Zarządca", Rarity.EPIC, ["Goblin"], ["Sługus", "Mag"]],
		&"zombie_porter": ["Tragarz Zombie", Rarity.RARE, ["Nieumarły"], ["Sługus", "Obrońca"]],
		&"keen_gardener": ["Zapalony Ogrodnik", Rarity.RARE, ["Ognisty", "Demon"], ["Sługus"]],
		&"bodyguard": ["Ochroniarz", Rarity.COMMON, ["Ork"], ["Sługus", "Fighter"]],
		&"pushover": ["Popychadło", Rarity.COMMON, ["Duch"], ["Sługus"]],
		&"diver": ["Nurek", Rarity.RARE, ["Bestia"], ["Sługus", "Wędkarz"]],
	}
	assert_eq(SERVANTS.cards.size(), 6)
	for card in SERVANTS.cards:
		var as_text := func(key: StringName) -> String: return key
		assert_eq(
			[card.display_name, card.rarity, card.get_races().map(as_text), card.get_unit_classes().map(as_text)],
			expected[card.id]
		)
		assert_eq(card.portrait.get_size(), Vector2(144, 132), "portret w proporcjach okienka")
		assert_eq(card.portrait.resource_path, "res://assets/cards/%s.png" % card.id)


func test_stats_fit_the_roles() -> void:
	var cards: Dictionary[StringName, UnitDefinition] = {}
	for card in SERVANTS.cards:
		cards[card.id] = card
	for card in SERVANTS.cards:
		assert_lte(card.hp, cards[&"zombie_porter"].hp, "tragarz jest najtwardszy")
		assert_lte(card.defense, cards[&"zombie_porter"].defense)
		assert_gte(card.hp, cards[&"pushover"].hp, "duch jest kruchy")
		assert_lte(card.attack_speed, cards[&"pushover"].attack_speed, "ale najzwinniejszy")
	assert_gt(cards[&"goblin_steward"].range, cards[&"diver"].range)
	assert_eq(cards[&"diver"].range, 2, "harpun sięga o pole dalej niż pięść")


func test_majordomus_is_not_a_card() -> void:
	assert_eq(CATALOG.get_cards().size(), 17)
	assert_false(CATALOG.get_cards().has(MAJORDOMUS))
	assert_eq(CATALOG.get_members(SERVANTS), SERVANTS.cards)


func test_models_have_all_clips_and_the_right_way_of_fighting() -> void:
	for unit in _get_models():
		var sprite: AnimatedSprite2D = autofree(unit.battle_model.instantiate())
		var frames := sprite.sprite_frames
		assert_eq([frames.get_frame_count(&"idle"), frames.get_frame_count(&"walk"), frames.get_frame_count(&"attack")], [2, 4, 3])
		assert_false(frames.get_animation_loop(&"attack"))
		assert_eq(sprite.texture_filter, CanvasItem.TEXTURE_FILTER_NEAREST)
		assert_eq(sprite.scale, Vector2.ONE * 3.0, "ten sam rozmiar piksela co u reszty")
		assert_eq(-sprite.offset.x * 2.0, float(frames.get_frame_texture(&"idle", 0).get_width()), "flip_h nie przesuwa stóp")
		assert_eq(unit.projectile != null, unit.id in [&"goblin_steward", &"diver"], unit.display_name)


func test_feet_stand_on_the_pivot_and_nothing_touches_the_frame_edge() -> void:
	for unit in _get_models():
		var sprite: AnimatedSprite2D = autofree(unit.battle_model.instantiate())
		var pivot := Vector2i(-sprite.offset)
		for clip: StringName in [&"idle", &"walk", &"attack"]:
			for i in sprite.sprite_frames.get_frame_count(clip):
				var image := sprite.sprite_frames.get_frame_texture(clip, i).get_image()
				var used := image.get_used_rect()
				var label := "%s %s %d %s" % [unit.id, clip, i, used]
				assert_between(used.end.y - pivot.y, -1, 3, label)
				assert_gt(used.position.x, 0, label)
				assert_gt(used.position.y, 0, label)
				assert_lt(used.end.x, image.get_width(), label)


func test_majordomus_is_a_giant_with_black_and_purple_particles() -> void:
	var total := 0.0
	for card in SERVANTS.cards:
		total += card.model_height
	assert_between(MAJORDOMUS.model_height / (total / SERVANTS.cards.size()), 2.0, 2.6)
	var model: Node = autofree(MAJORDOMUS.battle_model.instantiate())
	assert_eq(model.find_children("*", "CPUParticles2D", true, false).size(), 1)
