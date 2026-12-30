extends GutTest
## Płynność ruchu: rozpędzanie, hamowanie, analogowy joystick, kierunki i kamera.

const ROOM := preload("res://scenes/room/workshop_room.tscn")
const ALCHEMY := preload("res://data/alchemy/default_alchemy.tres")
const MATCH := preload("res://data/match/default_match.tres")
const STEP := 1.0 / 60.0

var room: WorkshopRoom
var alchemist: RoomAlchemist


func before_each() -> void:
	room = ROOM.instantiate()
	room.player = PlayerState.new(ALCHEMY, MATCH.starting_deck)
	add_child_autofree(room)
	alchemist = room.alchemist
	# Fizykę wołamy ręcznie, więc wynik nie zależy od tempa klatek.
	alchemist.set_physics_process(false)


func _get_speed() -> float:
	return IsoGrid.to_tile(alchemist.velocity).length()


## `move_and_slide` bierze krok fizyki tylko wtedy, gdy woła się go w klatce fizyki.
func _enter_physics_frame() -> void:
	await wait_physics_frames(1)
	assert_true(Engine.is_in_physics_frame())


func _step(count := 1) -> void:
	for i in count:
		alchemist._physics_process(STEP)


func test_velocity_grows_and_fades_in_steps_without_overshoot() -> void:
	var target := RoomAlchemist.get_walk_velocity(Vector2.RIGHT)
	var current := Vector2.ZERO
	var previous := 0.0
	var steps := 0
	while current != target and steps < 100:
		current = RoomAlchemist.approach_velocity(current, target, STEP)
		assert_between(current.length() - previous, 0.0, RoomAlchemist.ACCELERATION * STEP + 0.001)
		previous = current.length()
		steps += 1
	assert_between(steps, 6, 18, "rozpędzanie trwa 0,1–0,3 s")
	steps = 0
	while current != Vector2.ZERO and steps < 100:
		current = RoomAlchemist.approach_velocity(current, Vector2.ZERO, STEP)
		assert_lt(current.length(), previous)
		previous = current.length()
		steps += 1
	assert_between(steps, 5, 15, "hamowanie trwa 0,08–0,25 s")


func test_alchemist_accelerates_and_brakes() -> void:
	await _enter_physics_frame()
	alchemist.stick = Vector2.RIGHT
	_step()
	assert_between(_get_speed(), 0.05, RoomAlchemist.SPEED * 0.3, "pierwszy krok nie jest skokiem")
	_step(20)
	assert_almost_eq(_get_speed(), RoomAlchemist.SPEED, 0.01)
	alchemist.stick = Vector2.ZERO
	_step()
	assert_between(_get_speed(), RoomAlchemist.SPEED * 0.6, RoomAlchemist.SPEED * 0.99, "puszczenie nie ucina ruchu")
	_step(20)
	assert_eq(alchemist.velocity, Vector2.ZERO)
	assert_eq(alchemist.sprite.anim, &"idle")


func test_joystick_tilt_sets_the_speed() -> void:
	var state := JoystickState.new(100.0, 0.2)
	state.press(0, Vector2.ZERO)
	var speeds: Array[float] = []
	for tilt: float in [10.0, 30.0, 60.0, 100.0, 400.0]:
		state.drag(0, Vector2(tilt, 0))
		speeds.append(RoomAlchemist.get_walk_velocity(state.vector).length())
	assert_eq(speeds[0], 0.0, "martwa strefa")
	assert_between(speeds[1], RoomAlchemist.WALK_THRESHOLD, RoomAlchemist.SPEED * 0.5, "lekko = spacer")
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
		assert_almost_eq(alchemist.sprite.speed_scale, _get_speed() / RoomAlchemist.ANIMATION_SPEED, 0.001)
		scales.append(alchemist.sprite.speed_scale)
	assert_gt(scales[1], scales[0] * 1.5)


func test_vertical_movement_is_foreshortened() -> void:
	var across := IsoGrid.to_screen(RoomAlchemist.get_walk_velocity(Vector2.RIGHT))
	var down := IsoGrid.to_screen(RoomAlchemist.get_walk_velocity(Vector2.DOWN))
	assert_almost_eq(across.y, 0.0, 0.001)
	assert_almost_eq(down.x, 0.0, 0.001)
	assert_almost_eq(down.y / across.x, 0.5, 0.001, "rzut 2:1")


func test_facing_does_not_flicker_on_the_border() -> void:
	var border := RoomAlchemist.FACING_STEP / 2.0
	var facing := &"e"
	for i in 40:
		facing = RoomAlchemist.pick_facing(border + (0.1 if i % 2 else -0.1), facing)
		assert_eq(facing, &"e")
	facing = RoomAlchemist.pick_facing(border + 0.25, facing)
	assert_eq(facing, &"se")
	assert_eq(RoomAlchemist.pick_facing(border - 0.1, facing), &"se", "powrót też ma zapas")


