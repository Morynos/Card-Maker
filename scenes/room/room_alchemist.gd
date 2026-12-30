class_name RoomAlchemist
extends CharacterBody2D
## Postać gracza w pokoju: idzie po wyznaczonej drodze albo za klawiszami i joystickiem.
##
## Prędkości są w kaflach na sekundę, czyli na podłodze. Rzut 2:1 sam skraca ruch góra–dół
## o połowę względem ruchu na boki, więc tempo kroków zgadza się w każdym kierunku.

## Doszła do końca drogi.
signal arrived
## Droga przerwana klawiszami, joystickiem albo przeszkodą.
signal interrupted

const SPEED := 2.6
## Część prędkości przy najlżejszym wychyleniu joysticka; pełne wychylenie daje [constant SPEED].
const MIN_STRIDE := 0.3
## Rozpędzanie i hamowanie w kaflach na sekundę do kwadratu: pełna prędkość po ok. 0,18 s.
const ACCELERATION := 14.0
const FRICTION := 18.0
## Poniżej tej prędkości postać stoi (także gdy tylko napiera na ścianę).
const WALK_THRESHOLD := 0.2
## Prędkość dojścia do celu, żeby hamowanie nie ciągnęło się w nieskończoność.
const ARRIVE_SPEED := 0.4
## Prędkość, przy której stopy z animacji `walk` nie ślizgają się (QA SpriteKilna: 67.9 px/s).
const ANIMATION_SPEED := 2.0
const MIN_ANIMATION_SCALE := 0.35
## Obrót postaci w radianach na sekundę; zwrot w tył przechodzi przez kierunki pośrednie.
const TURN_SPEED := 16.0
const FACING_STEP := PI / 4.0
## O ile kąt musi minąć granicę między kierunkami, żeby postać się przełączyła.
const FACING_HYSTERESIS := PI / 20.0
## Kierunki co 45 stopni, od prawej zgodnie z ruchem wskazówek zegara.
const FACINGS: Array[StringName] = [&"e", &"se", &"s", &"sw", &"w", &"nw", &"n", &"ne"]
## Promień kolizji w kaflach; tyle zajmuje pozioma kapsuła z room_alchemist.tscn.
const RADIUS := 0.29
const STUCK_TIME := 0.4
## Ściana, mebel i jeszcze jeden mebel: więcej naraz nie dotyka postaci.
const MAX_SLIDES := 3

var tile: Vector2:
	get:
		return IsoGrid.to_tile(position)
	set(value):
		position = IsoGrid.to_screen(value)
		_settle()

## Wychylenie wirtualnego joysticka (długość 0..1); klawisze mają pierwszeństwo.
var stick := Vector2.ZERO
## Gdzie postać jest narysowana w tej klatce: między dwoma krokami fizyki.
var drawn_position := Vector2.ZERO

var _path := PackedVector2Array()
var _stuck := 0.0
var _previous_position := Vector2.ZERO
## Kąt na podłodze, w który postać patrzy, i ten, do którego się obraca.
var _heading := PI / 2.0
var _aim := PI / 2.0

@onready var sprite: KilnSprite2D = $Sprite


func _ready() -> void:
	_settle()


func _physics_process(delta: float) -> void:
	_previous_position = position
	var input := Input.get_vector(&"move_left", &"move_right", &"move_up", &"move_down")
	if input.is_zero_approx():
		input = stick
	if not input.is_zero_approx():
		if is_walking_path():
			stop()
			interrupted.emit()
		_aim = input.angle()
		_steer(get_walk_velocity(input), delta)
	elif is_walking_path():
		_follow_path(delta)
	else:
		_steer(Vector2.ZERO, delta)
	_animate(delta)


func _process(_delta: float) -> void:
	drawn_position = _previous_position.lerp(position, Engine.get_physics_interpolation_fraction())
	# Silnik zaokrągla węzeł i sprite osobno, więc przesunięcie sprite'a musi być całkowite.
	sprite.position = to_pixel(drawn_position) - to_pixel(position)


## Prędkość na podłodze (w kaflach) dla wychylenia [param input] o długości 0..1.
static func get_walk_velocity(input: Vector2) -> Vector2:
	if input.is_zero_approx():
		return Vector2.ZERO
	var strength := minf(input.length(), 1.0)
	# W górę ekranu idzie się po przekątnej kafli, stąd obrót o 45 stopni.
	return input.normalized().rotated(-PI / 4.0) * SPEED * lerpf(MIN_STRIDE, 1.0, strength)


