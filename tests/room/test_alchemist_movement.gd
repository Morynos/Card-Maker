extends GutTest
## Płynność ruchu: rozpędzanie, hamowanie, analogowy joystick, kierunki i kamera.

const ROOM := preload("res://scenes/room/workshop_room.tscn")
const ALCHEMY := preload("res://data/alchemy/default_alchemy.tres")
const MATCH := preload("res://data/match/default_match.tres")
const STEP := 1.0 / 60.0

var room: WorkshopRoom
var alchemist: RoomAlchemist


## Daje znać, gdy wszystkie inne węzły skończyły już swoją klatkę.
class FrameProbe:
	extends Node

	signal frame_processed

	func _init() -> void:
		process_priority = 1000

	func _process(_delta: float) -> void:
		frame_processed.emit()


func before_each() -> void:
	room = ROOM.instantiate()
	room.player = PlayerState.new(ALCHEMY, MATCH.starting_deck)
	add_child_autofree(room)
	alchemist = room.alchemist
	# Fizykę wołamy ręcznie, więc wynik nie zależy od tempa klatek.
	alchemist.set_physics_process(false)


func _get_speed() -> float:
	return alchemist.velocity.length()


## `move_and_slide` bierze krok fizyki tylko wtedy, gdy woła się go w klatce fizyki.
func _enter_physics_frame() -> void:
	await wait_physics_frames(1)
	assert_true(Engine.is_in_physics_frame())


func _step(count := 1) -> void:
	for i in count:
		alchemist._physics_process(STEP)


func test_velocity_reaches_full_speed_and_stops_almost_at_once() -> void:
	var target := RoomAlchemist.get_walk_velocity(Vector2.RIGHT)
	var current := Vector2.ZERO
	var steps := 0
	while current != target and steps < 100:
		current = RoomAlchemist.approach_velocity(current, target, STEP)
		assert_lte(current.length(), target.length())
		steps += 1
	assert_between(steps * STEP, 0.05, 0.07, "rozpędzanie")
	steps = 0
	while current != Vector2.ZERO and steps < 100:
		current = RoomAlchemist.approach_velocity(current, Vector2.ZERO, STEP)
		steps += 1
	assert_between(steps * STEP, 0.03, 0.07, "hamowanie")


func test_turning_back_keeps_the_speed_and_the_walk() -> void:
	await _enter_physics_frame()
	alchemist.stick = Vector2.RIGHT
	_step(20)
	alchemist.stick = Vector2.LEFT
	for i in 10:
		_step()
		assert_almost_eq(alchemist.velocity.x, -RoomAlchemist.SPEED, 0.01)
		assert_eq(alchemist.sprite.anim, &"walk", "nawrót nie przechodzi przez postój")


func test_direction_change_keeps_the_walk_frame() -> void:
	await _enter_physics_frame()
	var sprite := alchemist.sprite
	sprite.set_process(false)
	alchemist.stick = Vector2.RIGHT
	_step(10)
	assert_eq(sprite.animation, &"walk_right")
	for frame in sprite.sprite_frames.get_frame_count(&"walk_right"):
		for facing: StringName in [&"down", &"left", &"up", &"right"]:
			sprite.set_frame_and_progress(frame, 0.4)
			alchemist._set_facing(facing)
			assert_eq(sprite.animation, StringName("walk_%s" % facing))
			assert_eq(sprite.frame, frame)
			assert_almost_eq(sprite.frame_progress, 0.4, 0.001)
	# To samo przy prawdziwym skręcie gałką.
	sprite.set_frame_and_progress(3, 0.4)
	alchemist.stick = Vector2.from_angle(PI / 3.0 + 0.1)
	_step(5)
	assert_eq(sprite.animation, &"walk_down")
	assert_eq(sprite.frame, 3)
	assert_almost_eq(sprite.frame_progress, 0.4, 0.001)


func test_alchemist_accelerates_and_brakes() -> void:
	await _enter_physics_frame()
	alchemist.stick = Vector2.RIGHT
	_step(4)
	assert_almost_eq(_get_speed(), RoomAlchemist.SPEED, 0.01)
	alchemist.stick = Vector2.ZERO
	var from := alchemist.position
	_step(4)
	assert_eq(alchemist.velocity, Vector2.ZERO)
	assert_lt(alchemist.position.distance_to(from), 4.0, "nie ślizga się po puszczeniu gałki")
	assert_eq(alchemist.sprite.anim, &"idle")


func test_joystick_tilt_sets_the_speed() -> void:
	var state := JoystickState.new(100.0, TouchJoystick.DEADZONE)
	state.press(0, Vector2.ZERO)
	var speeds: Array[float] = []
	for tilt: float in [8.0, 30.0, 60.0, 100.0, 400.0]:
		state.drag(0, Vector2(tilt, 0))
		speeds.append(RoomAlchemist.get_walk_velocity(state.vector).length())
	assert_eq(speeds[0], 0.0, "martwa strefa")
	assert_between(speeds[1], RoomAlchemist.WALK_THRESHOLD, RoomAlchemist.SPEED * 0.6, "lekko = spacer")
	assert_gt(speeds[2], speeds[1])
	assert_almost_eq(speeds[3], RoomAlchemist.SPEED, 0.001)
	assert_almost_eq(speeds[4], RoomAlchemist.SPEED, 0.001, "poza podstawą nie szybciej")


