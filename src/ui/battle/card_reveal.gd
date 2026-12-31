class_name CardReveal
extends Node2D
## Karta leżąca na polu na starcie walki: unosi się, rozbłyska i rozsypuje, a z jej środka
## wyskakuje model.

const CARD_SCENE := preload("res://src/ui/match/monster_card.tscn")
const LIFT_TIME := 0.2
const SHRINK_TIME := 0.12
## Od poruszenia karty do lądowania modelu.
const DURATION := LIFT_TIME + SHRINK_TIME + UnitView.POP_TIME
const LIFT_HEIGHT := 20.0
const TILT := 0.12

var glow := 0.0

var _view: UnitView
var _color: Color
var _card: MonsterCard
var _flash := ColorRect.new()


func setup(view: UnitView) -> void:
	_view = view
	_color = CardText.RARITY_COLORS[view.unit.definition.rarity]
	z_index = 1


func _ready() -> void:
	_card = CARD_SCENE.instantiate()
	_card.instance = CardInstance.new(_view.unit.definition)
	_card.team = _view.unit.team
	add_child(_card)
	# Karta jest tu tylko obrazkiem i nie należy do żadnego CardContainer.
	_card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_card.set_on_board(true)
	_card.position = -_card.size / 2.0
	_flash.color = _color.lightened(0.6)
	_flash.modulate.a = 0.0
	_flash.size = _card.size
	_flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_card.add_child(_flash)


func play(delay: float) -> void:
	var side := 1.0 if _view.unit.team == BattleUnit.Team.PLAYER else -1.0
	var tween := create_tween()
	tween.tween_interval(delay)
	tween.tween_property(self, ^"position:y", position.y - LIFT_HEIGHT, LIFT_TIME) \
		.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tween.parallel().tween_property(self, ^"rotation", TILT * side, LIFT_TIME)
	tween.parallel().tween_property(self, ^"scale", Vector2(1.08, 1.08), LIFT_TIME)
	tween.parallel().tween_property(self, ^"glow", 1.0, LIFT_TIME)
	tween.parallel().tween_property(_flash, ^"modulate:a", 0.9, LIFT_TIME).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_CUBIC)
	tween.tween_callback(func() -> void: BattleEffects.burst(get_parent(), position, _color, 14, 1.7))
	tween.tween_property(self, ^"scale", Vector2(0.1, 0.1), SHRINK_TIME) \
		.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tween.tween_callback(_finish)


func _process(_delta: float) -> void:
	queue_redraw()


## Poświata pod kartą, w kolorze rzadkości.
func _draw() -> void:
	var card := Rect2(_card.position, _card.size)
	for i in 4:
		draw_rect(card.grow(6.0 * (i + 1) * glow), Color(_color, 0.22 * glow))


func _finish() -> void:
	_view.pop_in()
	queue_free()
