class_name RoomAlchemist
extends CharacterBody2D
## Postać gracza w pokoju: idzie po wyznaczonej drodze albo za klawiszami i joystickiem.
##
## Prędkości są w pikselach pokoju na sekundę, a kierunek na ekranie jest dokładnie taki,
## jak wychylenie gałki. Między krokami fizyki rysunek wygładza silnik (physics_interpolation),
## więc pozycji nie wolno tu zaokrąglać ani ruszać w `_process`.

## Doszła do końca drogi.
signal arrived
## Droga przerwana klawiszami, joystickiem albo przeszkodą.
signal interrupted

const SPEED := 130.0
## Prędkość w górę i w dół ekranu względem ruchu na boki.
const VERTICAL_SPEED := 0.85
## Część prędkości przy najlżejszym wychyleniu joysticka; pełne wychylenie daje całą.
const MIN_STRIDE := 0.3
## Pełna prędkość po ok. 0,06 s, a po puszczeniu gałki postój po ok. 0,05 s.
const ACCELERATION := SPEED / 0.06
const FRICTION := SPEED / 0.05
## Poniżej tej prędkości postać stoi (także gdy tylko napiera na ścianę).
const WALK_THRESHOLD := 8.0
## Prędkość dojścia do celu, żeby hamowanie nie ciągnęło się w nieskończoność.
const ARRIVE_SPEED := 20.0
## Prędkość, przy której stopy z animacji `walk` się nie ślizgają (`info.ground_speed` z QA SpriteKilna).
const ANIMATION_SPEED := 126.1
const MIN_ANIMATION_SCALE := 0.35
## Prosto w górę i w dół kroki musiałyby być szybsze niż bieg; tu tempo się zatrzymuje.
const MAX_ANIMATION_SCALE := 1.5
## Obrót postaci w radianach na sekundę; zwrot w tył trwa 0,1 s i przechodzi przez kierunki pośrednie.
const TURN_SPEED := 30.0
const FACING_STEP := PI / 4.0
## O ile kąt musi minąć granicę między kierunkami, żeby postać się przełączyła (14 stopni).
const FACING_HYSTERESIS := PI / 13.0
## Kierunki co 45 stopni, od prawej zgodnie z ruchem wskazówek zegara.
const FACINGS: Array[StringName] = [&"e", &"se", &"s", &"sw", &"w", &"nw", &"n", &"ne"]
## Promień kolizji w kaflach; tyle od ściany zajmuje koło u stóp z room_alchemist.tscn.
const RADIUS := 0.235
const STUCK_TIME := 0.4
## Ściana, mebel i jeszcze jeden mebel: więcej naraz nie dotyka postaci.
const MAX_SLIDES := 3
## Ciała z tej grupy to pnie i inne okrągłe przeszkody, które postać sama obchodzi.
const ROUND_GROUP := &"round_obstacle"
## Część prędkości, jaką zachowuje, gdy wejdzie prosto w taką przeszkodę.
const ROUND_SLIDE := 0.6

var tile: Vector2:
	get:
		return IsoGrid.to_tile(position)
	set(value):
		position = IsoGrid.to_screen(value)
		velocity = Vector2.ZERO
		# Skok w inne miejsce nie jest ruchem, więc silnik nie może go wygładzić.
		reset_physics_interpolation()

## Wychylenie wirtualnego joysticka (długość 0..1); klawisze mają pierwszeństwo.
var stick := Vector2.ZERO

var _path := PackedVector2Array()
var _stuck := 0.0
## Kąt, w który postać patrzy, i ten, do którego się obraca.
var _heading := PI / 2.0
var _aim := PI / 2.0

@onready var sprite: KilnSprite2D = $Sprite


func _physics_process(delta: float) -> void:
	var input := Input.get_vector(&"move_left", &"move_right", &"move_up", &"move_down")
	if input.is_zero_approx():
		input = stick
	if not input.is_zero_approx():
		if is_walking_path():
			stop()
			interrupted.emit()
		_aim = input.angle()
		_move(approach_velocity(velocity, get_walk_velocity(input), delta), delta)
	elif is_walking_path():
		_follow_path(delta)
	else:
		_move(approach_velocity(velocity, Vector2.ZERO, delta), delta)
	_animate(delta)


## Prędkość dla wychylenia [param input] o długości 0..1. Kierunek zostaje dokładnie ten sam.
static func get_walk_velocity(input: Vector2) -> Vector2:
	if input.is_zero_approx():
		return Vector2.ZERO
	return input.normalized() * get_top_speed(input) * lerpf(MIN_STRIDE, 1.0, minf(input.length(), 1.0))


## Pełna prędkość w danym kierunku: na boki [constant SPEED], w pionie trochę mniej.
static func get_top_speed(direction: Vector2) -> float:
	var unit := direction.normalized()
	return SPEED / Vector2(unit.x, unit.y / VERTICAL_SPEED).length()


## Prędkość po czasie [param delta]. Kierunek zmienia się od razu, rozpędza się tylko tempo,
## więc nawrót nie przechodzi przez postój. Bez celu postać hamuje.
static func approach_velocity(current: Vector2, target: Vector2, delta: float) -> Vector2:
	if target.is_zero_approx():
		return current.move_toward(Vector2.ZERO, FRICTION * delta)
	return target.normalized() * move_toward(current.length(), target.length(), ACCELERATION * delta)


