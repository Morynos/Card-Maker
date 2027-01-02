extends GutTest
## Pokój: chodzenie, kolizje i akcje sprzętów.

const ROOM := preload("res://scenes/room/workshop_room.tscn")
const ALCHEMY := preload("res://data/alchemy/default_alchemy.tres")
const MATCH := preload("res://data/match/default_match.tres")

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


func test_alchemist_has_idle_and_walk_in_four_directions() -> void:
	var sprite := room.alchemist.sprite
	assert_eq(sprite.sprite_frames.get_animation_names().size(), 8)
	for facing in RoomAlchemist.FACINGS:
		assert_true(sprite.direction_names().has(facing), facing)
		assert_eq(sprite.sprite_frames.get_frame_count("idle_%s" % facing), 2)
		assert_eq(sprite.sprite_frames.get_frame_count("walk_%s" % facing), 4)


func test_alchemist_is_sharp_and_stands_on_its_feet() -> void:
	var sprite := room.alchemist.sprite
	assert_eq(sprite.texture_filter, CanvasItem.TEXTURE_FILTER_NEAREST)
	assert_eq(sprite.scale, Vector2(2, 2), "tylko całkowite powiększenie daje równe piksele")
	for clip in sprite.sprite_frames.get_animation_names():
		for frame in sprite.sprite_frames.get_frame_count(clip):
			var image := sprite.sprite_frames.get_frame_texture(clip, frame).get_image()
			var lowest := 0
			for y in image.get_height():
				for x in image.get_width():
					var alpha := image.get_pixel(x, y).a
					if alpha == 1.0:
						lowest = y + 1
					else:
						# Poza postacią jest tylko płaski cień, bez wygładzonych krawędzi.
						assert_true(alpha == 0.0 or is_equal_approx(alpha, 84.0 / 255.0), "%s %d" % [clip, frame])
			assert_almost_eq(lowest + sprite.offset.y, 0.0, 1.0, "stopy w punkcie Y-sortu: %s %d" % [clip, frame])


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
		room.snap_camera()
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
	assert_eq(room.alchemist.sprite.facing, &"down")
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
	assert_eq(room.alchemist.sprite.facing, &"left")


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
	assert_eq(room.alchemist.sprite.facing, &"right")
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


func test_table_opens_the_card_collection() -> void:
	room.use_prop(room.get_prop(&"deck"))
	assert_true(room.collection.visible)
	assert_false(room.alchemist.is_physics_processing(), "kolekcja wstrzymuje chodzenie")
	var cancel := InputEventAction.new()
	cancel.action = &"ui_cancel"
	cancel.pressed = true
	room.collection.show_card(room.collection.catalog.get_cards()[0])
	room._unhandled_key_input(cancel)
	assert_true(room.collection.visible, "najpierw powrót z podglądu do siatki")
	room._unhandled_key_input(cancel)
	assert_false(room.collection.visible)
	assert_true(room.alchemist.is_physics_processing())


func test_deck_and_supplies_open_previews() -> void:
	room._activate(&"deck")
	room.collection.get_node("%DeckButton").pressed.emit()
	assert_false(room.collection.visible)
	assert_true(room.panel.visible)
	assert_eq(room.panel.find_children("*", "MonsterCard", true, false).size(), room.player.deck.size())
	assert_false(room.alchemist.is_physics_processing(), "okienko wstrzymuje chodzenie")
	room.panel.close()
	assert_true(room.alchemist.is_physics_processing())
	room._activate(&"supplies")
	var buttons := room.panel.find_children("*", "AlchemyItemButton", true, false)
	assert_eq(buttons.size(), ALCHEMY.ingredients.size() + 1, "składniki i Papier")
	await wait_process_frames(2)


func test_door_goes_dark_before_leaving_for_the_forest() -> void:
	var darkness: Array[float] = []
	room.forest_requested.connect(func() -> void: darkness.append(room._fade.modulate.a))
	room.use_prop(room.get_prop(&"exit"))
	assert_true(room.is_fading)
	assert_false(room.alchemist.is_physics_processing(), "postać nie chodzi podczas ściemniania")
	assert_eq(darkness.size(), 0)
	await wait_for_signal(room.forest_requested, 2.0)
	assert_eq(darkness, [1.0] as Array[float])
