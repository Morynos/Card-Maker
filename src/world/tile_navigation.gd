class_name TileNavigation
extends RefCounted
## Szuka drogi po podłodze z omijaniem przeszkód. Wszystkie punkty są w kaflach.
## Co jest wolne, mówi klasa pochodna w [method is_walkable].

## Krok sprawdzania, czy odcinek jest wolny, względem oczka siatki.
const SIGHT_STEP := 0.32
## O ile punktów drogi naprzód szuka się skrótu.
const SIGHT_POINTS := 40

## Odstęp środka postaci od przeszkód.
var _margin: float
var _cell: float
var _astar := AStarGrid2D.new()


func is_walkable(_tile: Vector2) -> bool:
	return true


## Punkty do przejścia bez startowego. Gdy cel jest zajęty, prowadzi najbliżej jak się da;
## pusta tablica oznacza brak drogi.
func find_path(from: Vector2, to: Vector2) -> PackedVector2Array:
	var goal := to if is_walkable(to) else _astar.get_point_position(_nearest_cell(to))
	if _is_clear(from, goal):
		return PackedVector2Array([goal])
	var cells := _astar.get_point_path(_nearest_cell(from), _nearest_cell(goal))
	if cells.is_empty():
		return cells
	cells.append(goal)
	return _smooth(from, cells)


## Droga na skraj mebla: do środka tego boku, do którego jest najbliżej.
func find_path_to_edge(from: Vector2, furniture: Rect2) -> PackedVector2Array:
	var best := PackedVector2Array()
	var best_length := INF
	var edge := furniture.grow(_margin + 0.02)
	var center := edge.get_center()
	for spot: Vector2 in [
		Vector2(center.x, edge.end.y), Vector2(edge.end.x, center.y),
		Vector2(center.x, edge.position.y), Vector2(edge.position.x, center.y),
	]:
		if not is_walkable(spot):
			continue
		var path := find_path(from, spot)
		var length := _length(from, path)
		if not path.is_empty() and length < best_length:
			best = path
			best_length = length
	return best


## Buduje siatkę o oczku [param cell] nad obszarem [param bounds].
func _build(bounds: Rect2, cell: float) -> void:
	_cell = cell
	var first := Vector2i((bounds.position / cell).floor())
	_astar.region = Rect2i(first, Vector2i((bounds.end / cell).ceil()) - first)
	_astar.cell_size = Vector2(cell, cell)
	_astar.offset = Vector2(cell, cell) / 2.0
	_astar.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	_astar.update()
	for x in range(_astar.region.position.x, _astar.region.end.x):
		for y in range(_astar.region.position.y, _astar.region.end.y):
			var id := Vector2i(x, y)
			_astar.set_point_solid(id, not _is_cell_free(_astar.get_point_position(id)))


## Czy środek oczka siatki jest wolny; pytane tylko przy budowie.
func _is_cell_free(tile: Vector2) -> bool:
	return is_walkable(tile)


func _nearest_cell(tile: Vector2) -> Vector2i:
	var best := Vector2i.ZERO
	var best_distance := INF
	for x in range(_astar.region.position.x, _astar.region.end.x):
		for y in range(_astar.region.position.y, _astar.region.end.y):
			var id := Vector2i(x, y)
			var distance := _astar.get_point_position(id).distance_squared_to(tile)
			if distance < best_distance and not _astar.is_point_solid(id):
				best = id
				best_distance = distance
	return best


## Wycina zbędne zakręty: z każdego punktu idzie do najdalszego widocznego.
func _smooth(from: Vector2, points: PackedVector2Array) -> PackedVector2Array:
	var path := PackedVector2Array()
	var current := from
	var i := 0
	while i < points.size():
		var next := i
		for j in range(mini(points.size() - 1, i + SIGHT_POINTS), i, -1):
			if _is_clear(current, points[j]):
				next = j
				break
		current = points[next]
		path.append(current)
		i = next + 1
	return path


func _is_clear(from: Vector2, to: Vector2) -> bool:
	var steps := ceili(from.distance_to(to) / (_cell * SIGHT_STEP))
	for i in range(1, steps + 1):
		if not is_walkable(from.lerp(to, float(i) / steps)):
			return false
	return true


func _length(from: Vector2, path: PackedVector2Array) -> float:
	var total := 0.0
	for point in path:
		total += from.distance_to(point)
		from = point
	return total
