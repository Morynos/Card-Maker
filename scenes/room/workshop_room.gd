class_name WorkshopRoom
extends WorldScreen
## Pokój alchemika, czyli Baza: sprzęty, które otwierają ekrany gry, i drzwi do lasu.
## Pokój jest większy od kadru, więc kamera idzie za postacią.

signal alchemy_requested
## Ekran jest już ciemny.
signal forest_requested
signal test_battle_requested

## Podłoga w kaflach; tak samo w tools/room/generate_room.py (SIZE).
const ROOM_SIZE := Vector2(12.0, 12.0)
const START_TILE := Vector2(6.6, 6.0)
## Pusty pas wokół pokoju, do którego dojeżdża kamera (piksele pokoju).
const CAMERA_MARGIN := 8.0

## Akcja sprzętu, przy którym zaczyna postać (np. po powrocie z kotła).
var start_at: StringName

@onready var panel: RoomPanel = %Panel
@onready var collection: CardCollectionOverlay = %Collection
@onready var _background: Sprite2D = %Background


func _ready() -> void:
	super()
	panel.visibility_changed.connect(_refresh_controls)
	collection.visibility_changed.connect(_refresh_controls)
	collection.test_battle_requested.connect(test_battle_requested.emit)
	%TestBattleButton.pressed.connect(test_battle_requested.emit)
	collection.deck_requested.connect(func() -> void: panel.show_deck(player.deck.get_cards()))


func _unhandled_key_input(event: InputEvent) -> void:
	if panel.visible:
		if event.is_action_pressed(&"ui_cancel"):
			panel.close()
	elif collection.visible:
		if event.is_action_pressed(&"ui_cancel"):
			collection.go_back()
	else:
		super(event)


## Ściemnia ekran, w ciemności przestawia porę dnia i rozjaśnia go z powrotem.
func sleep_until(phase: DayCycle.Phase) -> void:
	fade_out(func() -> void:
		player.day_cycle.advance_to(phase)
		fade_in()
	)


func _activate(action: StringName) -> void:
	match action:
		&"cauldron":
			alchemy_requested.emit()
		&"deck":
			collection.open()
		&"supplies":
			panel.show_supplies(player)
		&"exit":
			fade_out(forest_requested.emit)
		&"bed":
			panel.show_sleep(player.day_cycle, sleep_until)
		_:
			super(action)


## Pod otwartym okienkiem albo kolekcją postać też stoi.
func _is_free() -> bool:
	return super() and not panel.visible and not collection.visible


func _create_navigation() -> TileNavigation:
	var blocked: Array[Rect2] = []
	for child in %YSort.get_children():
		if child is RoomFurniture:
			blocked.append(child.get_blocked_rect())
	return RoomNavigation.new(ROOM_SIZE, blocked, PATH_MARGIN)


func _place_alchemist() -> void:
	alchemist.tile = START_TILE
	var prop := get_prop(start_at)
	if prop:
		alchemist.tile = navigation.find_path_to_edge(START_TILE, prop.get_use_rect())[-1]


func _get_view_bounds() -> Rect2:
	return Rect2(_background.position, _background.texture.get_size()).grow(CAMERA_MARGIN)


## Cztery ściany i ścięte rogi między nimi, żeby postać nie klinowała się w kącie.
func _build_world() -> void:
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
