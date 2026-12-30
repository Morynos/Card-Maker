class_name WorkshopRoom
extends Control
## Pokój alchemika, czyli Baza: chodzenie i sprzęty, które otwierają ekrany gry.
##
## Świat rysuje się w SubViewporcie wielkości ekranu, a kamera powiększa go dwa razy. Piksele
## grafiki mają tę samą wielkość, ale ruch ma krok drobniejszy od nich, więc nie szarpie.
## Pokój jest większy od kadru, więc kamera idzie za postacią.

signal alchemy_requested
signal fight_requested

const BOOTSTRAP_SCENE := "res://scenes/bootstrap/bootstrap.tscn"
## Podłoga w kaflach; tak samo w tools/room/generate_room.py (SIZE).
const ROOM_SIZE := Vector2(12.0, 12.0)
## Zapas ponad promień postaci, żeby droga nie ocierała się o meble.
const PATH_MARGIN := RoomAlchemist.RADIUS + 0.06
const START_TILE := Vector2(6.6, 6.0)
## Pusty pas wokół pokoju, do którego dojeżdża kamera (piksele pokoju).
const CAMERA_MARGIN := 8.0
## Zasypianie, ciemność i pobudka w sekundach.
const FADE_OUT_TIME := 0.5
const DARK_TIME := 0.35
const FADE_IN_TIME := 0.7

## Pokazuje joystick i przycisk akcji także bez ekranu dotykowego (podgląd na PC).
@export var preview_touch_controls := false

## Trzeba ustawić przed dodaniem do drzewa.
var player: PlayerState
## Akcja sprzętu, przy którym zaczyna postać (np. po powrocie z kotła).
var start_at: StringName
var props: Array[RoomProp] = []
var navigation: RoomNavigation
var is_sleeping := false

var _target: RoomProp
var _hovered: RoomProp

@onready var alchemist: RoomAlchemist = %Alchemist
@onready var panel: RoomPanel = %Panel
@onready var menu_button: Button = %MenuButton
@onready var _view: SubViewportContainer = %View
@onready var _world: Node2D = %World
@onready var _background: Sprite2D = %Background
@onready var camera: Camera2D = %Camera
@onready var lighting: RoomLighting = %Ambient
@onready var day_indicator: DayIndicator = %DayIndicator
@onready var joystick: TouchJoystick = %Joystick
@onready var action_button: ActionButton = %ActionButton
@onready var _hud: CanvasLayer = %Hud
@onready var _prompt: Label = %Prompt
@onready var _fade: ColorRect = %Fade


func _ready() -> void:
	var blocked: Array[Rect2] = []
	for child in %YSort.get_children():
		if child is RoomFurniture:
			blocked.append(child.get_blocked_rect())
		if child is RoomProp:
			props.append(child)
			child.near_changed.connect(_refresh_highlight)
	navigation = RoomNavigation.new(ROOM_SIZE, blocked, PATH_MARGIN)
	_create_walls()
	_place_alchemist()
	alchemist.arrived.connect(_on_alchemist_arrived)
	alchemist.interrupted.connect(_set_target.bind(null))
	menu_button.pressed.connect(func() -> void: get_tree().change_scene_to_file(BOOTSTRAP_SCENE))
	_view.gui_input.connect(_on_view_input)
	_view.mouse_exited.connect(_set_hovered.bind(null))
	_view.resized.connect(_fit_camera)
	joystick.moved.connect(func(vector: Vector2) -> void: alchemist.stick = vector)
	action_button.used.connect(_on_action_button_used)
	panel.visibility_changed.connect(_refresh_controls)
	player.day_cycle.changed.connect(_on_day_changed)
	_on_day_changed()
	_refresh_controls()
	_fit_camera()
	snap_camera()
	_refresh_highlight()


