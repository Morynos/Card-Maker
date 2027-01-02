class_name IceBlock
extends Node2D
## Półprzezroczysta bryła lodu wokół zamrożonej jednostki ze szronem w powietrzu.
## Pod koniec zamrożenia drży i pęka coraz mocniej. Początek układu to stopy.

## Bryły w siatce pikseli modeli, od najmniejszej; każda ma trzy stopnie pęknięć.
const SIZES: Array[Array] = [
	[
		preload("res://assets/units/effects/ice_block_0.png"),
		preload("res://assets/units/effects/ice_block_1.png"),
		preload("res://assets/units/effects/ice_block_2.png"),
	],
	[
		preload("res://assets/units/effects/ice_block_large_0.png"),
		preload("res://assets/units/effects/ice_block_large_1.png"),
		preload("res://assets/units/effects/ice_block_large_2.png"),
	],
	[
		preload("res://assets/units/effects/ice_block_huge_0.png"),
		preload("res://assets/units/effects/ice_block_huge_1.png"),
		preload("res://assets/units/effects/ice_block_huge_2.png"),
	],
]
## Od tej szerokości cienia (w pikselach modelu) jednostka dostaje kolejną bryłę.
const SIZE_STEPS: Array[int] = [26, 50]
const PIXEL := 3.0
## Ile sekund przed końcem pojawia się kolejny stopień pęknięć.
const CRACK_TIMES: Array[float] = [0.9, 0.4]
const GROW_TIME := 0.25
## Spód bryły sięga trochę poniżej stóp, przed model.
const BOTTOM := 15.0

var stage := 0

var _block := Sprite2D.new()
var _stages: Array
var _size: Vector2


func _init(shadow_width: int) -> void:
	_stages = SIZES[SIZE_STEPS.filter(func(step: int) -> bool: return shadow_width >= step).size()]
	_block.texture = _stages[0]
	_size = _block.texture.get_size() * PIXEL
	_block.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_block.centered = false
	_block.offset = Vector2(-_size.x / 2.0, -_size.y) / PIXEL
	_block.position.y = BOTTOM
	_block.scale = Vector2(PIXEL, 0.0)
	add_child(_block)
	add_child(BattleEffects.create_frost(_size))


func _ready() -> void:
	var tween := create_tween()
	tween.tween_property(_block, ^"scale:y", PIXEL, GROW_TIME).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func set_time_left(time_left: float) -> void:
	stage = CRACK_TIMES.filter(func(t: float) -> bool: return time_left <= t).size()
	_block.texture = _stages[stage]
	_block.position.x = PIXEL * (1.0 if fmod(time_left, 0.1) < 0.05 else -1.0) * 0.5 if stage > 0 else 0.0


## Bryła rozpada się na odłamki, które zostają na planszy.
func shatter(board: Node, feet: Vector2) -> void:
	BattleEffects.shatter(board, feet + Vector2(0.0, BOTTOM - _size.y / 2.0), _size * 0.35)
	queue_free()
