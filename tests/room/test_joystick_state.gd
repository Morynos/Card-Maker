extends GutTest
## Logika joysticka bez sceny: martwa strefa, normalizacja, puszczenie i wiele palców.

const RADIUS := 100.0
const DEADZONE := 0.2

var state: JoystickState


func before_each() -> void:
	state = JoystickState.new(RADIUS, DEADZONE)


func test_deadzone_gives_no_movement_but_moves_the_knob() -> void:
	state.press(0, Vector2(19, 0))
	assert_eq(state.vector, Vector2.ZERO)
	assert_eq(state.knob, Vector2(19, 0))


func test_vector_grows_smoothly_from_the_edge_of_the_deadzone() -> void:
	state.press(0, Vector2(21, 0))
	assert_almost_eq(state.vector.length(), 0.0125, 0.001)
	state.drag(0, Vector2(60, 0))
	assert_almost_eq(state.vector, Vector2(0.5, 0), Vector2(0.001, 0.001))


func test_knob_stays_on_the_base_and_vector_is_normalized_in_eight_directions() -> void:
	state.press(0, Vector2.ZERO)
	for i in 8:
		var direction := Vector2.from_angle(TAU * i / 8.0)
		state.drag(0, direction * 340.0)
		assert_almost_eq(state.knob.length(), RADIUS, 0.01)
		assert_almost_eq(state.vector, direction, Vector2(0.001, 0.001))


func test_release_returns_the_knob_to_zero() -> void:
	state.press(0, Vector2(80, 30))
	assert_true(state.release(0))
	assert_false(state.is_held())
	assert_eq(state.knob, Vector2.ZERO)
	assert_eq(state.vector, Vector2.ZERO)


func test_only_the_finger_that_pressed_controls_the_knob() -> void:
	assert_false(state.drag(0, Vector2(50, 0)), "nikt jeszcze nie trzyma")
	assert_true(state.press(3, Vector2(50, 0)))
	assert_false(state.press(1, Vector2(-50, 0)))
	assert_false(state.drag(1, Vector2(-50, 0)))
	assert_false(state.release(1))
	assert_eq(state.knob, Vector2(50, 0))
