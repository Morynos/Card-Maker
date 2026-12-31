extends GutTest
## Joystick i przycisk akcji w pokoju. Dotyk idzie przez [Input], więc działa też emulacja myszy.

const ROOM := preload("res://scenes/room/workshop_room.tscn")
const ALCHEMY := preload("res://data/alchemy/default_alchemy.tres")
const MATCH := preload("res://data/match/default_match.tres")

var room: WorkshopRoom
var _held: Dictionary[int, Vector2] = {}


func before_each() -> void:
	room = ROOM.instantiate()
	room.player = PlayerState.new(ALCHEMY, MATCH.starting_deck)
	room.preview_touch_controls = true
	add_child_autofree(room)
	await wait_physics_frames(2)


func after_each() -> void:
	for index: int in _held.keys():
		_touch(index, _held[index], false)


func _touch(index: int, point: Vector2, pressed: bool) -> void:
	var event := InputEventScreenTouch.new()
	event.index = index
	event.pressed = pressed
	event.position = get_viewport().get_final_transform() * point
	if pressed:
		_held[index] = point
	else:
		_held.erase(index)
	_send(event)


func _drag(index: int, point: Vector2) -> void:
	var event := InputEventScreenDrag.new()
	event.index = index
	event.position = get_viewport().get_final_transform() * point
	_send(event)


func _send(event: InputEvent) -> void:
	Input.parse_input_event(event)
	Input.flush_buffered_events()


## Dowolne miejsce w strefie lewego kciuka.
func _thumb() -> Vector2:
	return room.joystick.get_global_rect().get_center()


func _hold_joystick(offset: Vector2) -> void:
	_touch(0, _thumb(), true)
	_drag(0, _thumb() + offset)


func test_controls_are_hidden_without_a_touchscreen() -> void:
	room.preview_touch_controls = false
	room._refresh_controls()
	assert_eq(room.joystick.is_visible_in_tree(), TouchJoystick.is_wanted())


func test_joystick_moves_the_alchemist_and_release_stops() -> void:
	var before := room.alchemist.position
	_hold_joystick(Vector2(200, 0))
	assert_almost_eq(room.alchemist.stick, Vector2.RIGHT, Vector2(0.001, 0.001))
	await wait_seconds(0.3)
	assert_gt(room.alchemist.position.x, before.x + 5.0)
	assert_eq(room.alchemist.sprite.facing, &"right")
	_touch(0, _thumb() + Vector2(200, 0), false)
	assert_eq(room.alchemist.stick, Vector2.ZERO)
	await wait_physics_frames(15)
	assert_eq(room.alchemist.sprite.anim, &"idle")


func test_joystick_touch_never_reaches_the_floor() -> void:
	watch_signals(room.get_node("%View"))
	_touch(0, _thumb(), true)
	# Palec zjeżdża z joysticka nad podłogę i tam się podnosi.
	_drag(0, room.size / 2.0)
	_touch(0, room.size / 2.0, false)
	assert_signal_not_emitted(room.get_node("%View"), "gui_input")
	assert_false(room.alchemist.is_walking_path())


func test_base_floats_to_the_finger_anywhere_in_the_left_half() -> void:
	var zone := room.joystick.get_global_rect()
	assert_almost_eq(zone.end.x, room.size.x / 2.0, 1.0)
	assert_lt(room.joystick.self_modulate.a, 0.5, "bez palca jest tylko podgląd")
	for part: Vector2 in [Vector2(0.1, 0.15), Vector2(0.9, 0.5), Vector2(0.4, 0.95)]:
		var point := zone.position + zone.size * part
		_touch(0, point, true)
		assert_almost_eq(room.joystick.state.origin + zone.position, point, Vector2(0.01, 0.01))
		assert_eq(room.joystick.self_modulate.a, 1.0)
		assert_eq(room.alchemist.stick, Vector2.ZERO)
		_touch(0, point, false)
	assert_lt(room.joystick.self_modulate.a, 0.5)