func test_facing_covers_eight_directions() -> void:
	for i in 8:
		var angle := wrapf(i * RoomAlchemist.FACING_STEP, -PI, PI)
		var opposite := RoomAlchemist.FACINGS[(i + 4) % 8]
		assert_eq(RoomAlchemist.pick_facing(angle, opposite), RoomAlchemist.FACINGS[i])


func test_turning_back_goes_through_the_directions_between() -> void:
	await _enter_physics_frame()
	alchemist.look_at_tile(alchemist.tile + Vector2(1, -1))
	assert_eq(alchemist.sprite.facing, &"e")
	alchemist.stick = Vector2.LEFT
	var seen: Array[StringName] = []
	for i in 30:
		_step()
		if not seen.has(alchemist.sprite.facing):
			seen.append(alchemist.sprite.facing)
	assert_eq(seen[-1], &"w")
	assert_gt(seen.size(), 3, str(seen))


func test_body_is_round_and_slides_along_walls_and_furniture() -> void:
	await _enter_physics_frame()
	var shape: Shape2D = alchemist.get_node("Collision").shape
	assert_true(shape is CapsuleShape2D or shape is CircleShape2D)
	assert_eq(alchemist.motion_mode, CharacterBody2D.MOTION_MODE_FLOATING)
	# W górę ekranu, prosto na prawą ścianę: postać zsuwa się po niej, zamiast stanąć.
	alchemist.tile = Vector2(5.0, 0.6)
	alchemist.stick = Vector2.UP
	_step(40)
	assert_lt(alchemist.tile.x, 4.2, "ślizga się po ścianie")
	assert_almost_eq(_get_speed(), RoomAlchemist.SPEED * sqrt(0.5), 0.05, "tyle, ile ruchu idzie wzdłuż ściany")
	assert_gt(alchemist.tile.y, 0.2)
	# Tak samo mija róg stołu.
	var table := room.get_prop(&"deck").get_blocked_rect()
	alchemist.tile = Vector2(table.end.x - 0.3, table.end.y + 0.6)
	_step(120)
	assert_lt(alchemist.tile.x + alchemist.tile.y, table.position.x + table.end.y, "obszedł róg stołu")


func test_pushing_straight_into_a_wall_does_not_walk_in_place() -> void:
	await _enter_physics_frame()
	alchemist.tile = Vector2(5.0, 0.6)
	alchemist.stick = Vector2.UP.rotated(PI / 4.0)
	_step(60)
	assert_eq(alchemist.sprite.anim, &"idle")


func test_path_slows_down_before_the_goal_and_ends_on_it() -> void:
	await _enter_physics_frame()
	var goal := WorkshopRoom.START_TILE + Vector2(1.5, 1.5)
	watch_signals(alchemist)
	alchemist.walk(PackedVector2Array([goal]))
	var fastest := 0.0
	var last := 0.0
	for i in 200:
		if not alchemist.is_walking_path():
			break
		last = _get_speed()
		fastest = maxf(fastest, last)
		_step()
	assert_signal_emit_count(alchemist, "arrived", 1)
	assert_almost_eq(fastest, RoomAlchemist.SPEED, 0.01)
	assert_lt(last, RoomAlchemist.SPEED * 0.5)
	assert_almost_eq(alchemist.tile, goal, Vector2(0.01, 0.01))


func test_drawn_position_lies_between_physics_steps() -> void:
	await _enter_physics_frame()
	alchemist.stick = Vector2.RIGHT
	_step(20)
	alchemist._process(STEP)
	assert_between(alchemist.drawn_position.x, alchemist._previous_position.x, alchemist.position.x)
	assert_eq(alchemist.sprite.position, alchemist.sprite.position.round(), "całe piksele")


func test_camera_keeps_the_alchemist_on_the_same_screen_pixel() -> void:
	room.set_anchors_preset(Control.PRESET_TOP_LEFT)
	room.size = Vector2(640, 360)
	await wait_process_frames(3)
	room.camera.set_process(false)
	alchemist.set_process(false)
	alchemist.tile = Vector2(4.0, 8.5)
	room.camera.snap_to_target()
	var start := alchemist.position
	var shifts: Dictionary[float, bool] = {}
	# Ruch na ukos ze stałą prędkością; po rozbiegu odstęp postaci od kadru się nie zmienia.
	for i in 150:
		alchemist.drawn_position = start + Vector2(1.03, 0.517) * i
		room.camera._process(STEP)
		var center := room.camera.global_position
		assert_eq(center, center.round())
		if i > 110:
			shifts[RoomAlchemist.to_pixel(alchemist.drawn_position).x - center.x] = true
	assert_eq(shifts.size(), 1, "postać nie skacze względem kadru: %s" % [shifts.keys()])
