class_name IceBlock
extends Node2D
## Półprzezroczysta bryła lodu wokół zamrożonej jednostki ze szronem w powietrzu.
## Pod koniec zamrożenia drży i pęka coraz mocniej. Początek układu to stopy.

const STAGES: Array[Texture2D] = [
	preload("res://assets/units/effects/ice_block_0.png"),
	preload("res://assets/units/effects/ice_block_1.png"),
	preload("res://assets/units/effects/ice_block_2.png"),
]
const PIXEL := 3.0
## Ile sekund przed końcem pojawia się kolejny stopień pęknięć.
const CRACK_TIMES: Array[float] = [0.9, 0.4]
const GROW_TIME := 0.25
## Spód bryły sięga trochę poniżej stóp, przed model.
const BOTTOM := 15.0

var stage := 0

var _block := Sprite2D.new()


func _init() -> void:
	_block.texture = STAGES[0]
	_block.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_block.centered = false
	_block.offset = Vector2(-STAGES[0].get_width() / 2.0, -STAGES[0].get_height())
	_block.position.y = BOTTOM
	_block.scale = Vector2(PIXEL, 0.0)
	add_child(_block)
	add_child(BattleEffects.create_frost(STAGES[0].get_height() * PIXEL))


func _ready() -> void:
	var tween := create_tween()
	tween.tween_property(_block, ^"scale:y", PIXEL, GROW_TIME).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func set_time_left(time_left: float) -> void:
	stage = CRACK_TIMES.filter(func(t: float) -> bool: return time_left <= t).size()
	_block.texture = STAGES[stage]
	_block.position.x = PIXEL * (1.0 if fmod(time_left, 0.1) < 0.05 else -1.0) * 0.5 if stage > 0 else 0.0


## Bryła rozpada się na odłamki, które zostają na planszy.
func shatter(board: Node, feet: Vector2) -> void:
	BattleEffects.shatter(board, feet + Vector2(0.0, BOTTOM - STAGES[0].get_height() * PIXEL / 2.0))
	queue_free()
