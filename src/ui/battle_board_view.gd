class_name BattleBoardView
extends Node2D
## Rysuje siatkę i jednostki symulacji. Tylko odczytuje jej stan.

const CELL_SIZE := 130.0
const ATTACK_LINE_TIME := 0.15

var _views: Dictionary[int, UnitView] = {}
var _attack_lines: Array[Dictionary] = []


func _ready() -> void:
	# Ruch między krokami symulacji wygładza `refresh` w każdej klatce, a nie krok fizyki.
	physics_interpolation_mode = PHYSICS_INTERPOLATION_MODE_OFF


func clear() -> void:
	for view: UnitView in _views.values():
		remove_child(view)
		view.queue_free()
	_views.clear()
	_attack_lines.clear()


func bind(simulation: BattleSimulation) -> void:
	clear()
	for unit in simulation.units:
		var view := UnitView.new()
		view.setup(unit)
		add_child(view)
		_views[unit.id] = view
	simulation.unit_attacked.connect(_on_unit_attacked)
	simulation.unit_died.connect(_on_unit_died)
	simulation.unit_captured.connect(_on_unit_captured)
	refresh(0.0)


## [param lead] – czas od ostatniego kroku symulacji, wygładza ruch między krokami.
func refresh(lead: float) -> void:
	for view: UnitView in _views.values():
		var unit := view.unit
		var time_left := maxf(unit.move_time_left - lead, 0.0)
		var progress := 1.0 - time_left / BattleSimulation.MOVE_DURATION
		view.position = _cell_center(unit.move_from).lerp(_cell_center(unit.cell), progress)


func get_view_count() -> int:
	return _views.size()


func _process(delta: float) -> void:
	for line in _attack_lines:
		line.time_left -= delta
	_attack_lines = _attack_lines.filter(func(l: Dictionary) -> bool: return l.time_left > 0.0)
	queue_redraw()


func _draw() -> void:
	for x in BattleGrid.COLUMNS:
		for y in BattleGrid.ROWS:
			var is_player := x < BattleGrid.PLAYER_COLUMNS
			var color := Color(0.16, 0.2, 0.28) if is_player else Color(0.28, 0.17, 0.18)
			var rect := Rect2(Vector2(x, y) * CELL_SIZE, Vector2.ONE * CELL_SIZE)
			draw_rect(rect.grow(-2.0), color)
	for line in _attack_lines:
		draw_line(line.from, line.to, line.color, line.width, true)


func _cell_center(cell: Vector2i) -> Vector2:
	return (Vector2(cell) + Vector2.ONE * 0.5) * CELL_SIZE


func _on_unit_attacked(
	attacker: BattleUnit, target: BattleUnit, _damage: int, is_ability: bool
) -> void:
	if not _views.has(attacker.id) or not _views.has(target.id):
		return
	_views[target.id].flash()
	_attack_lines.append({
		"from": _views[attacker.id].position,
		"to": _views[target.id].position,
		"color": Color(1.0, 0.9, 0.3) if is_ability else UnitView.TEAM_COLORS[attacker.team],
		"width": 14.0 if is_ability else 5.0,
		"time_left": ATTACK_LINE_TIME,
	})


func _on_unit_captured(unit: BattleUnit, _captor: BattleUnit) -> void:
	_views[unit.id].flash()


func _on_unit_died(unit: BattleUnit) -> void:
	_views[unit.id].queue_free()
	_views.erase(unit.id)
