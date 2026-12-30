class_name JoystickState
extends RefCounted
## Logika wirtualnego joysticka: który palec go trzyma, gdzie jest gałka i jaki daje kierunek.
## Przesunięcia są w pikselach względem środka podstawy.

const NO_FINGER := -1

## Promień podstawy; dalej gałka nie wyjdzie.
var radius: float
## Część promienia (0..1), w której wychylenie nie daje ruchu.
var deadzone: float
## `event.index` palca, który trzyma gałkę.
var finger := NO_FINGER
var knob := Vector2.ZERO
## Kierunek ruchu o długości 0..1. Rośnie od zera na brzegu martwej strefy, więc ruch nie szarpie.
var vector: Vector2:
	get:
		var tilt := knob.length() / radius
		if tilt <= deadzone:
			return Vector2.ZERO
		return knob.normalized() * minf(inverse_lerp(deadzone, 1.0, tilt), 1.0)


func _init(base_radius: float, dead_part: float) -> void:
	radius = base_radius
	deadzone = dead_part


func is_held() -> bool:
	return finger != NO_FINGER


## Zwraca false, gdy joystick trzyma już inny palec.
func press(index: int, offset: Vector2) -> bool:
	if is_held():
		return false
	finger = index
	return drag(index, offset)


## Zwraca false dla palca, który nie trzyma joysticka.
func drag(index: int, offset: Vector2) -> bool:
	if not is_held() or index != finger:
		return false
	knob = offset.limit_length(radius)
	return true


func release(index: int) -> bool:
	if not is_held() or index != finger:
		return false
	reset()
	return true


func reset() -> void:
	finger = NO_FINGER
	knob = Vector2.ZERO
