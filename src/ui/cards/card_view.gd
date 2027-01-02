class_name CardView
extends Control
## Karta złożona z danych: portret pod ramką, nazwa na wstędze i cztery statystyki w slotach.
## Obraca się na tył wokół pionowej osi.

signal pressed
signal flipped(is_face_up: bool)

## Rozmiar card_front.png i card_back.png.
const CARD_SIZE := Vector2(192, 288)
const HALF_FLIP_TIME := 0.16
## Dalsze przesunięcie palca to przewijanie listy, a nie dotknięcie karty.
const TAP_DISTANCE := 16.0

@export var definition: UnitDefinition:
	set(value):
		definition = value
		if is_node_ready():
			_refresh()
## Całkowite powiększenie, żeby piksele karty pozostały równe.
@export_range(1, 4) var pixel_scale: int = 1:
	set(value):
		pixel_scale = value
		if is_node_ready():
			_resize()

var is_face_up := true

var _tween: Tween
var _is_pressed := false
var _press_position: Vector2

@onready var _body: Control = $Body
@onready var _flip: Control = $Body/Flip
@onready var _front: Control = %Front
@onready var _back: TextureRect = %Back
@onready var _portrait: TextureRect = %Portrait
@onready var _placeholder: Polygon2D = %Placeholder
@onready var _rarity: TextureRect = %Rarity
@onready var _name: Label = %Name


func _ready() -> void:
	_resize()
	_refresh()


func _gui_input(event: InputEvent) -> void:
	if not (event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT):
		return
	# Zdarzenie idzie dalej do przewijanej listy, dlatego karta reaguje dopiero na puszczenie.
	if event.pressed:
		_is_pressed = true
		_press_position = event.global_position
	elif _is_pressed:
		_is_pressed = false
		if event.global_position.distance_to(_press_position) <= TAP_DISTANCE:
			pressed.emit()


func _notification(what: int) -> void:
	if what == NOTIFICATION_SCROLL_BEGIN:
		_is_pressed = false


## Obraca kartę na drugą stronę; w trakcie obrotu zawraca.
func flip() -> void:
	is_face_up = not is_face_up
	if _tween:
		_tween.kill()
	_tween = create_tween()
	_tween.tween_property(_flip, ^"scale:x", 0.0, HALF_FLIP_TIME * _flip.scale.x) \
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	_tween.tween_callback(_show_face)
	_tween.tween_property(_flip, ^"scale:x", 1.0, HALF_FLIP_TIME) \
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	_tween.tween_callback(func() -> void: flipped.emit(is_face_up))


## Ustawia stronę od razu, bez animacji.
func set_face_up(face_up: bool) -> void:
	if _tween:
		_tween.kill()
	is_face_up = face_up
	_flip.scale.x = 1.0
	_show_face()


func _show_face() -> void:
	_front.visible = is_face_up
	_back.visible = not is_face_up


func _resize() -> void:
	custom_minimum_size = CARD_SIZE * pixel_scale
	_body.scale = Vector2.ONE * pixel_scale


func _refresh() -> void:
	if definition == null:
		return
	_portrait.texture = definition.portrait
	# Starsze karty nie mają portretu, więc pokazują swój kształt.
	_placeholder.visible = definition.portrait == null
	_placeholder.polygon = UnitShape.get_points(definition.shape, 40.0)
	_placeholder.color = definition.color
	_name.text = definition.display_name
	_rarity.modulate = CardText.RARITY_COLORS[definition.rarity]
	%Hp.text = str(definition.hp)
	%Atk.text = str(definition.atk)
	%Def.text = str(definition.defense)
	%Mp.text = str(definition.mana)