func test_right_half_and_menu_do_not_start_the_joystick() -> void:
	for point: Vector2 in [Vector2(room.size.x * 0.75, room.size.y / 2.0), room.menu_button.get_global_rect().get_center()]:
		assert_false(room.joystick.get_global_rect().has_point(point))
		var event := InputEventScreenTouch.new()
		event.pressed = true
		event.position = point
		assert_false(room.joystick._handle(event), str(point))


func test_touch_never_walks_to_a_point() -> void:
	var cauldron := room.get_prop(&"cauldron")
	for point: Vector2 in [
		room.room_to_view(IsoGrid.to_screen(Vector2(8, 5))), room.room_to_view(IsoGrid.to_screen(Vector2(5, 8))),
		room.room_to_view(cauldron.position), room.size * Vector2(0.8, 0.6),
	]:
		_touch(0, point, true)
		_touch(0, point, false)
		assert_false(room.alchemist.is_walking_path(), str(point))


func test_real_mouse_still_walks_next_to_the_joystick() -> void:
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.pressed = true
	event.position = room.room_to_view(IsoGrid.to_screen(Vector2(8, 8)))
	room.get_node("%View").gui_input.emit(event)
	assert_true(room.alchemist.is_walking_path())


func test_joystick_cancels_tap_to_move() -> void:
	watch_signals(room)
	room.go_to_prop(room.get_prop(&"cauldron"))
	_hold_joystick(Vector2(80, 0))
	await wait_physics_frames(3)
	assert_false(room.alchemist.is_walking_path())
	assert_null(room._target)
	_touch(0, _thumb() + Vector2(80, 0), false)
	await wait_physics_frames(3)
	assert_signal_not_emitted(room, "alchemy_requested")


func test_action_button_names_the_near_prop() -> void:
	assert_false(room.action_button.visible, "na środku pokoju nic nie ma w zasięgu")
	var names := {&"cauldron": "Kocioł", &"deck": "Stół", &"supplies": "Skrzynie", &"exit": "Wyjdź", &"bed": "Śpij"}
	for action: StringName in names:
		var prop := room.get_prop(action)
		room.alchemist.tile = room.navigation.find_path_to_edge(WorkshopRoom.START_TILE, prop.get_blocked_rect())[-1]
		await wait_physics_frames(3)
		assert_true(room.action_button.visible, names[action])
		assert_eq(room.action_button.text, names[action])


func test_second_finger_uses_the_prop_once_while_the_joystick_is_held() -> void:
	var cauldron := room.get_prop(&"cauldron")
	room.alchemist.tile = room.navigation.find_path_to_edge(WorkshopRoom.START_TILE, cauldron.get_blocked_rect())[-1]
	await wait_physics_frames(3)
	watch_signals(room)
	_hold_joystick(Vector2(0, 30))
	_touch(1, room.action_button.get_global_rect().get_center(), true)
	assert_signal_emit_count(room, "alchemy_requested", 1)


func test_first_finger_on_the_button_is_not_counted_twice() -> void:
	var cauldron := room.get_prop(&"cauldron")
	room.alchemist.tile = room.navigation.find_path_to_edge(WorkshopRoom.START_TILE, cauldron.get_blocked_rect())[-1]
	await wait_physics_frames(3)
	watch_signals(room)
	var point := room.action_button.get_global_rect().get_center()
	_touch(0, point, true)
	_touch(0, point, false)
	assert_signal_emit_count(room, "alchemy_requested", 1)
	assert_false(room.alchemist.is_walking_path())


func test_open_panel_hides_controls_and_drops_the_knob() -> void:
	_hold_joystick(Vector2(80, 0))
	room._activate(&"supplies")
	assert_false(room.joystick.is_visible_in_tree())
	assert_false(room.joystick.state.is_held())
	assert_eq(room.alchemist.stick, Vector2.ZERO)
	room.panel.close()
	assert_true(room.joystick.is_visible_in_tree())
	await wait_process_frames(2)
