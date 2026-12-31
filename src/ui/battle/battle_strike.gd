class_name BattleStrike
extends Node2D
## Jeden cios w drodze do celu: niewidoczny przy wypadzie, pocisk przy strzale
## albo żyłka z haczykiem, gdy broń sięga dalej niż sąsiednie pole.

const PIXEL := 3.0
const FLIGHT_BASE := 0.12
const FLIGHT_PER_CELL := 0.06
const MUZZLE_DISTANCE := 40.0
const LINE_COLOR := Color("b4eef6")
const HOOK_COLOR := Color("e04848")

var _source: UnitView
var _target: UnitView
var _on_landed: Callable
var _has_line := false
var _from: Vector2
var _color: Color


## Wypuszcza cios; [param on_landed] dostaje cel i kierunek uderzenia, gdy dotrze.
func launch(source: UnitView, target: UnitView, on_landed: Callable) -> void:
	_source = source
	_target = target
	_on_landed = on_landed
	_color = get_color(source.unit.definition)
	z_index = BattleEffects.Z_PARTICLES
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var cells := source.position.distance_to(target.position) / BattleBoardView.CELL_SIZE
	var texture := source.unit.definition.projectile
	var tween := create_tween()
	tween.tween_interval(UnitView.WINDUP_TIME)
	if texture:
		tween.tween_callback(_show_projectile.bind(texture))
		tween.tween_method(_fly, 0.0, 1.0, FLIGHT_BASE + FLIGHT_PER_CELL * cells)
	else:
		tween.tween_callback(_start_lunge)
		tween.tween_method(_fly, 0.0, 1.0, UnitView.LUNGE_TIME)
	tween.tween_callback(_land)


static func get_color(definition: UnitDefinition) -> Color:
	return definition.projectile_color if definition.projectile else definition.color.lightened(0.3)


func _get_muzzle(extra := 0.0) -> Vector2:
	var chest := _source.get_chest()
	return chest + chest.direction_to(_target.get_chest()) * (MUZZLE_DISTANCE + extra)


func _show_projectile(texture: Texture2D) -> void:
	_from = _get_muzzle()
	position = _from
	var sprite := Sprite2D.new()
	sprite.texture = texture
	sprite.scale = Vector2.ONE * PIXEL
	add_child(sprite)
	var trail := CPUParticles2D.new()
	trail.local_coords = false
	trail.show_behind_parent = true
	trail.amount = 10
	trail.lifetime = 0.25
	trail.spread = 180.0
	trail.gravity = Vector2.ZERO
	trail.initial_velocity_max = 30.0
	trail.scale_amount_min = 3.0
	trail.scale_amount_max = 7.0
	trail.color = _color
	add_child(trail)


func _start_lunge() -> void:
	_has_line = _source.unit.definition.range > 1
	_from = _get_muzzle(UnitView.LUNGE_DISTANCE)


## Cel może iść, więc pocisk goni jego bieżącą pozycję.
func _fly(progress: float) -> void:
	var to := _target.get_chest()
	position = _from.lerp(to, progress)
	rotation = _from.angle_to_point(to)
	if _has_line:
		queue_redraw()


func _draw() -> void:
	if not _has_line:
		return
	var start := to_local(get_parent().to_global(_from))
	draw_line(start, Vector2.ZERO, LINE_COLOR, PIXEL)
	draw_rect(Rect2(-6.0, -6.0, 12.0, 12.0), HOOK_COLOR)


func _land() -> void:
	_on_landed.call(_target, _from.direction_to(_target.get_chest()))
	queue_free()
