class_name RoomProp
extends RoomFurniture
## Mebel ze strefą interakcji.
##
## Strefa i podświetlenie też powstają z [member footprint] albo z [member use_area].

## Alchemik wszedł do strefy albo z niej wyszedł.
signal near_changed

const ZONE_MARGIN := 0.75
const GLOW_COLOR := Color("66e0d2")
const HIGHLIGHT := Color(1.18, 1.18, 1.18)
const BOB_PERIOD := 0.9

## Co uruchamia sprzęt; rozdziela to [WorldScreen].
@export var action: StringName
@export var title: String
## Krótki napis na przycisku akcji.
@export var button_text: String
## Ikonka nad sprzętem i na przycisku akcji. To właściwość, a nie nadpisany węzeł `Icon`,
## bo eksport gry gubi nadpisania węzłów z wnętrza instancji.
@export var icon: Texture2D
@export var icon_position: Vector2
## Miejsce użycia w kaflach względem [member tile], gdy to tylko część obiektu (drzwi chaty).
## Puste oznacza cały [member footprint].
@export var use_area: Rect2

var is_near := false
var highlighted := false:
	set(value):
		highlighted = value
		_glow.visible = value
		sprite.modulate = HIGHLIGHT if value else Color.WHITE

var _time := 0.0
var _opaque: BitMap

@onready var sprite: KilnSprite2D = $Sprite
@onready var zone: Area2D = $Zone
@onready var _icon: Sprite2D = $Icon
@onready var _glow: Node2D = $Glow


func _ready() -> void:
	super()
	$Zone/Collision.polygon = IsoGrid.rect_to_polygon(_get_use_footprint().grow(ZONE_MARGIN))
	var outline := IsoGrid.rect_to_polygon(use_area) if use_area else get_outline(0.16)
	$Glow/Fill.polygon = outline
	$Glow/Fill.color = Color(GLOW_COLOR, 0.16)
	$Glow/Line.points = outline
	$Glow/Line.default_color = Color(GLOW_COLOR, 0.75)
	_icon.texture = icon
	_icon.position = icon_position
	_glow.hide()
	zone.body_entered.connect(_on_body_changed.bind(true))
	zone.body_exited.connect(_on_body_changed.bind(false))


func _process(delta: float) -> void:
	_time = fmod(_time + delta, BOB_PERIOD) if highlighted else 0.0
	_icon.position.y = icon_position.y - (2.0 if _time > BOB_PERIOD / 2.0 else 0.0)


## Miejsce, do którego się podchodzi, w kaflach świata.
func get_use_rect() -> Rect2:
	var area := _get_use_footprint()
	return Rect2(tile + area.position, area.size)


## Czy punkt (w pikselach pokoju) trafia w widoczny piksel sprzętu albo w ikonkę.
func is_hit(point: Vector2) -> bool:
	var local := point - position
	if _icon.get_rect().has_point(local - _icon.position):
		return true
	if _opaque == null:
		_opaque = BitMap.new()
		var frame := sprite.sprite_frames.get_frame_texture(sprite.animation, 0)
		_opaque.create_from_image_alpha(frame.get_image())
	var pixel := Vector2i((local - sprite.position - sprite.offset).floor())
	return Rect2i(Vector2i.ZERO, _opaque.get_size()).has_point(pixel) and _opaque.get_bitv(pixel)


func _get_use_footprint() -> Rect2:
	return use_area if use_area else footprint


func _on_body_changed(body: Node2D, entered: bool) -> void:
	if body is RoomAlchemist:
		is_near = entered
		near_changed.emit()