func test_walk_animation_keeps_pace_with_the_movement() -> void:
	await _enter_physics_frame()
	var scales: Array[float] = []
	for tilt: float in [0.3, 1.0]:
		alchemist.stick = Vector2.RIGHT * tilt
		_step(30)
		assert_eq(alchemist.sprite.anim, &"walk")
		assert_almost_eq(alchemist.sprite.speed_scale, _get_speed() / RoomAlchemist.SPEED, 0.01)
		scales.append(alchemist.sprite.speed_scale)
	assert_gt(scales[1], scales[0] * 1.5)


func test_movement_follows_the_thumb_exactly() -> void:
	for i in 16:
		var direction := Vector2.from_angle(TAU * i / 16.0)
		var walk := RoomAlchemist.get_walk_velocity(direction)
		assert_almost_eq(walk.normalized(), direction, Vector2(0.001, 0.001))
		assert_between(walk.length() / RoomAlchemist.SPEED, 0.849, 1.001)
	assert_almost_eq(RoomAlchemist.get_walk_velocity(Vector2.DOWN).y, RoomAlchemist.SPEED * 0.85, 0.01)


func test_facing_does_not_flicker_on_the_border() -> void:
	var border := RoomAlchemist.FACING_STEP / 2.0
	var facing := &"right"
	# Drżenie kciuka o 12 stopni w obie strony.
	for i in 40:
		facing = RoomAlchemist.pick_facing(border + (0.21 if i % 2 else -0.21), facing)
		assert_eq(facing, &"right")
	facing = RoomAlchemist.pick_facing(border + 0.26, facing)
	assert_eq(facing, &"down")
	assert_eq(RoomAlchemist.pick_facing(border - 0.21, facing), &"down", "powrót też ma zapas")


func test_facing_covers_four_directions() -> void:
	for expected: Array in [
		[Vector2.RIGHT, &"right"], [Vector2.DOWN, &"down"], [Vector2.LEFT, &"left"], [Vector2.UP, &"up"],
	]:
		for current in RoomAlchemist.FACINGS:
			for tilt: float in [-0.5, 0.0, 0.5]:
				assert_eq(RoomAlchemist.pick_facing(expected[0].angle() + tilt, current), expected[1])


func test_diagonal_keeps_the_facing_but_moves_diagonally() -> void:
	await _enter_physics_frame()
	for straight: Vector2 in [Vector2.RIGHT, Vector2.DOWN]:
		alchemist.tile = Vector2(6.0, 6.0)
		alchemist.stick = straight
		_step()
		var facing := alchemist.sprite.facing
		alchemist.stick = Vector2(1, 1).normalized()
		for i in 10:
			_step()
			assert_eq(alchemist.sprite.facing, facing, "na skosie rysunek się nie przełącza")
		assert_almost_eq(alchemist.velocity.normalized(), alchemist.stick, Vector2(0.01, 0.01))


func test_turning_back_does_not_flash_other_directions() -> void:
	await _enter_physics_frame()
	alchemist.stick = Vector2.RIGHT
	_step(10)
	assert_eq(alchemist.sprite.facing, &"right")
	alchemist.stick = Vector2.LEFT
	for i in 10:
		_step()
		assert_eq(alchemist.sprite.facing, &"left")


func test_body_is_round_and_slides_along_walls_and_furniture() -> void:
	await _enter_physics_frame()
	var shape: Shape2D = alchemist.get_node("Collision").shape
	assert_true(shape is CircleShape2D)
	assert_lt(shape.radius, 6.0)
	assert_eq(alchemist.motion_mode, CharacterBody2D.MOTION_MODE_FLOATING)
	# W górę ekranu, prosto na prawą ścianę: postać zsuwa się po niej, zamiast stanąć.
	alchemist.tile = Vector2(5.0, 0.6)
	alchemist.stick = Vector2.UP
	_step(40)
	assert_lt(alchemist.tile.x, 4.2, "ślizga się po ścianie")
	assert_almost_eq(_get_speed(), IsoGrid.to_screen(Vector2(IsoGrid.to_tile(RoomAlchemist.get_walk_velocity(Vector2.UP)).x, 0)).length(), 1.0, "tyle, ile ruchu idzie wzdłuż ściany")
	assert_gt(alchemist.tile.y, 0.2)
	# Tak samo mija róg stołu.
	var table := room.get_prop(&"deck").get_blocked_rect()
	alchemist.tile = Vector2(table.end.x - 0.3, table.end.y + 0.6)
	_step(120)
	assert_lt(alchemist.tile.x + alchemist.tile.y, table.position.x + table.end.y, "obszedł róg stołu")


