class_name RoomAlchemist
extends CharacterBody2D
## Postać gracza w pokoju: idzie po wyznaczonej drodze albo za klawiszami i joystickiem.

## Doszła do końca drogi.
signal arrived
## Droga przerwana klawiszami, joystickiem albo przeszkodą.
signal interrupted

## Prędkość w kaflach na sekundę.
const SPEED := 2.6
## Prędkość, przy której stopy z animacji `walk` nie ślizgają się (QA SpriteKilna: 67.9 px/s).
const ANIMATION_SPEED := 2.0
## Promień kolizji w kaflach.
const RADIUS := 0.28
const STUCK_TIME := 0.4

var tile: Vector2:
	get:
		return IsoGrid.to_tile(position)
	set(value):
		position = IsoGrid.to_screen(value)

## Wychylenie wirtualnego joysticka (długość 0..1); klawisze mają pierwszeństwo.
var stick := Vector2.ZERO

var _path := PackedVector2Array()
var _stuck := 0.0

@onready var sprite: KilnSprite2D = $Sprite


func _ready() -> void:
	motion_mode = MOTION_MODE_FLOATING
	var shape := ConvexPolygonShape2D.new()
	shape.points = IsoGrid.circle_to_polygon(RADIUS)
	$Collision.shape = shape


func _physics_process(delta: float) -> void:
	var input := Input.get_vector(&"move_left", &"move_right", &"move_up", &"move_down")
	if input.is_zero_approx():
		input = stick
	if not input.is_zero_approx():
		if is_walking_path():
			stop()
			interrupted.emit()
		# W górę ekranu idzie się po przekątnej kafli, stąd obrót o 45 stopni.
		_move(input.rotated(-PI / 4.0) * SPEED)
	elif is_walking_path():
		_follow_path(delta)
	else:
		sprite.speed_scale = 1.0
		sprite.play_anim(&"idle")


func walk(path: PackedVector2Array) -> void:
	_path = path
	_stuck = 0.0


func stop() -> void:
	_path.clear()


func is_walking_path() -> bool:
	return not _path.is_empty()


## Obraca postać w stronę punktu na podłodze.
func look_at_tile(target: Vector2) -> void:
	sprite.face(IsoGrid.ground_direction(IsoGrid.to_screen(target - tile)))


func _follow_path(delta: float) -> void:
	var offset := _path[0] - tile
	var reach := SPEED * delta
	if offset.length() <= reach:
		_path.remove_at(0)
		if _path.is_empty():
			arrived.emit()
			return
		offset = _path[0] - tile
	var before := tile
	_move(offset.limit_length(reach) / delta)
	_stuck = _stuck + delta if tile.distance_to(before) < reach * 0.2 else 0.0
	if _stuck > STUCK_TIME:
		stop()
		interrupted.emit()


## [param tile_velocity] w kaflach na sekundę.
func _move(tile_velocity: Vector2) -> void:
	velocity = IsoGrid.to_screen(tile_velocity)
	sprite.speed_scale = tile_velocity.length() / ANIMATION_SPEED
	sprite.play_anim(&"walk")
	sprite.face(IsoGrid.ground_direction(velocity))
	move_and_slide()
