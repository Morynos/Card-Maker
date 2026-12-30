class_name ForestDread
extends Node
## Groza nocnego lasu: latarnia alchemika, winieta, mgła i oczy w ciemności.
## W dzień wszystko to jest ukryte i nic nie liczy.

## Lampion i okno chaty względem jej pozycji; wokół nich ciemność ustępuje.
const HAVEN_OFFSET := Vector2(-28.0, 20.0)
## Zasięg świateł chaty w pikselach świata i siła latarni tuż przy drzwiach. Bez tego
## suma świateł wypala ścianę na biało.
const HAVEN_RADIUS := 170.0
const LANTERN_AT_HAVEN := 0.3

var is_active := false

var _hut: Node2D

@onready var lantern: NightLantern = %Lantern
@onready var eyes: NightEyes = %Eyes
@onready var fog: Node2D = %Fog
@onready var vignette: ColorRect = %Vignette


func setup(layout: ForestLayout, hut: Node2D) -> void:
	_hut = hut
	eyes.setup(layout, hut.position, lantern)
	for sheet: Polygon2D in fog.get_children():
		sheet.polygon = [Vector2.ZERO, Vector2(layout.size.x, 0.0), layout.size, Vector2(0.0, layout.size.y)]


func set_active(active: bool) -> void:
	is_active = active
	if not active:
		eyes.close()
	for node: CanvasItem in [lantern, fog, vignette]:
		node.visible = active
	for node: Node in [self, lantern, eyes]:
		node.process_mode = Node.PROCESS_MODE_INHERIT if active else Node.PROCESS_MODE_DISABLED
	if active:
		_process(0.0)


func _process(_delta: float) -> void:
	lantern.dimmer = get_dimmer(lantern.global_position.distance_to(_get_haven()))
	_update_vignette()


## Siła latarni w odległości [param distance] od drzwi chaty.
static func get_dimmer(distance: float) -> float:
	return lerpf(LANTERN_AT_HAVEN, 1.0, smoothstep(HAVEN_RADIUS * 0.35, HAVEN_RADIUS, distance))


func _get_haven() -> Vector2:
	return _hut.global_position + HAVEN_OFFSET


## Winieta leży na ekranie, więc położenie obu świateł przeliczamy na piksele widoku.
func _update_vignette() -> void:
	var to_screen := lantern.get_viewport().get_canvas_transform()
	var shader: ShaderMaterial = vignette.material
	shader.set_shader_parameter(&"view_size", vignette.size)
	shader.set_shader_parameter(&"lantern", to_screen * lantern.global_position)
	shader.set_shader_parameter(&"haven", to_screen * _get_haven())
