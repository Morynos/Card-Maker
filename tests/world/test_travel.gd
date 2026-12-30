extends GutTest
## Przejście Baza ↔ Las: ściemnianie, miejsce postaci po obu stronach drzwi i wspólny stan.

const GAME := preload("res://scenes/game/game.tscn")

var game: Game


func before_each() -> void:
	game = add_child_autofree(GAME.instantiate())


func _go_to_forest() -> ForestBiome:
	(game.screen as WorkshopRoom).use_prop((game.screen as WorldScreen).get_prop(&"exit"))
	await wait_until(func() -> bool: return game.screen is ForestBiome, 3.0)
	return game.screen as ForestBiome


func test_door_leads_to_the_hut_in_the_forest_and_back() -> void:
	var room: WorkshopRoom = game.screen
	var forest := await _go_to_forest()
	assert_not_null(forest)
	assert_true(forest._fade.visible, "las zaczyna od czerni")
	assert_eq(forest._fade.modulate.a, 1.0)
	assert_true(forest.is_fading)
	assert_false(is_instance_valid(room) and room.is_inside_tree())
	assert_almost_eq(forest.alchemist.tile, forest.get_door_tile(), Vector2(0.01, 0.01))
	await wait_until(func() -> bool: return not forest.is_fading, 3.0)
	assert_true(forest.alchemist.is_physics_processing())
	assert_false(forest._fade.visible)
	assert_true(forest.hut.is_near, "stoi przy drzwiach")

	forest.use_prop(forest.hut)
	await wait_until(func() -> bool: return game.screen is WorkshopRoom, 3.0)
	var back: WorkshopRoom = game.screen
	assert_eq(back.start_at, &"exit")
	assert_true(back.is_fading, "chata też się rozjaśnia")
	var door := back.get_prop(&"exit").get_blocked_rect()
	assert_almost_eq(back.alchemist.tile.x, door.get_center().x, 0.01)
	assert_between(back.alchemist.tile.y, door.end.y, door.end.y + 0.5, "tuż przy drzwiach")
	await wait_until(func() -> bool: return not back.is_fading, 3.0)
	assert_true(back.alchemist.is_physics_processing())
	await wait_process_frames(2)
	assert_no_new_orphans()


func test_phase_of_the_day_goes_with_the_player() -> void:
	game.player.day_cycle.advance_to(DayCycle.Phase.NIGHT)
	var forest := await _go_to_forest()
	assert_eq(forest.player, game.player)
	assert_eq(forest.lighting.color, forest.lighting.night_color)
	assert_eq(forest.day_indicator.label.text, "Dzień 1 — Noc")


func test_both_places_share_the_player_and_the_controls() -> void:
	var room: WorldScreen = game.screen
	var scripts := func(place: WorldScreen) -> Array:
		return [place.alchemist, place.joystick, place.action_button, place.day_indicator, place.camera].map(
			func(node: Node) -> String: return "%s %s" % [node.scene_file_path, node.get_script()]
		)
	var in_room: Array = scripts.call(room)
	var forest := await _go_to_forest()
	assert_eq(scripts.call(forest), in_room)
