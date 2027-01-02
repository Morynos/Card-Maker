class_name TapArea
extends RefCounted
## Rozróżnia dotknięcie od przewijania listy: liczy się puszczenie palca blisko miejsca,
## w którym dotknął ekranu. Zdarzenie idzie dalej, do [ScrollContainer].

const TAP_DISTANCE := 16.0

var _is_pressed := false
var _press_position: Vector2


## Zwraca true, gdy [param event] kończy dotknięcie.
func is_tap(event: InputEvent) -> bool:
	if not (event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT):
		return false
	if event.pressed:
		_is_pressed = true
		_press_position = event.global_position
		return false
	var was_pressed := _is_pressed
	_is_pressed = false
	return was_pressed and event.global_position.distance_to(_press_position) <= TAP_DISTANCE


func cancel() -> void:
	_is_pressed = false