func _unhandled_key_input(event: InputEvent) -> void:
	if is_sleeping:
		return
	if panel.visible:
		if event.is_action_pressed(&"ui_cancel"):
			panel.close()
	elif event.is_action_pressed(&"interact"):
		var prop := _get_near_prop()
		if prop:
			go_to_prop(prop)


## Idzie w punkt na podłodze.
func go_to_tile(tile: Vector2) -> void:
	_set_target(null)
	alchemist.walk(navigation.find_path(alchemist.tile, tile))


## Podchodzi na skraj sprzętu i dopiero tam uruchamia jego akcję.
func go_to_prop(prop: RoomProp) -> void:
	var path := navigation.find_path_to_edge(alchemist.tile, prop.get_blocked_rect())
	if path.is_empty():
		return
	alchemist.walk(path)
	_set_target(prop)


## Uruchamia sprzęt z miejsca, w którym stoi postać.
func use_prop(prop: RoomProp) -> void:
	alchemist.stop()
	_set_target(null)
	alchemist.look_at_tile(prop.get_blocked_rect().get_center())
	_activate(prop.action)


## Ściemnia ekran, w ciemności przestawia porę dnia i rozjaśnia go z powrotem.
func sleep_until(phase: DayCycle.Phase) -> void:
	if is_sleeping:
		return
	is_sleeping = true
	_refresh_controls()
	_fade.modulate.a = 0.0
	_fade.show()
	var tween := create_tween()
	tween.tween_property(_fade, ^"modulate:a", 1.0, FADE_OUT_TIME)
	tween.tween_callback(player.day_cycle.advance_to.bind(phase))
	tween.tween_interval(DARK_TIME)
	tween.tween_property(_fade, ^"modulate:a", 0.0, FADE_IN_TIME)
	tween.tween_callback(_wake_up)


func get_prop(action: StringName) -> RoomProp:
	for prop in props:
		if prop.action == action:
			return prop
	return null


## Ustawia kadr od razu na postaci, bez dojazdu.
func snap_camera() -> void:
	camera.reset_smoothing()
	camera.reset_physics_interpolation()


## Punkt pokoju pod pozycją na ekranie (we współrzędnych widoku).
func view_to_room(point: Vector2) -> Vector2:
	return _world.get_global_transform_with_canvas().affine_inverse() * (point / _view.stretch_shrink)


## Odwrotność [method view_to_room].
func room_to_view(point: Vector2) -> Vector2:
	return _world.get_global_transform_with_canvas() * point * _view.stretch_shrink


func click(point: Vector2) -> void:
	var prop := _find_prop_at(point)
	if prop:
		go_to_prop(prop)
	else:
		go_to_tile(IsoGrid.to_tile(point))


func _on_view_input(event: InputEvent) -> void:
	# Dotyk przychodzi tu jako emulowana mysz. Przy joysticku nie prowadzi postaci,
	# żeby dwa sposoby chodzenia nigdy ze sobą nie walczyły.
	if event.device == InputEvent.DEVICE_ID_EMULATION and _has_touch_controls():
		return
	if event is InputEventMouseButton:
		if event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			click(view_to_room(event.position))
	elif event is InputEventMouseMotion:
		_set_hovered(_find_prop_at(view_to_room(event.position)))


func _on_alchemist_arrived() -> void:
	if _target:
		use_prop(_target)


func _on_action_button_used() -> void:
	var prop := _get_near_prop()
	if prop:
		use_prop(prop)


func _activate(action: StringName) -> void:
	match action:
		&"cauldron":
			alchemy_requested.emit()
		&"deck":
			panel.show_deck(player.deck.get_cards())
		&"supplies":
			panel.show_supplies(player)
		&"exit":
			panel.show_exit(player, fight_requested.emit)
		&"bed":
			panel.show_sleep(player.day_cycle, sleep_until)
		_:
			push_error("Nieznana akcja sprzętu: %s" % action)