## Prędkość po czasie [param delta] rozpędzania do [param target] albo hamowania do zera.
static func approach_velocity(current: Vector2, target: Vector2, delta: float) -> Vector2:
	var rate := FRICTION if target.is_zero_approx() else ACCELERATION
	return current.move_toward(target, rate * delta)


## Jeden z 8 kierunków dla kąta na podłodze. Trzyma się [param current] w pobliżu granicy.
static func pick_facing(angle: float, current: StringName) -> StringName:
	var center := FACINGS.find(current) * FACING_STEP
	if absf(angle_difference(center, angle)) <= FACING_STEP / 2.0 + FACING_HYSTERESIS:
		return current
	return FACINGS[posmod(roundi(angle / FACING_STEP), FACINGS.size())]


## Zaokrągla tak samo jak silnik przy `snap_2d_transforms_to_pixel`.
static func to_pixel(point: Vector2) -> Vector2:
	return (point + Vector2(0.5, 0.5)).floor()


func walk(path: PackedVector2Array) -> void:
	_path = path
	_stuck = 0.0


func stop() -> void:
	_path.clear()


func is_walking_path() -> bool:
	return not _path.is_empty()


## Włącza i wyłącza ruch; wyłączona postać staje w miejscu.
func set_active(active: bool) -> void:
	set_physics_process(active)
	if not active:
		stop()
		_settle()
		sprite.speed_scale = 1.0
		sprite.play_anim(&"idle")


## Od razu obraca postać w stronę punktu na podłodze.
func look_at_tile(target: Vector2) -> void:
	_aim = IsoGrid.ground_direction(IsoGrid.to_screen(target - tile)).angle()
	_heading = _aim
	sprite.facing = pick_facing(_heading, sprite.facing)


## Zeruje pęd i dosuwa rysunek do ciała, żeby skok w inne miejsce nie był animowany.
func _settle() -> void:
	velocity = Vector2.ZERO
	_previous_position = position
	drawn_position = position


func _follow_path(delta: float) -> void:
	var offset := _path[0] - tile
	var direction := offset.normalized()
	var speed := maxf(IsoGrid.to_tile(velocity).dot(direction), 0.0)
	# Hamuje przed celem tak, żeby stanąć dokładnie w nim.
	var brake := maxf(sqrt(2.0 * FRICTION * _get_distance_left()), ARRIVE_SPEED)
	speed = minf(move_toward(speed, SPEED, ACCELERATION * delta), brake)
	var is_reached := offset.length() <= speed * delta
	_aim = IsoGrid.ground_direction(IsoGrid.to_screen(offset)).angle() if offset else _aim
	var before := tile
	_move(offset / delta if is_reached else direction * speed)
	if is_reached:
		_path.remove_at(0)
		if _path.is_empty():
			velocity = Vector2.ZERO
			arrived.emit()
		return
	_stuck = _stuck + delta if tile.distance_to(before) < speed * delta * 0.2 else 0.0
	if _stuck > STUCK_TIME:
		stop()
		interrupted.emit()


func _get_distance_left() -> float:
	var total := 0.0
	var from := tile
	for point in _path:
		total += from.distance_to(point)
		from = point
	return total


func _steer(target: Vector2, delta: float) -> void:
	_move(approach_velocity(IsoGrid.to_tile(velocity), target, delta))


## [param tile_velocity] w kaflach na sekundę. Po zderzeniu zostaje tylko ruch wzdłuż przeszkody.
##
## Ześlizg liczy się na podłodze, a nie na ekranie: rzut 2:1 zmienia kąty, więc samo
## [method CharacterBody2D.move_and_slide] ledwo pełzłoby po ścianie przy ruchu w górę ekranu.
func _move(tile_velocity: Vector2) -> void:
	var delta := get_physics_process_delta_time()
	for i in MAX_SLIDES:
		var hit := move_and_collide(IsoGrid.to_screen(tile_velocity * delta), true)
		if hit == null:
			break
		var normal := IsoGrid.to_ground_normal(hit.get_normal())
		if tile_velocity.dot(normal) >= 0.0:
			break
		tile_velocity = tile_velocity.slide(normal)
	velocity = IsoGrid.to_screen(tile_velocity)
	if not velocity.is_zero_approx():
		move_and_slide()


func _animate(delta: float) -> void:
	_heading = rotate_toward(_heading, _aim, TURN_SPEED * delta)
	sprite.facing = pick_facing(_heading, sprite.facing)
	var speed := IsoGrid.to_tile(velocity).length()
	var is_walking := speed > WALK_THRESHOLD
	sprite.speed_scale = maxf(speed / ANIMATION_SPEED, MIN_ANIMATION_SCALE) if is_walking else 1.0
	sprite.play_anim(&"walk" if is_walking else &"idle")
