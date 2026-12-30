class_name TouchJoystick
extends Control
## Pływający joystick na ekran dotykowy. Kontrolka to strefa, w której działa lewy kciuk:
## podstawa pojawia się pod palcem, a po puszczeniu zostaje blady podgląd w rogu.
##
## Własny palec zabiera w `_input`, razem z myszą, którą Godot emuluje z pierwszego dotyku,
## dlatego prowadzenie gałki nigdy nie klika podłogi ani sprzętów.

## Nowy kierunek o długości 0..1; po puszczeniu zero.
signal moved(vector: Vector2)

const RADIUS := 92.0
const KNOB_RADIUS := 40.0
const DEADZONE := 0.09
## Środek podglądu względem lewego dolnego rogu strefy.
const REST_OFFSET := Vector2(156.0, -148.0)
const REST_ALPHA := 0.35
## `-- --touch-ui` w wierszu poleceń pokazuje sterowanie dotykowe na PC (np. do zrzutów z xvfb).
const PREVIEW_ARGUMENT := "--touch-ui"

const BASE_COLOR := Color(0.07, 0.05, 0.1, 0.42)
const RIM_COLOR := Color(0.93, 0.78, 0.36, 0.6)
const ARROW_COLOR := Color(0.95, 0.9, 0.75, 0.55)
const KNOB_COLOR := Color(0.4, 0.88, 0.82, 0.62)
const KNOB_RIM_COLOR := Color(0.9, 1.0, 0.98, 0.8)

var state := JoystickState.new(RADIUS, DEADZONE)

var _owns_mouse := false


func _ready() -> void:
	_refresh_alpha()


## Czy urządzenie potrzebuje sterowania dotykowego.
static func is_wanted() -> bool:
	return (
		DisplayServer.is_touchscreen_available()
		or OS.has_feature("android")
		or PREVIEW_ARGUMENT in OS.get_cmdline_user_args()
	)


func _notification(what: int) -> void:
	match what:
		NOTIFICATION_VISIBILITY_CHANGED:
			if not is_visible_in_tree():
				release()
		NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_EXIT_TREE:
			release()


func _input(event: InputEvent) -> void:
	if is_visible_in_tree() and _handle(event):
		get_viewport().set_input_as_handled()


func _draw() -> void:
	var center := state.origin if state.is_held() else Vector2(0.0, size.y) + REST_OFFSET
	draw_circle(center, RADIUS, BASE_COLOR, true, -1.0, true)
	draw_circle(center, RADIUS, RIM_COLOR, false, 4.0, true)
	for i in 8:
		var tip := Vector2.from_angle(TAU * i / 8.0)
		var length := 12.0 if i % 2 == 0 else 7.0
		var side := tip.orthogonal() * length * 0.8
		var base := center + tip * (RADIUS - 10.0 - length)
		draw_colored_polygon([base + tip * length, base + side, base - side], ARROW_COLOR)
	draw_circle(center + state.knob, KNOB_RADIUS, KNOB_COLOR, true, -1.0, true)
	draw_circle(center + state.knob, KNOB_RADIUS, KNOB_RIM_COLOR, false, 3.0, true)


## Puszcza gałkę bez czekania na palec.
func release() -> void:
	_owns_mouse = false
	if state.is_held():
		state.reset()
		_publish()


## Zwraca true, gdy zdarzenie należy do joysticka i nikt więcej nie powinien go dostać.
func _handle(event: InputEvent) -> bool:
	if event is InputEventScreenTouch:
		var taken: bool
		if event.pressed:
			taken = _is_inside(event) and state.press(event.index, _get_point(event))
		else:
			taken = state.release(event.index)
		if taken:
			_publish()
		return taken
	if event is InputEventScreenDrag:
		if not state.drag(event.index, _get_point(event)):
			return false
		_publish()
		return true
	if event is InputEventMouse and event.device == InputEvent.DEVICE_ID_EMULATION:
		return _is_own_mouse(event)
	return false


## Mysz emulowana z palca, który dotknął joysticka, należy do niego aż do puszczenia.
func _is_own_mouse(event: InputEventMouse) -> bool:
	if event is InputEventMouseButton:
		if event.pressed:
			_owns_mouse = _is_inside(event)
		elif _owns_mouse:
			_owns_mouse = false
			return true
	return _owns_mouse


func _get_point(event: InputEvent) -> Vector2:
	return make_input_local(event).position


func _is_inside(event: InputEvent) -> bool:
	return Rect2(Vector2.ZERO, size).has_point(_get_point(event))


func _publish() -> void:
	_refresh_alpha()
	queue_redraw()
	moved.emit(state.vector)


func _refresh_alpha() -> void:
	self_modulate.a = 1.0 if state.is_held() else REST_ALPHA