func test_pushing_straight_into_a_wall_does_not_walk_in_place() -> void:
	await _enter_physics_frame()
	alchemist.tile = Vector2(5.0, 0.6)
	alchemist.stick = IsoGrid.to_screen(Vector2.UP).normalized()
	_step(60)
	assert_eq(alchemist.sprite.anim, &"idle")


func test_path_reaches_full_speed_and_ends_exactly_on_the_goal() -> void:
	await _enter_physics_frame()
	var goal := WorkshopRoom.START_TILE + Vector2(1.5, 1.5)
	watch_signals(alchemist)
	alchemist.walk(PackedVector2Array([goal]))
	var fastest := 0.0
	for i in 200:
		if not alchemist.is_walking_path():
			break
		fastest = maxf(fastest, _get_speed())
		_step()
	assert_signal_emit_count(alchemist, "arrived", 1)
	assert_almost_eq(fastest, RoomAlchemist.get_top_speed(Vector2.DOWN), 0.01)
	assert_eq(alchemist.velocity, Vector2.ZERO)
	assert_almost_eq(alchemist.tile, goal, Vector2(0.01, 0.01))


func test_engine_interpolates_the_movement_and_the_camera() -> void:
	assert_true(ProjectSettings.get_setting("physics/common/physics_interpolation"))
	assert_true(get_tree().physics_interpolation)
	for node: Node in [alchemist, room.camera]:
		assert_eq(node.physics_interpolation_mode, Node.PHYSICS_INTERPOLATION_MODE_INHERIT)
	assert_eq(room.camera.process_callback, Camera2D.CAMERA2D_PROCESS_PHYSICS)
	assert_false(room.get_node("%View").get_child(0).snap_2d_transforms_to_pixel)


func test_position_is_never_rounded() -> void:
	await _enter_physics_frame()
	alchemist.tile = Vector2(6.0, 6.0)
	alchemist.stick = Vector2.from_angle(0.3)
	_step(10)
	var before := alchemist.position
	_step(20)
	var expected := RoomAlchemist.get_walk_velocity(alchemist.stick) * get_physics_process_delta_time() * 20
	assert_almost_eq(alchemist.position - before, expected, Vector2(0.01, 0.01))
	assert_eq(alchemist.sprite.position, Vector2.ZERO)


func test_camera_keeps_the_alchemist_still_on_the_screen() -> void:
	room.set_anchors_preset(Control.PRESET_TOP_LEFT)
	room.size = Vector2(640, 360)
	await wait_process_frames(3)
	alchemist.tile = Vector2(3.0, 9.0)
	room.snap_camera()
	alchemist.stick = Vector2.RIGHT
	alchemist.set_physics_process(true)
	await wait_physics_frames(60)
	var places: Array[float] = []
	# Kamera rusza się w trakcie klatki, więc mierzymy po niej: wcześniej kadr byłby
	# z poprzedniej klatki, a ułamek interpolacji już z bieżącej.
	var probe := FrameProbe.new()
	add_child_autoqfree(probe)
	for i in 40:
		await probe.frame_processed
		# Tu silnik rysuje postać: między poprzednim a ostatnim krokiem fizyki.
		var back := alchemist.velocity * get_physics_process_delta_time()
		var drawn := alchemist.position - back * (1.0 - Engine.get_physics_interpolation_fraction())
		places.append((alchemist.get_viewport().canvas_transform * drawn).x)
	assert_eq(alchemist.velocity.x, RoomAlchemist.SPEED)
	assert_almost_eq(places.max(), places.min(), 0.1, "postać nie drga względem kadru")


func test_door_does_not_stop_the_alchemist_sliding_along_the_wall() -> void:
	await _enter_physics_frame()
	alchemist.tile = Vector2(6.0, 0.6)
	alchemist.stick = Vector2.RIGHT
	_step(120)
	assert_gt(alchemist.tile.x, 9.3, "minął próg drzwi")


func test_walking_straight_at_a_corner_slides_around_it() -> void:
	await _enter_physics_frame()
	var table := room.get_prop(&"deck").get_blocked_rect()
	for shift: float in [-0.06, 0.06]:
		alchemist.tile = table.end + Vector2(0.5 + shift, 0.5 - shift)
		alchemist.stick = Vector2.UP
		_step(90)
		assert_lt(alchemist.tile.x + alchemist.tile.y, table.end.x + table.end.y - 1.0, str(shift))


func test_furniture_corners_are_round() -> void:
	await _enter_physics_frame()
	for prop: RoomFurniture in room.get_node("%YSort").get_children().filter(
		func(node: Node) -> bool: return node is RoomFurniture
	):
		var outline := prop.get_collision_outline()
		for i in outline.size():
			var before := (outline[i] - outline[i - 1]).normalized()
			var after := (outline[(i + 1) % outline.size()] - outline[i]).normalized()
			if before and after:
				assert_lt(absf(before.angle_to(after)), deg_to_rad(50.0), "%s: ostry róg %d" % [prop.name, i])
