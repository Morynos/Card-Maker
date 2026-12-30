class_name RoomFurniture
extends StaticBody2D
## Mebel w pokoju. Pivot leży na podłodze, więc działa pod Y-sortem.
##
## Kolizja i cień powstają z [member footprint]; scena podaje tylko sprite ze SpriteKilna.

## Zaokrąglenie rogów kolizji w kaflach: postać ześlizguje się po rogu, zamiast o niego haczyć.
const CORNER_RADIUS := 0.4
## Szczelina przy ścianie węższa niż tyle kafli jest zamknięta, żeby stopy w niej nie utknęły.
const WALL_GAP := 0.3
const SHADOW_COLOR := Color(0.04, 0.02, 0.06, 0.42)

## Pozycja pivotu w kaflach.
@export var tile: Vector2
## Zajęta podłoga w kaflach, względem [member tile].
@export var footprint: Rect2
## Mebel okrągły: kolizja i cień to koło wpisane w [member footprint].
@export var is_round := false
@export var casts_shadow := true
## Mebel w licu ściany (drzwi) nie ma kolizji: jego próg zatrzymywałby postać sunącą wzdłuż ściany.
@export var is_solid := true
## Mebel w pokoju przylega do ścian, jeśli stoi tuż przy nich; budynek w lesie nie ma do czego.
@export var joins_walls := true


func _ready() -> void:
	position = IsoGrid.to_screen(tile)
	$Collision.polygon = get_collision_outline()
	$Collision.disabled = not is_solid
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


## Obrys kolizji w pikselach: jak zajęta podłoga, ale z zaokrąglonymi rogami.
func get_collision_outline() -> PackedVector2Array:
	if is_round:
		return get_outline()
	if not joins_walls:
		return IsoGrid.rounded_rect_to_polygon(footprint, CORNER_RADIUS)
	var rect := footprint
	var room := Rect2(-tile, WorkshopRoom.ROOM_SIZE)
	# Bok przy ścianie wchodzi w nią, więc rogi po tej stronie chowają się za ścianą.
	if rect.position.x - room.position.x < WALL_GAP:
		rect = rect.grow_side(SIDE_LEFT, CORNER_RADIUS + WALL_GAP)
	if rect.position.y - room.position.y < WALL_GAP:
		rect = rect.grow_side(SIDE_TOP, CORNER_RADIUS + WALL_GAP)
	if room.end.x - rect.end.x < WALL_GAP:
		rect = rect.grow_side(SIDE_RIGHT, CORNER_RADIUS + WALL_GAP)
	if room.end.y - rect.end.y < WALL_GAP:
		rect = rect.grow_side(SIDE_BOTTOM, CORNER_RADIUS + WALL_GAP)
	return IsoGrid.rounded_rect_to_polygon(rect, CORNER_RADIUS)


## Obrys zajętej podłogi w pikselach, powiększony o [param margin] kafli.
func get_outline(margin := 0.0) -> PackedVector2Array:
	if not is_round:
		return IsoGrid.rect_to_polygon(footprint.grow(margin))
	var circle := IsoGrid.circle_to_polygon(footprint.size.x / 2.0 + margin, 24)
	return Transform2D(0.0, IsoGrid.to_screen(footprint.get_center())) * circle
