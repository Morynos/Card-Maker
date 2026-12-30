class_name WorldScreen
extends Control
## Wspólna część miejsc, po których chodzi alchemik (chata, las): sterowanie, kamera, HUD,
## podświetlanie obiektów, pora dnia i ściemnianie. Scena miejsca dziedziczy po world_screen.tscn,
## dokłada swoje tło, światło (`%Ambient`) i obiekty, a skrypt nadpisuje metody opisane niżej.
##
## Świat rysuje się w SubViewporcie wielkości ekranu, a kamera powiększa go dwa razy. Piksele
## grafiki mają tę samą wielkość, ale ruch ma krok drobniejszy od nich, więc nie szarpie.

const BOOTSTRAP_SCENE := "res://scenes/bootstrap/bootstrap.tscn"
## Zapas ponad promień postaci, żeby droga nie ocierała się o przeszkody.
const PATH_MARGIN := RoomAlchemist.RADIUS + 0.06
## Ściemnienie, ciemność i rozjaśnienie w sekundach.
const FADE_OUT_TIME := 0.5
const DARK_TIME := 0.35
const FADE_IN_TIME := 0.7

## Pokazuje joystick i przycisk akcji także bez ekranu dotykowego (podgląd na PC).
@export var preview_touch_controls := false

## Trzeba ustawić przed dodaniem do drzewa.
var player: PlayerState
## Miejsce zaczyna od czerni, bo poprzednie właśnie się ściemniło.
var starts_dark := false
var props: Array[RoomProp] = []
## Powstaje przy pierwszym użyciu: na ekranie dotykowym nikt nie prowadzi postaci kliknięciem.
var navigation: TileNavigation:
	get:
		if navigation == null:
			navigation = _create_navigation()
		return navigation
var is_fading := false

var _target: RoomProp
var _hovered: RoomProp

@onready var alchemist: RoomAlchemist = %Alchemist
@onready var menu_button: Button = %MenuButton
@onready var _view: SubViewportContainer = %View
@onready var _world: Node2D = %World
@onready var camera: Camera2D = %Camera
@onready var lighting: RoomLighting = %Ambient
@onready var day_indicator: DayIndicator = %DayIndicator
@onready var joystick: TouchJoystick = %Joystick
@onready var action_button: ActionButton = %ActionButton
@onready var _hud: CanvasLayer = %Hud
@onready var _prompt: Label = %Prompt
@onready var _fade: ColorRect = %Fade


func _ready() -> void:
	for child in %YSort.get_children():
		if child is RoomProp:
			props.append(child)
			child.near_changed.connect(_refresh_highlight)
	_build_world()
	_place_alchemist()
	alchemist.arrived.connect(_on_alchemist_arrived)
	alchemist.interrupted.connect(_set_target.bind(null))
	menu_button.pressed.connect(func() -> void: get_tree().change_scene_to_file(BOOTSTRAP_SCENE))
	_view.gui_input.connect(_on_view_input)
	_view.mouse_exited.connect(_set_hovered.bind(null))
	_view.resized.connect(_fit_camera)
	joystick.moved.connect(func(vector: Vector2) -> void: alchemist.stick = vector)
	action_button.used.connect(_on_action_button_used)
	player.day_cycle.changed.connect(_on_day_changed)
	_on_day_changed()
	_refresh_controls()
	_fit_camera()
	snap_camera()
	_refresh_highlight()
	if starts_dark:
		fade_in()


func _unhandled_key_input(event: InputEvent) -> void:
	if _is_free() and event.is_action_pressed(&"interact"):
		var prop := _get_near_prop()
		if prop:
			go_to_prop(prop)


# Do nadpisania w scenie miejsca:


## Tworzy to, czego nie ma w scenie: ściany, granice, obiekty z danych.
func _build_world() -> void:
	pass


func _create_navigation() -> TileNavigation:
	return TileNavigation.new()


func _place_alchemist() -> void:
	pass


## Obszar w pikselach świata, poza który nie wyjeżdża kadr.
func _get_view_bounds() -> Rect2:
	return Rect2()


