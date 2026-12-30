class_name ForestNavigation
extends TileNavigation
## Las: teren wewnątrz gładkich granic z [ForestLayout], z omijaniem pni, głazów i chaty.
##
## Granice mają setki punktów, więc sprawdzamy je raz, przy budowie siatki, a potem czytamy siatkę.

const CELL := 0.5
## Punkt może leżeć w rogu oczka, więc przeszkody są w siatce trochę szersze.
const CELL_MARGIN := 0.15

var _map: Rect2
var _inside: Array[PackedVector2Array] = []
var _thickets: Array[PackedVector2Array] = []
var _blocked: Array[Rect2] = []


func _init(layout: ForestLayout, buildings: Array[Rect2], margin: float) -> void:
	_margin = margin
	_map = Rect2(Vector2.ZERO, layout.size)
	var gap := margin + CELL_MARGIN
	for i in layout.outlines.size():
		var tiles := PackedVector2Array()
		for point in layout.outlines[i]:
			tiles.append(IsoGrid.to_tile(point))
		if i == 0:
			_inside.append_array(Geometry2D.offset_polygon(tiles, -gap))
		else:
			_thickets.append_array(Geometry2D.offset_polygon(tiles, gap))
	for rect in buildings:
		_blocked.append(rect.grow(gap))
	var bounds := Rect2(IsoGrid.to_tile(Vector2.ZERO), Vector2.ZERO)
	for corner: Vector2 in [Vector2(_map.end.x, 0.0), _map.end, Vector2(0.0, _map.end.y)]:
		bounds = bounds.expand(IsoGrid.to_tile(corner))
	_build(bounds, CELL)
	for id in layout.solid_ids:
		_block_circle(IsoGrid.to_tile(layout.positions[id]), layout.get_kind(id).radius + gap)


func is_walkable(tile: Vector2) -> bool:
	var id := Vector2i((tile / CELL).floor())
	return _astar.region.has_point(id) and not _astar.is_point_solid(id)


func _is_cell_free(tile: Vector2) -> bool:
	if not _map.has_point(IsoGrid.to_screen(tile)):
		return false
	for rect in _blocked:
		if rect.has_point(tile):
			return false
	var contains := func(polygon: PackedVector2Array) -> bool:
		return Geometry2D.is_point_in_polygon(tile, polygon)
	return _inside.any(contains) and not _thickets.any(contains)


func _block_circle(center: Vector2, radius: float) -> void:
	var first := Vector2i(((center - Vector2.ONE * radius) / CELL).floor())
	var last := Vector2i(((center + Vector2.ONE * radius) / CELL).floor())
	for x in range(first.x, last.x + 1):
		for y in range(first.y, last.y + 1):
			var id := Vector2i(x, y)
			if _astar.region.has_point(id) and _astar.get_point_position(id).distance_to(center) < radius:
				_astar.set_point_solid(id)
