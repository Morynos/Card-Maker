class_name WorkshopRoom
extends Control
## Pokój alchemika, czyli Baza: chodzenie i sprzęty, które otwierają ekrany gry.
##
## Świat rysuje się w SubViewporcie dwa razy mniejszym od ekranu, dzięki czemu wszystkie
## piksele mają tę samą wielkość.

signal alchemy_requested
signal fight_requested

const BOOTSTRAP_SCENE := "res://scenes/bootstrap/bootstrap.tscn"
## Podłoga w kaflach; tak samo w tools/room/generate_room.py (SIZE).
const ROOM_SIZE := Vector2(9.0, 9.0)
## Zapas ponad promień postaci, żeby droga nie ocierała się o meble.
const PATH_MARGIN := RoomAlchemist.RADIUS + 0.06
const START_TILE := Vector2(5.0, 5.0)

## Trzeba ustawić przed dodaniem do drzewa.
var player: PlayerState
## Akcja sprzętu, przy którym zaczyna postać (np. po powrocie z kotła).
var start_at: StringName
var props: Array[RoomProp] = []
var navigation: RoomNavigation

var _target: RoomProp
var _hovered: RoomProp

@onready var alchemist: RoomAlchemist = %Alchemist
@onready var panel: RoomPanel = %Panel
@onready var menu_button: Button = %MenuButton
@onready var _view: SubViewportContainer = %View
@onready var _world: Node2D = %World
@onready var _background: Sprite2D = %Background
@onready var _prompt: Label = %Prompt


func _ready() -> void:
	var blocked: Array[Rect2] = []
	for child in %YSort.get_children():
		if child is RoomProp:
			props.append(child)
			blocked.append(child.get_blocked_rect())
			child.near_changed.connect(_refresh_highlight)
	navigation = RoomNavigation.new(ROOM_SIZE, blocked, PATH_MARGIN)
	_create_walls()
	_place_alchemist()
	alchemist.arrived.connect(_on_alchemist_arrived)
	alchemist.interrupted.connect(_set_target.bind(null))
	menu_button.pressed.connect(func() -> void: get_tree().change_scene_to_file(BOOTSTRAP_SCENE))
	_view.gui_input.connect(_on_view_input)
	_view.mouse_exited.connect(_set_hovered.bind(null))
	_view.resized.connect(_center_world)
	panel.visibility_changed.connect(_on_panel_visibility_changed)
	_center_world()
	_refresh_highlight()


func _unhandled_key_input(event: InputEvent) -> void:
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


func get_prop(action: StringName) -> RoomProp:
	for prop in props:
		if prop.action == action:
			return prop
	return null


## Punkt pokoju pod pozycją na ekranie (we współrzędnych widoku).
func view_to_room(point: Vector2) -> Vector2:
	return point / _view.stretch_shrink - _world.position


func click(point: Vector2) -> void:
	var prop := _find_prop_at(point)
	if prop:
		go_to_prop(prop)
	else:
		go_to_tile(IsoGrid.to_tile(point))


func _on_view_input(event: InputEvent) -> void:
	# Dotyk przychodzi tu jako emulowana mysz.
	if event is InputEventMouseButton:
		if event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			click(view_to_room(event.position))
	elif event is InputEventMouseMotion:
		_set_hovered(_find_prop_at(view_to_room(event.position)))


func _on_alchemist_arrived() -> void:
	if _target == null:
		return
	var prop := _target
	_set_target(null)
	alchemist.look_at_tile(prop.get_blocked_rect().get_center())
	_activate(prop.action)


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
	_prompt.text = active.title if active else "Dotknij podłogi, aby iść (lub WASD)"


func _on_panel_visibility_changed() -> void:
	# Pod otwartym okienkiem postać nie reaguje na klawisze.
	alchemist.set_physics_process(not panel.visible)
	if panel.visible:
		alchemist.sprite.play_anim(&"idle")


func _place_alchemist() -> void:
	alchemist.tile = START_TILE
	var prop := get_prop(start_at)
	if prop:
		alchemist.tile = navigation.find_path_to_edge(START_TILE, prop.get_blocked_rect())[-1]


func _center_world() -> void:
	var view_size := _view.size / _view.stretch_shrink
	_world.position = ((view_size - _background.texture.get_size()) / 2.0 - _background.position).round()


func _create_walls() -> void:
	for plane: Array in [
		[Vector2.ZERO, Vector2(1, 2)], [Vector2.ZERO, Vector2(-1, 2)],
		[ROOM_SIZE, Vector2(-1, -2)], [ROOM_SIZE, Vector2(1, -2)],
	]:
		var shape := WorldBoundaryShape2D.new()
		shape.normal = plane[1].normalized()
		shape.distance = shape.normal.dot(IsoGrid.to_screen(plane[0]))
		var collision := CollisionShape2D.new()
		collision.shape = shape
		%Walls.add_child(collision)