## Uruchamia obiekt o danej [member RoomProp.action].
func _activate(action: StringName) -> void:
	push_error("Nieznana akcja sprzętu: %s" % action)


## Czy gracz może teraz chodzić.
func _is_free() -> bool:
	return not is_fading


# Chodzenie i obiekty:


## Idzie w punkt na podłodze.
func go_to_tile(tile: Vector2) -> void:
	_set_target(null)
	alchemist.walk(navigation.find_path(alchemist.tile, tile))


## Podchodzi na skraj sprzętu i dopiero tam uruchamia jego akcję.
func go_to_prop(prop: RoomProp) -> void:
	var path := navigation.find_path_to_edge(alchemist.tile, prop.get_use_rect())
	if path.is_empty():
		return
	alchemist.walk(path)
	_set_target(prop)


## Uruchamia sprzęt z miejsca, w którym stoi postać.
func use_prop(prop: RoomProp) -> void:
	alchemist.stop()
	_set_target(null)
	alchemist.look_at_tile(prop.get_use_rect().get_center())
	_activate(prop.action)


func get_prop(action: StringName) -> RoomProp:
	for prop in props:
		if prop.action == action:
			return prop
	return null


## Ściemnia ekran i w pełnej ciemności woła [param on_dark]. Gracz jest zablokowany,
## dopóki miejsce się nie rozjaśni przez [method fade_in] albo nie zniknie.
func fade_out(on_dark: Callable) -> void:
	if is_fading:
		return
	is_fading = true
	_refresh_controls()
	_fade.modulate.a = 0.0
	_fade.show()
	var tween := create_tween()
	tween.tween_property(_fade, ^"modulate:a", 1.0, FADE_OUT_TIME)
	tween.tween_callback(on_dark)


## Rozjaśnia ekran z czerni i oddaje sterowanie.
func fade_in() -> void:
	is_fading = true
	_refresh_controls()
	_fade.modulate.a = 1.0
	_fade.show()
	var tween := create_tween()
	tween.tween_interval(DARK_TIME)
	tween.tween_property(_fade, ^"modulate:a", 0.0, FADE_IN_TIME)
	tween.tween_callback(_end_fade)


## Ustawia kadr od razu na postaci, bez dojazdu.
func snap_camera() -> void:
	camera.reset_smoothing()
	camera.reset_physics_interpolation()


## Punkt świata pod pozycją na ekranie (we współrzędnych widoku).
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
		var distance := prop.get_use_rect().get_center().distance_squared_to(alchemist.tile)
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
		action_button.show_action(near.button_text, near.icon)


func _get_walk_hint() -> String:
	if _has_touch_controls():
		return "Przesuń kciukiem po lewej stronie, aby iść"
	return "Kliknij podłogę, aby iść (lub WASD)"


func _has_touch_controls() -> bool:
	return preview_touch_controls or TouchJoystick.is_wanted()


func _end_fade() -> void:
	is_fading = false
	_fade.hide()
	_refresh_controls()


func _on_day_changed() -> void:
	lighting.apply(player.day_cycle.is_night())
	day_indicator.show_cycle(player.day_cycle)


## Gdy gracz nie może chodzić, postać stoi, a joystick znika.
func _refresh_controls() -> void:
	alchemist.set_active(_is_free())
	_hud.visible = _has_touch_controls() and _is_free()


## Zatrzymuje kamerę na brzegach miejsca. Gdy kadr jest od niego większy, miejsce stoi na środku.
func _fit_camera() -> void:
	var view_size := _view.size / _view.stretch_shrink / camera.zoom
	var bounds := _get_view_bounds()
	var slack := (view_size - bounds.size).max(Vector2.ZERO) / 2.0
	bounds = bounds.grow_individual(slack.x, slack.y, slack.x, slack.y)
	camera.limit_left = floori(bounds.position.x)
	camera.limit_top = floori(bounds.position.y)
	camera.limit_right = ceili(bounds.end.x)
	camera.limit_bottom = ceili(bounds.end.y)
