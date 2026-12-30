class_name RoomProp
extends StaticBody2D
## Sprzęt w pokoju ze strefą interakcji. Pivot leży na podłodze, więc działa pod Y-sortem.
##
## Kolizja, strefa, cień i podświetlenie powstają z [member footprint]; scena podaje tylko
## sprite z SpriteKilna (węzeł `Sprite`) i ikonkę (`Icon`).

## Alchemik wszedł do strefy albo z niej wyszedł.
signal near_changed

const ZONE_MARGIN := 0.75
const SHADOW_COLOR := Color(0.04, 0.02, 0.06, 0.42)
const GLOW_COLOR := Color("66e0d2")
const HIGHLIGHT := Color(1.18, 1.18, 1.18)
const BOB_PERIOD := 0.9

## Co uruchamia sprzęt; rozdziela to [WorkshopRoom].
@export var action: StringName
@export var title: String
## Pozycja pivotu w kaflach.
@export var tile: Vector2
## Zajęta podłoga w kaflach, względem [member tile].
@export var footprint: Rect2
@export var casts_shadow := true

var is_near := false
var highlighted := false:
	set(value):
		highlighted = value
		_glow.visible = value
		sprite.modulate = HIGHLIGHT if value else Color.WHITE

var _time := 0.0
var _opaque: BitMap
var _icon_y: float

@onready var sprite: KilnSprite2D = $Sprite
@onready var zone: Area2D = $Zone
@onready var _icon: Sprite2D = $Icon
@onready var _glow: Node2D = $Glow


func _ready() -> void:
	position = IsoGrid.to_screen(tile)
	$Collision.polygon = IsoGrid.rect_to_polygon(footprint)
	$Zone/Collision.polygon = IsoGrid.rect_to_polygon(footprint.grow(ZONE_MARGIN))
	$Shadow.visible = casts_shadow
	$Shadow.color = SHADOW_COLOR
	# Światło pada z lewej góry, więc cień wychodzi w prawo-dół.
	$Shadow.polygon = IsoGrid.rect_to_polygon(footprint.grow(0.04).grow_side(SIDE_RIGHT, 0.2))
	var outline := IsoGrid.rect_to_polygon(footprint.grow(0.16))
	$Glow/Fill.polygon = outline
	$Glow/Fill.color = Color(GLOW_COLOR, 0.16)
	$Glow/Line.points = outline
	$Glow/Line.default_color = Color(GLOW_COLOR, 0.75)
	_icon_y = _icon.position.y
	_glow.hide()
	zone.body_entered.connect(_on_body_changed.bind(true))
	zone.body_exited.connect(_on_body_changed.bind(false))


func _process(delta: float) -> void:
	_time = fmod(_time + delta, BOB_PERIOD) if highlighted else 0.0
	_icon.position.y = _icon_y - (2.0 if _time > BOB_PERIOD / 2.0 else 0.0)


## Zajęta podłoga w kaflach pokoju.
func get_blocked_rect() -> Rect2:
	return Rect2(tile + footprint.position, footprint.size)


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


func _on_body_changed(body: Node2D, entered: bool) -> void:
	if body is RoomAlchemist:
		is_near = entered
		near_changed.emit()
