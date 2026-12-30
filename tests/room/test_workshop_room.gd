extends GutTest
## Pokój: chodzenie, kolizje i akcje sprzętów.

const ROOM := preload("res://scenes/room/workshop_room.tscn")
const ALCHEMY := preload("res://data/alchemy/default_alchemy.tres")
const MATCH := preload("res://data/match/default_match.tres")
const DIRECTIONS: Array[String] = ["s", "se", "e", "ne", "n", "nw", "w", "sw"]

var room: WorkshopRoom


func before_each() -> void:
	room = ROOM.instantiate()
	room.player = PlayerState.new(ALCHEMY, MATCH.starting_deck)
	add_child_autofree(room)


func after_each() -> void:
	for action: StringName in [&"move_left", &"move_right", &"move_up", &"move_down"]:
		Input.action_release(action)


func _walk_until_done() -> void:
	await wait_until(func() -> bool: return not room.alchemist.is_walking_path(), 8.0)


func _hold(action: StringName, seconds: float) -> void:
	Input.action_press(action)
	await wait_seconds(seconds)
	Input.action_release(action)


func test_alchemist_has_idle_and_walk_in_eight_directions() -> void:
	var frames := room.alchemist.sprite.sprite_frames
	for direction in DIRECTIONS:
		for anim: String in ["idle", "walk"]:
			assert_eq(frames.get_frame_count("%s_%s" % [anim, direction]), 8)


func test_props_and_alchemist_are_y_sorted_together() -> void:
	var container: Node2D = room.get_node("%YSort")
	assert_true(container.y_sort_enabled)
	assert_eq(room.alchemist.get_parent(), container)
	assert_eq(room.props.size(), 5)


func test_every_prop_can_be_reached_from_every_other() -> void:
	for from in room.props:
		var start := room.navigation.find_path_to_edge(WorkshopRoom.START_TILE, from.get_blocked_rect())
		assert_false(start.is_empty(), from.title)
		for to in room.props:
			assert_false(room.navigation.find_path_to_edge(start[-1], to.get_blocked_rect()).is_empty())


func test_alchemist_can_walk_around_the_table() -> void:
	var edge := room.get_prop(&"deck").get_blocked_rect().grow(WorkshopRoom.PATH_MARGIN + 0.1)
	for corner: Vector2 in [
		edge.position, Vector2(edge.end.x, edge.position.y), edge.end, Vector2(edge.position.x, edge.end.y),
	]:
		assert_true(room.navigation.is_walkable(corner), str(corner))


func test_cauldron_and_bed_are_free_on_every_side_away_from_the_walls() -> void:
	var margin := WorkshopRoom.PATH_MARGIN + 0.1
	var cauldron := room.get_prop(&"cauldron").get_blocked_rect().grow(margin)
	var bed := room.get_prop(&"bed").get_blocked_rect().grow(margin)
	for spot: Vector2 in [
		Vector2(cauldron.end.x, cauldron.get_center().y), Vector2(cauldron.get_center().x, cauldron.position.y),
		Vector2(cauldron.get_center().x, cauldron.end.y), Vector2(bed.position.x, bed.get_center().y),
		Vector2(bed.get_center().x, bed.end.y),
	]:
		assert_true(room.navigation.is_walkable(spot), str(spot))


func test_alchemist_sorts_behind_and_in_front_of_furniture() -> void:
	var container: Node2D = room.get_node("%YSort")
	for furniture: RoomFurniture in container.get_children().filter(
		func(node: Node) -> bool: return node is RoomFurniture and node.z_index == 0
	):
		var edge := furniture.get_blocked_rect().grow(WorkshopRoom.PATH_MARGIN)
		var center := edge.get_center()
		for behind: Vector2 in [Vector2(center.x, edge.position.y), Vector2(edge.position.x, center.y)]:
			if room.navigation.is_walkable(behind + (behind - center) * 0.01):
				assert_lt(IsoGrid.to_screen(behind).y, furniture.position.y, "za: %s" % furniture.name)
		for front: Vector2 in [Vector2(center.x, edge.end.y), Vector2(edge.end.x, center.y)]:
			if room.navigation.is_walkable(front + (front - center) * 0.01):
				assert_gt(IsoGrid.to_screen(front).y, furniture.position.y, "przed: %s" % furniture.name)


func test_camera_follows_the_alchemist_and_stays_in_the_room() -> void:
	# Okno testów bez ekranu jest kwadratowe; bierzemy kadr gry.
	room.set_anchors_preset(Control.PRESET_TOP_LEFT)
	room.size = Vector2(1280, 720)
	await wait_process_frames(3)
	var camera := room.camera
	var bounds := Rect2(camera.limit_left, camera.limit_top, 0, 0)
	bounds.end = Vector2(camera.limit_right, camera.limit_bottom)
	assert_true(bounds.encloses(Rect2(room._background.position, room._background.texture.get_size())))
	var tops: Array[float] = []
	for tile: Vector2 in [Vector2(1, 1), Vector2(11, 11)]:
		room.alchemist.tile = tile
		await wait_process_frames(2)
		camera.snap_to_target()
		await wait_process_frames(2)
		var point := room.room_to_view(room.alchemist.position)
		assert_true(Rect2(Vector2.ZERO, room.size).has_point(point), "postać w kadrze: %s" % point)
		assert_almost_eq(room.view_to_room(point), room.alchemist.position, Vector2(0.1, 0.1))
		tops.append(room.view_to_room(Vector2.ZERO).y)
	assert_gt(tops[1], tops[0] + 20.0, "kadr przesunął się za postacią")


