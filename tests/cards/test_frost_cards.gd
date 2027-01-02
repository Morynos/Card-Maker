extends GutTest
## Karty Lodowych: dane z projektu, modele na planszę i brak opisów fabularnych na wszystkich kartach.

const CATALOG := preload("res://data/cards/all_cards.tres")
const FROST := preload("res://data/cards/frost.tres")
const SUCCUBI := preload("res://data/cards/succubi.tres")
const FROST_SUCCUBUS := preload("res://data/units/succubi/succubus_frost.tres")
const Rarity := UnitDefinition.Rarity


func _get_card(id: StringName) -> UnitDefinition:
	return FROST.cards.filter(func(c: UnitDefinition) -> bool: return c.id == id)[0]


func _find_files(folder: String, extension: String) -> Array[String]:
	var files: Array[String] = []
	for file in DirAccess.get_files_at(folder):
		if file.ends_with(extension):
			files.append(folder.path_join(file))
	for child in DirAccess.get_directories_at(folder):
		files.append_array(_find_files(folder.path_join(child), extension))
	return files


func test_no_card_has_a_flavor_description() -> void:
	var units := _find_files("res://data/units", ".tres")
	assert_gte(units.size(), 11)
	for path in units:
		assert_false(FileAccess.get_file_as_string(path).contains("flavor"), path)
		var definition := load(path) as UnitDefinition
		if definition:
			for property in definition.get_property_list():
				assert_false(String(property.name).contains("flavor"), path)
	for path in _find_files("res://scenes", ".tscn"):
		assert_false(FileAccess.get_file_as_string(path).contains("Flavor"), path)


func test_frost_cards_match_the_design() -> void:
	var expected := {
		&"frost_elemental": ["Żywiołak Lodu", Rarity.COMMON, ["Lodowy"], "Obrońca"],
		&"frost_wolf": ["Mroźny Wilk", Rarity.COMMON, ["Lodowy"], "Bestia"],
		&"frost_goblin_eskimo": ["Goblin Eskimos", Rarity.RARE, ["Lodowy", "Goblin"], "Konstruktor"],
		&"frost_witch": ["Wiedźma Mrozu", Rarity.EPIC, ["Lodowy"], "Mag"],
		&"frost_king": ["Król Lodu", Rarity.LEGENDARY, ["Lodowy", "Nieumarły"], "Fighter"],
	}
	assert_eq(FROST.cards.size(), 5)
	for id: StringName in expected:
		var card := _get_card(id)
		var races := card.get_races().map(func(r: StringName) -> String: return r)
		assert_eq([card.display_name, card.rarity, races, card.unit_class], expected[id])
		assert_gt(card.defense, 0)
		assert_eq(card.portrait.get_size(), Vector2(144, 132), "portret w proporcjach okienka")
		assert_eq(card.portrait.resource_path, "res://assets/cards/%s.png" % id)


func test_stats_fit_the_roles() -> void:
	var commons := CATALOG.get_cards().filter(func(c: UnitDefinition) -> bool: return c.rarity == Rarity.COMMON)
	var elemental := _get_card(&"frost_elemental")
	var wolf := _get_card(&"frost_wolf")
	for card: UnitDefinition in commons:
		if card != elemental:
			assert_gt(elemental.hp, card.hp, "Żywiołak ma najwięcej HP z pospolitych")
			assert_gt(elemental.defense, card.defense)
		if card != wolf:
			assert_gt(wolf.attack_speed, card.attack_speed, "Wilk bije najszybciej")
	assert_gt(wolf.atk, elemental.atk)


func test_models_have_all_clips_and_the_right_way_of_fighting() -> void:
	var melee: Array[StringName] = [&"frost_elemental", &"frost_wolf", &"frost_king"]
	for card in FROST.cards:
		var sprite: AnimatedSprite2D = autofree(card.battle_model.instantiate())
		var frames := sprite.sprite_frames
		assert_eq([frames.get_frame_count(&"idle"), frames.get_frame_count(&"walk"), frames.get_frame_count(&"attack")], [2, 4, 3])
		assert_false(frames.get_animation_loop(&"attack"))
		assert_eq(sprite.texture_filter, CanvasItem.TEXTURE_FILTER_NEAREST)
		assert_eq(sprite.scale.x, roundf(sprite.scale.x), "całkowite powiększenie")
		assert_eq(card.projectile == null, card.id in melee, card.display_name)
		assert_eq(card.range == 1, card.id in melee)


## Stopy w każdej klatce stoją przy pivocie, więc sortowanie po Y i cień się zgadzają.
func test_feet_stand_on_the_pivot_and_nothing_touches_the_frame_edge() -> void:
	for card in FROST.cards:
		var sprite: AnimatedSprite2D = autofree(card.battle_model.instantiate())
		var pivot := Vector2i(-sprite.offset)
		for clip: StringName in [&"idle", &"walk", &"attack"]:
			for i in sprite.sprite_frames.get_frame_count(clip):
				var image := sprite.sprite_frames.get_frame_texture(clip, i).get_image()
				var used := image.get_used_rect()
				var label := "%s %s %d %s" % [card.id, clip, i, used]
				assert_between(used.end.y - pivot.y, -1, 3, label)
				assert_gt(used.position.x, 0, label)
				assert_gt(used.position.y, 0, label)


func test_catalog_shares_the_frost_succubus_between_both_sets() -> void:
	assert_eq(CATALOG.get_cards().size(), 11)
	assert_eq(CATALOG.get_members(SUCCUBI), SUCCUBI.cards)
	var frost := CATALOG.get_members(FROST)
	assert_eq(frost.size(), 6)
	assert_true(frost.has(FROST_SUCCUBUS))
	assert_eq(CATALOG.get_collections_of(FROST_SUCCUBUS), [SUCCUBI, FROST] as Array[CardCollection])
	assert_eq(CATALOG.get_collections_of(_get_card(&"frost_wolf")), [FROST] as Array[CardCollection])
