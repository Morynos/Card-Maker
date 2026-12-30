class_name RoomCamera
extends Camera2D
## Kamera, która płynnie goni postać i nie drga.
##
## Pokój rysuje się po całych pikselach. Gdyby kamera i postać zaokrąglały się osobno, postać
## skakałaby o piksel w przód i w tył. Dlatego kamera stoi zawsze w całym pikselu, w stałym
## odstępie od narysowanej postaci, a ten odstęp zmienia się dopiero o wyraźny piksel.

const FOLLOW_SPEED := 5.0
## O ile (w pikselach) odstęp musi się rozjechać, żeby kamera go poprawiła; ponad 0.5 to histereza.
const SLACK := 0.65

## Położenie względem postaci: kadr celuje w tułów, nie w stopy.
@export var aim := Vector2(0, -24)

var _center := Vector2.ZERO
var _gap := Vector2.ZERO

@onready var _target: RoomAlchemist = get_parent()


func _ready() -> void:
	top_level = true


func _process(delta: float) -> void:
	# Postać jest rodzicem, więc jej `_process` policzył już pozycję dla tej klatki.
	_center = _center.lerp(_clamp_to_limits(_get_goal()), 1.0 - exp(-FOLLOW_SPEED * delta))
	_apply()


## Ustawia kadr od razu na postaci, bez dojazdu.
func snap_to_target() -> void:
	_center = _clamp_to_limits(_get_goal())
	_gap = (_target.drawn_position - _center).round()
	_apply()
	force_update_scroll()


func _get_goal() -> Vector2:
	return _target.drawn_position + aim


func _apply() -> void:
	var goal := _get_goal()
	var inside := _clamp_to_limits(goal)
	var body := RoomAlchemist.to_pixel(_target.drawn_position)
	var point := Vector2.ZERO
	for axis in 2:
		var gap := _target.drawn_position[axis] - _center[axis]
		if absf(gap - _gap[axis]) > SLACK:
			_gap[axis] = roundf(gap)
		# Przy brzegu pokoju kamera stoi, a po ekranie idzie postać.
		var is_held := not is_equal_approx(goal[axis], inside[axis])
		point[axis] = floorf(_center[axis] + 0.5) if is_held else body[axis] - _gap[axis]
	global_position = point


func _clamp_to_limits(point: Vector2) -> Vector2:
	var half := get_viewport_rect().size / 2.0
	return point.clamp(
		Vector2(limit_left, limit_top) + half,
		(Vector2(limit_right, limit_bottom) - half).max(Vector2(limit_left, limit_top) + half)
	)