func test_floor_click_walks_there() -> void:
	var goal := WorkshopRoom.START_TILE + Vector2(1.5, 1.5)
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.pressed = true
	event.position = room.room_to_view(IsoGrid.to_screen(goal))
	room.get_node("%View").gui_input.emit(event)
	assert_true(room.alchemist.is_walking_path())
	await wait_physics_frames(5)
	assert_eq(room.alchemist.sprite.anim, &"walk")
	assert_eq(room.alchemist.sprite.facing, &"s")
	await _walk_until_done()
	assert_almost_eq(room.alchemist.tile, goal, Vector2(0.1, 0.1))


func test_prop_click_walks_to_its_edge_before_the_action() -> void:
	watch_signals(room)
	var cauldron := room.get_prop(&"cauldron")
	room.click(cauldron.position)
	assert_true(cauldron.highlighted)
	assert_signal_not_emitted(room, "alchemy_requested")
	await wait_for_signal(room.alchemy_requested, 8.0)
	assert_signal_emit_count(room, "alchemy_requested", 1)
	assert_almost_eq(room.alchemist.tile.x, cauldron.get_blocked_rect().end.x + WorkshopRoom.PATH_MARGIN, 0.1)
	assert_true(cauldron.is_near)
	assert_eq(room.alchemist.sprite.facing, &"nw")


func test_new_destination_cancels_the_action() -> void:
	watch_signals(room)
	room.go_to_prop(room.get_prop(&"cauldron"))
	room.go_to_tile(Vector2(6, 6))
	await _walk_until_done()
	assert_signal_not_emitted(room, "alchemy_requested")


func test_keys_interrupt_walking_and_move_in_screen_directions() -> void:
	watch_signals(room)
	room.go_to_prop(room.get_prop(&"cauldron"))
	var before := room.alchemist.position
	await _hold(&"move_right", 0.3)
	assert_gt(room.alchemist.position.x, before.x + 5.0)
	assert_almost_eq(room.alchemist.position.y, before.y, 1.0)
	assert_eq(room.alchemist.sprite.facing, &"e")
	assert_false(room.alchemist.is_walking_path())
	await wait_physics_frames(15)
	assert_eq(room.alchemist.sprite.anim, &"idle")
	assert_signal_not_emitted(room, "alchemy_requested")


func test_walls_and_furniture_stop_the_alchemist() -> void:
	room.alchemist.tile = WorkshopRoom.ROOM_SIZE - Vector2(0.6, 0.6)
	await _hold(&"move_down", 0.6)
	var inside := Rect2(Vector2.ZERO, WorkshopRoom.ROOM_SIZE)
	assert_true(inside.has_point(room.alchemist.tile), str(room.alchemist.tile))
	var table := room.get_prop(&"deck").get_blocked_rect()
	room.alchemist.tile = table.get_center() + Vector2(1.4, 1.4)
	await _hold(&"move_up", 0.6)
	assert_false(table.has_point(room.alchemist.tile), str(room.alchemist.tile))


func test_deck_and_supplies_open_previews() -> void:
	room._activate(&"deck")
	assert_true(room.panel.visible)
	assert_eq(room.panel.find_children("*", "MonsterCard", true, false).size(), room.player.deck.size())
	assert_false(room.alchemist.is_physics_processing(), "okienko wstrzymuje chodzenie")
	room.panel.close()
	assert_true(room.alchemist.is_physics_processing())
	room._activate(&"supplies")
	var buttons := room.panel.find_children("*", "AlchemyItemButton", true, false)
	assert_eq(buttons.size(), ALCHEMY.ingredients.size() + 1, "składniki i Papier")
	await wait_process_frames(2)


func test_door_offers_fight_and_expedition() -> void:
	watch_signals(room)
	room._activate(&"exit")
	var row := room.panel.get_content().get_node("Row")
	row.get_node("Expedition").pressed.emit()
	assert_gt(room.player.inventory.get_count(ALCHEMY.paper), 0)
	assert_string_contains(room.panel.get_content().get_node("Message").text, "przyniosła")
	row.get_node("Fight").pressed.emit()
	assert_signal_emitted(room, "fight_requested")
	room.player.deck.reset([])
	room._activate(&"exit")
	assert_true(room.panel.get_content().get_node("Row/Fight").disabled, "pusta talia")
	await wait_process_frames(2)
