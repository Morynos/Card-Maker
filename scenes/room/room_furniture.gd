class_name RoomFurniture
extends StaticBody2D
## Mebel w pokoju. Pivot leży na podłodze, więc działa pod Y-sortem.
##
## Kolizja i cień powstają z [member footprint]; scena podaje tylko sprite ze SpriteKilna.

const SHADOW_COLOR := Color(0.04, 0.02, 0.06, 0.42)

## Pozycja pivotu w kaflach.
@export var tile: Vector2
## Zajęta podłoga w kaflach, względem [member tile].
@export var footprint: Rect2
## Mebel okrągły: kolizja i cień to koło wpisane w [member footprint].
@export var is_round := false
@export var casts_shadow := true


func _ready() -> void:
	position = IsoGrid.to_screen(tile)
	$Collision.polygon = get_outline()
	$Shadow.visible = casts_shadow
	$Shadow.color = SHADOW_COLOR
	# Światło pada z lewej góry, więc cień wychodzi w prawo-dół.
	if is_round:
		$Shadow.polygon = get_outline(0.06)
		$Shadow.position = IsoGrid.to_screen(Vector2(0.1, 0.0))
	else:
		$Shadow.polygon = IsoGrid.rect_to_polygon(footprint.grow(0.04).grow_side(SIDE_RIGHT, 0.2))


## Zajęta podłoga w kaflach pokoju.
func get_blocked_rect() -> Rect2:
	return Rect2(tile + footprint.position, footprint.size)


## Obrys zajętej podłogi w pikselach, powiększony o [param margin] kafli.
func get_outline(margin := 0.0) -> PackedVector2Array:
	if not is_round:
		return IsoGrid.rect_to_polygon(footprint.grow(margin))
	var circle := IsoGrid.circle_to_polygon(footprint.size.x / 2.0 + margin, 24)
	return Transform2D(0.0, IsoGrid.to_screen(footprint.get_center())) * circle
