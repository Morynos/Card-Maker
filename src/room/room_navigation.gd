class_name RoomNavigation
extends TileNavigation
## Podłoga pokoju: prostokąt ze ściętymi rogami i prostokątne meble.

const CELL := 0.25
## Ścięcie rogów pokoju w kaflach; takie same mają ściany w [WorkshopRoom].
const CORNER_CUT := 0.6

var _bounds: Rect2
var _blocked: Array[Rect2] = []


## [param margin] to odstęp środka postaci od ścian i mebli.
func _init(room_size: Vector2, furniture: Array[Rect2], margin: float) -> void:
	_margin = margin
	_bounds = Rect2(Vector2.ZERO, room_size).grow(-margin)
	for rect in furniture:
		_blocked.append(rect.grow(margin))
	_build(Rect2(Vector2.ZERO, room_size), CELL)


func is_walkable(tile: Vector2) -> bool:
	if not _bounds.has_point(tile):
		return false
	var to_edge := (tile - _bounds.position).min(_bounds.end - tile)
	if to_edge.x + to_edge.y < CORNER_CUT:
		return false
	for rect in _blocked:
		if rect.has_point(tile):
			return false
	return true
