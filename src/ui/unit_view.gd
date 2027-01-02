class_name UnitView
extends Node2D
## Jednostka na planszy: cień, pierścień drużyny, model i stan nad nim. Początek układu to stopy.
##
## Pokazuje walkę z opóźnieniem potrzebnym na zamach i lot pocisku, dlatego HP i stronę
## trzyma osobno od [BattleUnit]: zmieniają się dopiero, gdy cios dotrze.

signal died

const TEAM_COLORS: Dictionary[BattleUnit.Team, Color] = {
	BattleUnit.Team.PLAYER: Color("35d6e0"),
	BattleUnit.Team.ENEMY: Color("ff4a43"),
}
const RING := preload("res://assets/units/effects/ring.png")
const SHADOW := preload("res://assets/units/effects/shadow.png")
const PIXEL := 3.0
const CHARM_COLOR := Color("ff6fc4")
const DAMAGE_COLOR := Color("fff3d0")
const ABILITY_COLOR := Color("ffc531")

## Zamach przed ciosem; tyle trwa pierwsza klatka ataku.
const WINDUP_TIME := 0.12
const LUNGE_TIME := 0.08
const LUNGE_RETURN_TIME := 0.18
const LUNGE_DISTANCE := 46.0
const POP_TIME := 0.35
const POP_HEIGHT := 54.0
const DEATH_TIME := 0.3

var unit: BattleUnit
var shown_team: BattleUnit.Team
var shown_hp: int
var is_dying := false
var model := UnitModel.new()
var status := UnitStatus.new()
## Lód wokół zamrożonej jednostki albo null.
var ice: IceBlock

## Ciosy, które już padły w symulacji, ale jeszcze nie dotarły.
var _pending_hits := 0
var _text_side := 1.0
var _ring_color: Color
var _move_tween: Tween


func setup(p_unit: BattleUnit) -> void:
	unit = p_unit
	shown_team = unit.team
	shown_hp = unit.hp
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_ring_color = TEAM_COLORS[shown_team]
	model.setup(unit.definition)
	_face(shown_team == BattleUnit.Team.ENEMY)
	add_child(model)
	status.color = _ring_color
	status.icon_height = unit.definition.model_height
	# Paski zostają czytelne także pod modelem stojącym niżej.
	status.z_index = 1
	add_child(status)


## Środek ciała: tu trafiają pociski i stąd lecą cząsteczki.
func get_chest() -> Vector2:
	return position + Vector2(0.0, -unit.definition.model_height * 0.42)


func set_walking(is_walking: bool) -> void:
	if not is_frozen():
		model.set_walking(is_walking and not is_dying)


func is_frozen() -> bool:
	return ice != null


func freeze() -> void:
	if is_frozen():
		return
	ice = IceBlock.new()
	add_child(ice)
	# Paski HP zostają na wierzchu bryły.
	move_child(ice, status.get_index())
	model.set_frozen(true)
	BattleEffects.burst(get_parent(), get_chest(), Color("a8ecff"), 10, 1.2)


func thaw() -> void:
	if not is_frozen():
		return
	ice.shatter(get_parent(), position)
	ice = null
	model.set_frozen(false)


func look_at_point(point: Vector2) -> void:
	# Martwa strefa: przy celu w tej samej kolumnie model nie miga na boki.
	if absf(point.x - position.x) > 12.0:
		_face(point.x < position.x)


## Wyskok z karty: podskok ze środka pola i sprężyste lądowanie.
func pop_in() -> void:
	show()
	status.modulate.a = 0.0
	model.position = Vector2(0.0, -BattleBoardView.FOOT_OFFSET.y)
	model.scale = Vector2(0.25, 0.25)
	_restart_move_tween()
	_move_tween.tween_property(model, ^"position:y", -POP_HEIGHT, POP_TIME * 0.32) \
		.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_move_tween.parallel().tween_property(model, ^"scale", Vector2(0.82, 1.22), POP_TIME * 0.32) \
		.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_move_tween.tween_property(model, ^"position:y", 0.0, POP_TIME * 0.24) \
		.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_move_tween.tween_property(model, ^"scale", Vector2(1.3, 0.72), POP_TIME * 0.12)
	_move_tween.parallel().tween_property(status, ^"modulate:a", 1.0, POP_TIME * 0.3)
	_move_tween.tween_property(model, ^"scale", Vector2.ONE, POP_TIME * 0.32) \
		.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## Kończy wyskok natychmiast, gdy walka już rusza.
