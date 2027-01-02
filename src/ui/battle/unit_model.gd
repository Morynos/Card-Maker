class_name UnitModel
extends Node2D
## Ciało jednostki: animowany sprite z karty albo kolorowy kształt, gdy karta nie ma modelu.
## Początek układu leży między stopami.

const FLASH_SHADER := preload("res://src/ui/battle/unit_flash.gdshader")
const SHAPE_RADIUS := 34.0
const SHAKE_DISTANCE := 7.0
const SHAKE_TIME := 0.18
const FLASH_TIME := 0.16
const ATTACK := &"attack"
const ICE_AMOUNT := 0.68
const ICE_TIME := 0.25
const SPECTRAL_AMOUNT := 0.5

var sprite: UnitSprite

var _visual: Node2D
## Położenie bez drgnięcia: lewitujący model wisi nad ziemią.
var _rest := Vector2.ZERO
var _material := ShaderMaterial.new()
var _is_walking := false
var _shake_tween: Tween
var _flash_tween: Tween
var _ice_tween: Tween


func setup(definition: UnitDefinition) -> void:
	_material.shader = FLASH_SHADER
	_material.set_shader_parameter(&"ice", 0.0)
	if definition.battle_model:
		sprite = definition.battle_model.instantiate()
		sprite.animation_finished.connect(_play_loop)
		_visual = sprite
		_rest = Vector2(0.0, -sprite.hover * sprite.scale.y)
	else:
		var shape := Polygon2D.new()
		shape.polygon = UnitShape.get_points(definition.shape, SHAPE_RADIUS)
		shape.color = definition.color
		shape.offset = Vector2(0.0, -SHAPE_RADIUS)
		_visual = shape
	_visual.material = _material
	_visual.position = _rest
	add_child(_visual)
	_play_loop()


func set_walking(is_walking: bool) -> void:
	if is_walking == _is_walking:
		return
	_is_walking = is_walking
	# Cios dogrywa się do końca, chyba że jednostka już rusza dalej.
	if is_walking or not is_attacking():
		_play_loop()


func attack() -> void:
	if sprite:
		sprite.play(ATTACK)
		sprite.set_frame_and_progress(0, 0.0)


func is_attacking() -> bool:
	return sprite != null and sprite.animation == ATTACK and sprite.is_playing()


## Modele są narysowane w prawo.
func face(is_left: bool) -> void:
	if sprite:
		sprite.flip_h = is_left


func flash(color := Color.WHITE, time := FLASH_TIME, strength := 1.0) -> void:
	if _flash_tween:
		_flash_tween.kill()
	_material.set_shader_parameter(&"flash_color", color)
	_material.set_shader_parameter(&"amount", strength)
	_flash_tween = create_tween()
	_flash_tween.tween_interval(time * 0.4)
	_flash_tween.tween_property(_material, ^"shader_parameter/amount", 0.0, time * 0.6)


## Zamrożony model zastyga w pół kroku i zmienia barwę na lodową.
func set_frozen(is_frozen: bool) -> void:
	if _ice_tween:
		_ice_tween.kill()
	_ice_tween = create_tween()
	_ice_tween.tween_property(_material, ^"shader_parameter/ice", ICE_AMOUNT if is_frozen else 0.0, ICE_TIME)
	if is_frozen and sprite:
		sprite.pause()
	else:
		_play_loop()


## Widmo jest bledsze i trochę przezroczyste.
func set_spectral() -> void:
	_material.set_shader_parameter(&"spectral", SPECTRAL_AMOUNT)


## Drgnięcie po trafieniu; [param direction] to zwrot ciosu.
func shake(direction: Vector2) -> void:
	if _shake_tween:
		_shake_tween.kill()
	var offset := direction.normalized() * SHAKE_DISTANCE
	_visual.position = _rest + offset
	_shake_tween = create_tween()
	_shake_tween.tween_property(_visual, ^"position", _rest - offset * 0.5, SHAKE_TIME * 0.4)
	_shake_tween.tween_property(_visual, ^"position", _rest, SHAKE_TIME * 0.6)


func _play_loop() -> void:
	if sprite:
		sprite.play(&"walk" if _is_walking else &"idle")