## Sprzęt najbliżej kamery spośród trafionych.
func _find_prop_at(point: Vector2) -> RoomProp:
	var found: RoomProp = null
	for prop in props:
		if prop.is_hit(point) and (found == null or prop.position.y > found.position.y):
			found = prop
	return found


func _get_near_prop() -> RoomProp:
	var nearest: RoomProp = null
	var best := INF
	for prop in props:
		var distance := prop.get_blocked_rect().get_center().distance_squared_to(alchemist.tile)
		if prop.is_near and distance < best:
			nearest = prop
			best = distance
	return nearest


func _set_target(prop: RoomProp) -> void:
	_target = prop
	_refresh_highlight()


func _set_hovered(prop: RoomProp) -> void:
	if prop != _hovered:
		_hovered = prop
		_refresh_highlight()


func _refresh_highlight() -> void:
	var active := _target if _target else _hovered if _hovered else _get_near_prop()
	for prop in props:
		prop.highlighted = prop == active
	_prompt.text = active.title if active else _get_walk_hint()
	var near := _get_near_prop()
	action_button.visible = near != null
	if near:
		action_button.text = near.button_text
		action_button.icon = near.icon


func _get_walk_hint() -> String:
	if _has_touch_controls():
		return "Przesuń kciukiem po lewej stronie, aby iść"
	return "Kliknij podłogę, aby iść (lub WASD)"


func _has_touch_controls() -> bool:
	return preview_touch_controls or TouchJoystick.is_wanted()


func _wake_up() -> void:
	is_sleeping = false
	_fade.hide()
	_refresh_controls()


func _on_day_changed() -> void:
	lighting.apply(player.day_cycle.is_night())
	day_indicator.show_cycle(player.day_cycle)


## Pod otwartym okienkiem i we śnie postać stoi, a joystick znika.
func _refresh_controls() -> void:
	var is_free := not panel.visible and not is_sleeping
	alchemist.set_active(is_free)
	_hud.visible = _has_touch_controls() and is_free


func _place_alchemist() -> void:
	alchemist.tile = START_TILE
	var prop := get_prop(start_at)
	if prop:
		alchemist.tile = navigation.find_path_to_edge(START_TILE, prop.get_blocked_rect())[-1]


## Zatrzymuje kamerę na brzegach pokoju. Gdy kadr jest większy od pokoju, pokój stoi na środku.
func _fit_camera() -> void:
	var view_size := _view.size / _view.stretch_shrink / camera.zoom
	var bounds := Rect2(_background.position, _background.texture.get_size()).grow(CAMERA_MARGIN)
	var slack := (view_size - bounds.size).max(Vector2.ZERO) / 2.0
	bounds = bounds.grow_individual(slack.x, slack.y, slack.x, slack.y)
	camera.limit_left = floori(bounds.position.x)
	camera.limit_top = floori(bounds.position.y)
	camera.limit_right = ceili(bounds.end.x)
	camera.limit_bottom = ceili(bounds.end.y)


## Cztery ściany i ścięte rogi między nimi, żeby postać nie klinowała się w kącie.
func _create_walls() -> void:
	var cut := RoomNavigation.CORNER_CUT
	for plane: Array in [
		[Vector2.ZERO, Vector2(1, 2)], [Vector2.ZERO, Vector2(-1, 2)],
		[ROOM_SIZE, Vector2(-1, -2)], [ROOM_SIZE, Vector2(1, -2)],
		[Vector2(cut, 0), Vector2.DOWN], [ROOM_SIZE - Vector2(cut, 0), Vector2.UP],
		[Vector2(ROOM_SIZE.x - cut, 0), Vector2.LEFT], [Vector2(cut, ROOM_SIZE.y), Vector2.RIGHT],
	]:
		var shape := WorldBoundaryShape2D.new()
		shape.normal = plane[1].normalized()
		shape.distance = shape.normal.dot(IsoGrid.to_screen(plane[0]))
		var collision := CollisionShape2D.new()
		collision.shape = shape
		%Walls.add_child(collision)
