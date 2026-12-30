class_name ActionButton
extends Button
## Przycisk akcji pod prawy kciuk. Zwykły [Button] słucha tylko myszy, a Godot emuluje ją
## wyłącznie z pierwszego palca, więc przy trzymanym joysticku trzeba czytać dotyk wprost.

## Naciśnięty palcem albo myszą.
signal used

const MIN_WIDTH := 216.0
## Miejsce na ikonę, odstęp i marginesy obok napisu.
const ICON_SPACE := 112.0


func _ready() -> void:
	pressed.connect(used.emit)


## Ustawia napis i ikonę. Rozciągana ikona nie wlicza się do rozmiaru przycisku,
## więc przy długim napisie szerokość trzeba policzyć samemu.
func show_action(caption: String, picture: Texture2D) -> void:
	text = caption
	icon = picture
	var font_size := get_theme_font_size(&"font_size")
	var width := get_theme_font(&"font").get_string_size(caption, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
	custom_minimum_size.x = maxf(MIN_WIDTH, width + ICON_SPACE)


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
