class_name NightLantern
extends Node2D
## Lampa przy pasie alchemika: ciepły krąg, który lekko migocze i „oddycha”.
##
## Światło idzie za postacią, więc w odróżnieniu od [RoomGlow] zmienia się w kroku fizyki
## i korzysta z tego samego wygładzania co ona.

## Średnica kręgu w pikselach świata; w pionie skrócona rzutem.
@export var light_size := Vector2(380.0, 270.0)
@export var color := Color(1.0, 0.72, 0.38)
@export var energy := 1.2
@export var halo_size := Vector2(120.0, 100.0)
@export_range(0.0, 1.0) var halo_alpha := 0.16
## Największe wahanie jasności i promienia (0..1).
@export_range(0.0, 1.0) var flicker := 0.14
@export_range(0.0, 1.0) var breath := 0.07

## Ile światła zostaje (0..1); przy oświetlonej chacie lampa jest przykręcona.
var dimmer := 1.0

var _time := 0.0
var _noise := FastNoiseLite.new()
var _light := PointLight2D.new()
var _halo := Sprite2D.new()


func _ready() -> void:
	_noise.seed = randi()
	_noise.frequency = 1.0
	# Dodatkowe oktawy dają skoki jasności z klatki na klatkę zamiast drżenia.
	_noise.fractal_type = FastNoiseLite.FRACTAL_NONE
	_light.texture = RoomGlow.get_soft_texture()
	_light.color = color
	add_child(_light)
	_halo.texture = _light.texture
	_halo.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_halo.material = RoomGlow.get_halo_material()
	add_child(_halo)
	_apply()


func _physics_process(delta: float) -> void:
	_time += delta
	_apply()


## Czy krąg światła sięga punktu świata; [param reach] to część promienia.
func covers(point: Vector2, reach := 1.0) -> bool:
	return ((point - global_position) / (light_size / 2.0)).length() < reach


func get_energy() -> float:
	return _light.energy


func get_radius_scale() -> float:
	return _light.scale.x * _light.texture.get_width() / light_size.x


## Szum zamiast sinusa: płomień drży nieregularnie, a promień płynie wolniej od jasności.
func _apply() -> void:
	var flame := clampf(_noise.get_noise_2d(_time * 2.4, 0.0) * 1.2, -1.0, 1.0)
	var swell := clampf(_noise.get_noise_2d(_time * 0.6, 50.0) * 1.2, -1.0, 1.0)
	var texture_size := _light.texture.get_size()
	_light.energy = energy * dimmer * (1.0 + flicker * flame)
	_light.scale = light_size / texture_size * (1.0 + breath * swell)
	_halo.modulate = Color(color, halo_alpha * dimmer * (1.0 + flicker * flame))
	_halo.scale = halo_size / texture_size * (1.0 + breath * swell)
