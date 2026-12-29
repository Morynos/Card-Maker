class_name UnitView
extends Node2D
## Placeholder jednostki: kształt, obrys drużyny, paski HP i many.

const RADIUS := 34.0
const BAR_SIZE := Vector2(76, 8)
const FLASH_TIME := 0.12
const TEAM_COLORS: Dictionary[BattleUnit.Team, Color] = {
	BattleUnit.Team.PLAYER: Color(0.3, 0.65, 1.0),
	BattleUnit.Team.ENEMY: Color(1.0, 0.35, 0.3),
}

var unit: BattleUnit

var _flash_left := 0.0


func setup(p_unit: BattleUnit) -> void:
	unit = p_unit


func flash() -> void:
	_flash_left = FLASH_TIME


func _process(delta: float) -> void:
	_flash_left = maxf(_flash_left - delta, 0.0)
	queue_redraw()


func _draw() -> void:
	var points := _get_shape_points()
	var fill := Color.WHITE if _flash_left > 0.0 else unit.definition.color
	draw_colored_polygon(points, fill)
	points.append(points[0])
	draw_polyline(points, TEAM_COLORS[unit.team], 5.0, true)
	_draw_bar(-RADIUS - 22.0, float(unit.hp) / unit.max_hp, Color(0.35, 0.85, 0.35))
	if unit.definition.mana > 0:
		_draw_bar(-RADIUS - 12.0, float(unit.mana) / unit.definition.mana, Color(0.3, 0.6, 1.0))


func _draw_bar(y: float, ratio: float, color: Color) -> void:
	var origin := Vector2(-BAR_SIZE.x / 2.0, y)
	draw_rect(Rect2(origin, BAR_SIZE), Color(0.08, 0.08, 0.1))
	draw_rect(Rect2(origin, Vector2(BAR_SIZE.x * ratio, BAR_SIZE.y)), color)


func _get_shape_points() -> PackedVector2Array:
	match unit.definition.shape:
		UnitDefinition.Shape.SQUARE:
			return _regular_polygon(4, PI / 4.0)
		UnitDefinition.Shape.TRIANGLE:
			return _regular_polygon(3, -PI / 2.0)
		UnitDefinition.Shape.DIAMOND:
			return _regular_polygon(4, 0.0)
		_:
			return _regular_polygon(24, 0.0)


func _regular_polygon(sides: int, start_angle: float) -> PackedVector2Array:
	var points := PackedVector2Array()
	for i in sides:
		points.append(Vector2.from_angle(start_angle + TAU * i / sides) * RADIUS)
	return points
