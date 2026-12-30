class_name RoomGlow
extends Node2D
## Źródło światła w pokoju: [PointLight2D] rozjaśnia piksele pod sobą, a miękki sprite
## w trybie Add daje poświatę w powietrzu. Rozmiar zero wyłącza daną część. Okna mają też snop.
##
## Każde światło kosztuje w shaderze całego tła, więc drobne akcenty mają samą poświatę.

enum Rhythm { STEADY, FLICKER, PULSE }

@export var color := Color.WHITE
## Drugi kolor, do którego światło przechodzi w rytmie PULSE.
@export var pulse_color := Color.WHITE
@export var light_size := Vector2.ZERO
@export var light_energy := 1.0
@export var halo_size := Vector2.ZERO
@export_range(0.0, 1.0) var halo_alpha := 0.3
@export var rhythm := Rhythm.STEADY
## Jak mocno waha się jasność (0..1).
@export_range(0.0, 1.0) var amount := 0.15
## Długość pulsu w sekundach.
@export var period := 3.0
## Obrys snopu światła: najpierw trzy punkty przy oknie, dalej podłoga, na której snop gaśnie.
@export var shaft := PackedVector2Array()
@export_range(0.0, 1.0) var shaft_alpha := 0.2
@export_group("Pora dnia")
## Mnożnik całego światła w dzień i w nocy.
@export var day_level := 1.0
@export var night_level := 1.0
## Kolor w dzień; przezroczysty oznacza ten sam co w nocy.
@export var day_color := Color.TRANSPARENT

var is_night := false:
	set(value):
		is_night = value
		if is_node_ready():
			_apply()

static var _texture: GradientTexture2D
static var _halo_material: CanvasItemMaterial

var _time := randf() * 10.0
var _light: PointLight2D
var _halo: Sprite2D
var _shaft: Polygon2D


func _ready() -> void:
	# Światło miga w `_process`, a nie w kroku fizyki.
	physics_interpolation_mode = PHYSICS_INTERPOLATION_MODE_OFF
	if light_size != Vector2.ZERO:
		_light = PointLight2D.new()
		_light.texture = get_soft_texture()
		_light.scale = light_size / _light.texture.get_size()
		add_child(_light)
	if halo_size != Vector2.ZERO:
		_halo = Sprite2D.new()
		_halo.texture = get_soft_texture()
		_halo.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		_halo.material = _get_halo_material()
		add_child(_halo)
	if not shaft.is_empty():
		_shaft = Polygon2D.new()
		_shaft.polygon = shaft
		_shaft.material = _get_halo_material()
		var colors := PackedColorArray()
		for i in shaft.size():
			colors.append(Color(1.0, 1.0, 1.0, 1.0 if i < 3 else 0.0))
		_shaft.vertex_colors = colors
		add_child(_shaft)
	set_process(rhythm != Rhythm.STEADY)
	_apply()


func _process(delta: float) -> void:
	_time += delta
	_apply()


## Jasność w chwili [param time], wokół 1.0, nigdy dalej niż [param depth].
static func get_intensity(kind: Rhythm, time: float, depth: float, length: float) -> float:
	match kind:
		Rhythm.FLICKER:
			# Trzy niewspółmierne sinusy: płomień się nie powtarza, ale też nie mruga.
			var wave := 0.5 * sin(time * 5.3) + 0.3 * sin(time * 9.7 + 1.0) + 0.2 * sin(time * 16.1 + 2.0)
			return 1.0 + depth * wave
		Rhythm.PULSE:
			return 1.0 + depth * sin(TAU * time / length)
	return 1.0


## Miękka biała plama wspólna dla wszystkich świateł.
static func get_soft_texture() -> GradientTexture2D:
	if _texture == null:
		var gradient := Gradient.new()
		gradient.offsets = [0.0, 0.2, 0.45, 0.7, 1.0]
		gradient.colors = [1.0, 0.78, 0.36, 0.1, 0.0].map(
			func(alpha: float) -> Color: return Color(1.0, 1.0, 1.0, alpha)
		)
		_texture = GradientTexture2D.new()
		_texture.gradient = gradient
		_texture.width = 128
		_texture.height = 128
		_texture.fill = GradientTexture2D.FILL_RADIAL
		_texture.fill_from = Vector2(0.5, 0.5)
		_texture.fill_to = Vector2(1.0, 0.5)
	return _texture


static func _get_halo_material() -> CanvasItemMaterial:
	if _halo_material == null:
		_halo_material = CanvasItemMaterial.new()
		_halo_material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		_halo_material.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	return _halo_material


func _apply() -> void:
	var intensity := get_intensity(rhythm, _time, amount, period)
	var level := intensity * (night_level if is_night else day_level)
	var tint := color if is_night or day_color.a == 0.0 else day_color
	if rhythm == Rhythm.PULSE:
		# Kolor płynie dwa razy wolniej niż jasność.
		tint = tint.lerp(pulse_color, 0.5 - 0.5 * cos(PI * _time / period))
	if _light:
		_light.color = tint
		_light.energy = light_energy * level
	if _halo:
		_halo.modulate = Color(tint, minf(halo_alpha * level, 1.0))
		_halo.scale = halo_size / _halo.texture.get_size() * (0.7 + 0.3 * intensity)
	if _shaft:
		_shaft.modulate = Color(tint, minf(shaft_alpha * level, 1.0))