func finish_pop_in() -> void:
	show()
	if _move_tween:
		_move_tween.kill()
	model.position = Vector2.ZERO
	model.scale = Vector2.ONE
	status.modulate.a = 1.0


func attack(target: UnitView) -> void:
	look_at_point(target.position)
	model.attack()
	var direction := position.direction_to(target.position)
	_restart_move_tween()
	if unit.definition.projectile:
		_move_tween.tween_property(model, ^"position", direction * -8.0, WINDUP_TIME)
		_move_tween.tween_property(model, ^"position", Vector2.ZERO, LUNGE_RETURN_TIME)
		return
	_move_tween.tween_property(model, ^"position", direction * -14.0, WINDUP_TIME) \
		.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_move_tween.tween_property(model, ^"position", direction * LUNGE_DISTANCE, LUNGE_TIME) \
		.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_move_tween.tween_property(model, ^"position", Vector2.ZERO, LUNGE_RETURN_TIME) \
		.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


func expect_hit() -> void:
	_pending_hits += 1


func take_hit(damage: int, is_ability: bool, direction: Vector2, color: Color) -> void:
	_pending_hits -= 1
	shown_hp = maxi(shown_hp - damage, 0)
	status.drop_to(float(shown_hp) / unit.max_hp)
	model.flash()
	model.shake(direction)
	BattleEffects.burst(get_parent(), get_chest(), color, 6)
	BattleEffects.float_text(
		get_parent(), position + Vector2(_text_side * 20.0, -unit.definition.model_height * 0.7),
		("-%d!" if is_ability else "-%d") % damage,
		ABILITY_COLOR if is_ability else DAMAGE_COLOR, 48 if is_ability else 32
	)
	# Kolejne liczby idą na przemian w lewo i w prawo, żeby na siebie nie nachodziły.
	_text_side = -_text_side
	if is_dying and _pending_hits <= 0:
		_fade_away()


## Cios, który przejął jednostkę: od teraz walczy dla [param team].
func charm(team: BattleUnit.Team) -> void:
	_pending_hits -= 1
	shown_team = team
	status.is_charmed = true
	var tween := create_tween()
	tween.tween_method(_set_team_color, _ring_color, TEAM_COLORS[team], 0.35)
	model.flash(CHARM_COLOR, 0.7)
	BattleEffects.charm(get_parent(), get_chest())
	BattleEffects.float_text(
		get_parent(), position + Vector2(0.0, -unit.definition.model_height - 10.0),
		"ZAUROCZONY!", CHARM_COLOR, 48, 1.4
	)
	# Drobne serduszka lecą z przejętej jednostki do końca walki.
	add_child(BattleEffects.create_hearts(-unit.definition.model_height * 0.6))
	if is_dying and _pending_hits <= 0:
		_fade_away()


## Jednostka padła w symulacji; znika, gdy dotrze ostatni cios.
func die() -> void:
	is_dying = true
	if _pending_hits <= 0:
		_fade_away()


func _process(_delta: float) -> void:
	if is_frozen():
		ice.set_time_left(unit.freeze_time_left)
	status.mana_ratio = float(unit.mana) / unit.definition.mana if unit.definition.mana > 0 else 0.0


func _draw() -> void:
	draw_texture_rect(SHADOW, Rect2(-SHADOW.get_size() * PIXEL / 2.0, SHADOW.get_size() * PIXEL), false, Color(0, 0, 0, 0.4))
	draw_texture_rect(RING, Rect2(-RING.get_size() * PIXEL / 2.0, RING.get_size() * PIXEL), false, _ring_color)


func _face(is_left: bool) -> void:
	model.face(is_left)
	status.icon_side = 1.0 if is_left else -1.0


func _set_team_color(color: Color) -> void:
	_ring_color = color
	status.color = color
	queue_redraw()


func _restart_move_tween() -> void:
	if _move_tween:
		_move_tween.kill()
	_move_tween = create_tween()


func _fade_away() -> void:
	thaw()
	BattleEffects.burst(get_parent(), get_chest(), unit.definition.color, 18, 1.6)
	_restart_move_tween()
	_move_tween.set_parallel()
	_move_tween.tween_property(self, ^"modulate:a", 0.0, DEATH_TIME)
	_move_tween.tween_property(model, ^"scale", Vector2(1.25, 0.4), DEATH_TIME).set_ease(Tween.EASE_IN)
	_move_tween.chain().tween_callback(func() -> void:
		died.emit()
		queue_free()
	)