## Jeden z 8 kierunków dla kąta. Trzyma się [param current] w pobliżu granicy.
static func pick_facing(angle: float, current: StringName) -> StringName:
	var center := FACINGS.find(current) * FACING_STEP
	if absf(angle_difference(center, angle)) <= FACING_STEP / 2.0 + FACING_HYSTERESIS:
		return current
	return FACINGS[posmod(roundi(angle / FACING_STEP), FACINGS.size())]


## Tempo animacji `walk` dla prędkości na ekranie. Ruch w pionie jest skrócony rzutem 2:1,
## więc ta sama liczba pikseli to na podłodze dwa razy dłuższa droga.
static func get_animation_scale(screen_velocity: Vector2) -> float:
	var ground_speed := IsoGrid.ground_direction(screen_velocity).length()
	return clampf(ground_speed / ANIMATION_SPEED, MIN_ANIMATION_SCALE, MAX_ANIMATION_SCALE)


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
		velocity = Vector2.ZERO
		sprite.speed_scale = 1.0
		sprite.play_anim(&"idle")


## Od razu obraca postać w stronę punktu na podłodze.
func look_at_tile(target: Vector2) -> void:
	_aim = IsoGrid.ground_direction(IsoGrid.to_screen(target - tile)).angle()
	_heading = _aim
	_set_facing(pick_facing(_heading, sprite.facing))


func _follow_path(delta: float) -> void:
	var offset := IsoGrid.to_screen(_path[0]) - position
	# Hamuje przed celem tak, żeby stanąć dokładnie w nim.
	var brake := maxf(sqrt(2.0 * FRICTION * _get_distance_left()), ARRIVE_SPEED)
	var speed := minf(move_toward(velocity.length(), get_top_speed(offset), ACCELERATION * delta), brake)
	var is_reached := offset.length() <= speed * delta
	_aim = IsoGrid.ground_direction(offset).angle() if offset else _aim
	var before := position
	_move(offset / delta if is_reached else offset.normalized() * speed, delta)
	if is_reached:
		_path.remove_at(0)
		if _path.is_empty():
			velocity = Vector2.ZERO
			arrived.emit()
		return
	_stuck = _stuck + delta if position.distance_to(before) < speed * delta * 0.2 else 0.0
	if _stuck > STUCK_TIME:
		stop()
		interrupted.emit()


func _get_distance_left() -> float:
	var total := 0.0
	var from := position
	for point in _path:
		var to := IsoGrid.to_screen(point)
		total += from.distance_to(to)
		from = to
	return total


## Po zderzeniu zostaje tylko ruch wzdłuż przeszkody.
##
## Ześlizg liczy się na podłodze, a nie na ekranie: rzut 2:1 zmienia kąty, więc samo
## [method CharacterBody2D.move_and_slide] ledwo pełzłoby po ścianie przy ruchu w górę ekranu.
func _move(target: Vector2, delta: float) -> void:
	for i in MAX_SLIDES:
		var hit := move_and_collide(target * delta, true)
		if hit == null:
			break
		var normal := IsoGrid.to_ground_normal(hit.get_normal())
		var tile_velocity := IsoGrid.to_tile(target)
		if tile_velocity.dot(normal) >= 0.0:
			break
		var slide := tile_velocity.slide(normal)
		var collider := hit.get_collider() as Node
		if collider.is_in_group(ROUND_GROUP):
			slide = get_round_slide(tile_velocity, normal)
		target = IsoGrid.to_screen(slide)
	velocity = target
	if not velocity.is_zero_approx():
		move_and_slide()


## Ruch wzdłuż okrągłej przeszkody. Samo zsuwanie przy wejściu prosto w pień prawie stoi w miejscu,
## więc tempo nie spada poniżej [constant ROUND_SLIDE]; stronę wybiera to, z której postać jest bliżej.
static func get_round_slide(tile_velocity: Vector2, normal: Vector2) -> Vector2:
	var side := normal.orthogonal()
	if tile_velocity.dot(side) < 0.0:
		side = -side
	return side * maxf(tile_velocity.dot(side), tile_velocity.length() * ROUND_SLIDE)


func _animate(delta: float) -> void:
	_heading = rotate_toward(_heading, _aim, TURN_SPEED * delta)
	_set_facing(pick_facing(_heading, sprite.facing))
	var is_walking := velocity.length() > WALK_THRESHOLD
	sprite.speed_scale = get_animation_scale(velocity) if is_walking else 1.0
	sprite.play_anim(&"walk" if is_walking else &"idle")


## Zmienia kierunek bez ruszania kroku: ta sama klatka i ten sam postęp, więc nogi nie zacinają się.
func _set_facing(facing: StringName) -> void:
	if facing == sprite.facing:
		return
	var prev_frame := sprite.frame
	var prev_progress := sprite.frame_progress
	sprite.facing = facing
	sprite.set_frame_and_progress(prev_frame, prev_progress)
