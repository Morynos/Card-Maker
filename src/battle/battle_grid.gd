class_name BattleGrid
extends RefCounted
## Siatka kwadratowa 6×4 bez skosów. Lewa połowa należy do gracza.

const COLUMNS := 6
const ROWS := 4
const PLAYER_COLUMNS := 3

var _astar := AStarGrid2D.new()


func _init() -> void:
	_astar.region = Rect2i(0, 0, COLUMNS, ROWS)
	_astar.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_NEVER
	_astar.default_compute_heuristic = AStarGrid2D.HEURISTIC_MANHATTAN
	_astar.default_estimate_heuristic = AStarGrid2D.HEURISTIC_MANHATTAN
	_astar.update()


static func distance(a: Vector2i, b: Vector2i) -> int:
	return absi(a.x - b.x) + absi(a.y - b.y)


static func is_deploy_cell(cell: Vector2i, team: BattleUnit.Team) -> bool:
	if not Rect2i(0, 0, COLUMNS, ROWS).has_point(cell):
		return false
	return (cell.x < PLAYER_COLUMNS) == (team == BattleUnit.Team.PLAYER)


func is_occupied(cell: Vector2i) -> bool:
	return _astar.is_point_solid(cell)


func set_occupied(cell: Vector2i, occupied: bool) -> void:
	_astar.set_point_solid(cell, occupied)


## Ścieżka z polem startowym włącznie; pusta, gdy cel jest nieosiągalny.
func find_path(from: Vector2i, to: Vector2i) -> Array[Vector2i]:
	# AStarGrid2D nie wyznacza ścieżki z zajętego pola, a jednostka stoi na swoim.
	var was_occupied := is_occupied(from)
	set_occupied(from, false)
	var path := _astar.get_id_path(from, to)
	set_occupied(from, was_occupied)
	return path


## Najkrótsza ścieżka do wolnego pola, z którego któryś z [param targets]
## znajdzie się w zasięgu [param attack_range].
func find_path_into_range(
	from: Vector2i, targets: Array[Vector2i], attack_range: int
) -> Array[Vector2i]:
	var best: Array[Vector2i] = []
	for x in COLUMNS:
		for y in ROWS:
			var cell := Vector2i(x, y)
			if is_occupied(cell):
				continue
			if not targets.any(func(t: Vector2i) -> bool: return distance(cell, t) <= attack_range):
				continue
			var path := find_path(from, cell)
			if not path.is_empty() and (best.is_empty() or path.size() < best.size()):
				best = path
	return best
