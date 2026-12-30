extends GutTest
## Logika joysticka bez sceny: martwa strefa, normalizacja, puszczenie i wiele palców.

const RADIUS := 100.0
const DEADZONE := 0.09
const THUMB := Vector2(240, 410)

var state: JoystickState


func before_each() -> void:
	state = JoystickState.new(RADIUS, DEADZONE)


func test_base_appears_exactly_under_the_finger() -> void:
	for point: Vector2 in [THUMB, Vector2(3, 700)]:
		assert_true(state.press(0, point))
		assert_eq(state.origin, point)
		assert_eq(state.knob, Vector2.ZERO)
		assert_eq(state.vector, Vector2.ZERO, "samo dotknięcie nie rusza postaci")
		state.drag(0, point + Vector2(50, 0))
		assert_eq(state.origin, point, "podstawa nie ucieka spod palca")
		state.release(0)


func test_deadzone_is_tiny_and_moves_the_knob() -> void:
	assert_between(TouchJoystick.DEADZONE, 0.08, 0.1)
	state.press(0, THUMB)
	state.drag(0, THUMB + Vector2(8, 0))
	assert_eq(state.vector, Vector2.ZERO)
	assert_eq(state.knob, Vector2(8, 0))
	state.drag(0, THUMB + Vector2(10, 0))
	assert_gt(state.vector.x, 0.0)


func test_vector_grows_smoothly_from_the_edge_of_the_deadzone() -> void:
	state.press(0, THUMB)
	state.drag(0, THUMB + Vector2(10, 0))
	assert_almost_eq(state.vector.length(), 0.011, 0.001)
	state.drag(0, THUMB + Vector2(54.5, 0))
	assert_almost_eq(state.vector, Vector2(0.5, 0), Vector2(0.001, 0.001))


func test_knob_stays_on_the_base_and_vector_is_normalized_in_eight_directions() -> void:
	state.press(0, THUMB)
	for i in 8:
		var direction := Vector2.from_angle(TAU * i / 8.0)
		state.drag(0, THUMB + direction * 340.0)
		assert_almost_eq(state.knob.length(), RADIUS, 0.01)
		assert_almost_eq(state.vector, direction, Vector2(0.001, 0.001))


func test_release_returns_the_knob_to_zero() -> void:
	state.press(0, THUMB)
	state.drag(0, THUMB + Vector2(80, 30))
	assert_true(state.release(0))
	assert_false(state.is_held())
	assert_eq(state.knob, Vector2.ZERO)
	assert_eq(state.vector, Vector2.ZERO)


func test_only_the_finger_that_pressed_controls_the_knob() -> void:
	assert_false(state.drag(0, THUMB), "nikt jeszcze nie trzyma")
	assert_true(state.press(3, THUMB))
	state.drag(3, THUMB + Vector2(50, 0))
	assert_false(state.press(1, Vector2.ZERO))
	assert_false(state.drag(1, Vector2.ZERO))
	assert_false(state.release(1))
	assert_eq(state.origin, THUMB)
	assert_eq(state.knob, Vector2(50, 0))
