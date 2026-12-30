class_name NightEyes
extends Node2D
## Para oczu, która co kilkanaście sekund patrzy z gęstwiny. Znika od razu, gdy sięgnie jej latarnia.
##
## Leży na osobnej warstwie nad winietą, która jedzie razem z kamerą, więc świeci mimo ciemności,
## a pozycja i tak jest w pikselach świata.

const WAIT_MIN := 11.0
const WAIT_MAX := 19.0
## Gdy w kadrze nie ma teraz dobrego miejsca.
const RETRY := 1.5
const SHOW_MIN := 2.0
const SHOW_MAX := 4.0
const FADE_TIME := 0.45
const BLINK_TIME := 0.13
## Oczy otwierają się dalej od latarni niż znikają, więc nigdy nie gasną tuż po pojawieniu.
const OPEN_REACH := 0.98
const HIDE_REACH := 0.78
## Odległość od chaty, której okna i lampion rozświetlają okolicę, w pikselach świata.
const HUT_DISTANCE := 230.0
## Marginesy kadru: przy samym brzegu nikt by oczu nie zauważył, a na dole zniknęłyby pod joystickiem i przyciskiem.
const SIDE_MARGIN := 55.0
const TOP_MARGIN := 45.0
const BOTTOM_MARGIN := 115.0
const COLORS: Array[Color] = [Color(1.0, 0.78, 0.25), Color(0.75, 0.95, 0.35), Color(1.0, 0.5, 0.25)]

## Ciemne miejsca przy pniach i krzakach, poza terenem, po którym się chodzi.
var spots := PackedVector2Array()
var is_open := false

var _lantern: NightLantern
var _wait := 0.0
var _left := 0.0
var _shown := 0.0
var _next_blink := 0.0
var _color := COLORS[0]


func _ready() -> void:
	physics_interpolation_mode = PHYSICS_INTERPOLATION_MODE_OFF
	material = RoomGlow.get_halo_material()
	hide()


func setup(layout: ForestLayout, hut_position: Vector2, lantern: NightLantern) -> void:
	_lantern = lantern
	_wait = randf_range(WAIT_MIN, WAIT_MAX)
	for id in layout.positions.size():
		# Obok podstawy, na wysokości głowy czegoś, co stoi za krzakiem.
		var spot := layout.positions[id] + Vector2(15.0 if id % 2 else -15.0, -13.0)
		if spot.distance_to(hut_position) > HUT_DISTANCE and not layout.is_open_ground(spot + Vector2(0.0, 13.0)):
			spots.append(spot)


func _process(delta: float) -> void:
	if not is_open:
		_wait -= delta
		if _wait <= 0.0 and not try_open():
			_wait = RETRY
		return
	_shown += delta
	_left -= delta
	if _left <= 0.0 or _lantern.covers(position, HIDE_REACH):
		close()
		return
	modulate.a = clampf(minf(_shown, _left) / FADE_TIME, 0.0, 1.0)
	if _shown > _next_blink + BLINK_TIME:
		_next_blink = _shown + randf_range(0.5, 1.6)
	queue_redraw()


## Otwiera oczy w losowym ciemnym miejscu kadru. Zwraca, czy takie było.
func try_open() -> bool:
	var view := get_view_rect().grow_individual(-SIDE_MARGIN, -TOP_MARGIN, -SIDE_MARGIN, -BOTTOM_MARGIN)
	var dark: Array[Vector2] = []
	for spot in spots:
		if view.has_point(spot) and not _lantern.covers(spot, OPEN_REACH):
			dark.append(spot)
	if dark.is_empty():
		return false
	open_at(dark.pick_random())
	return true


func open_at(spot: Vector2) -> void:
	position = spot
	is_open = true
	_shown = 0.0
	_left = randf_range(SHOW_MIN, SHOW_MAX)
	_next_blink = randf_range(0.7, 1.3)
	_color = COLORS.pick_random()
	modulate.a = 0.0
	show()


func close() -> void:
	is_open = false
	_wait = randf_range(WAIT_MIN, WAIT_MAX)
	hide()


func is_blinking() -> bool:
	return _shown >= _next_blink and _shown <= _next_blink + BLINK_TIME


## Kadr w pikselach świata.
func get_view_rect() -> Rect2:
	return get_viewport().get_canvas_transform().affine_inverse() * get_viewport_rect()


func _draw() -> void:
	if is_blinking():
		return
	for x: float in [-5.0, 2.0]:
		draw_texture_rect(RoomGlow.get_soft_texture(), Rect2(x - 4.5, -5.0, 12.0, 12.0), false, Color(_color, 0.4))
		draw_rect(Rect2(x, 0.0, 3.0, 2.0), Color(_color, 0.7))
		# Jaśniejszy piksel od strony nosa: oczy patrzą na gracza, a nie w bok.
		draw_rect(Rect2(x + (2.0 if x < 0.0 else 0.0), 0.0, 1.0, 1.0), Color(1.0, 1.0, 0.85, 0.45))
