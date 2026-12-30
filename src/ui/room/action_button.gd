class_name ActionButton
extends Button
## Przycisk akcji pod prawy kciuk. Zwykły [Button] słucha tylko myszy, a Godot emuluje ją
## wyłącznie z pierwszego palca, więc przy trzymanym joysticku trzeba czytać dotyk wprost.

## Naciśnięty palcem albo myszą.
signal used


func _ready() -> void:
	pressed.connect(used.emit)


func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	var is_touch: bool = event is InputEventScreenTouch and event.pressed
	# Emulowana mysz to ten sam dotyk drugi raz.
	var is_echo: bool = (
		event is InputEventMouseButton and event.device == InputEvent.DEVICE_ID_EMULATION
	)
	if (is_touch or is_echo) and Rect2(Vector2.ZERO, size).has_point(make_input_local(event).position):
		get_viewport().set_input_as_handled()
		if is_touch:
			used.emit()
