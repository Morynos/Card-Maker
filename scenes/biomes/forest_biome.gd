class_name ForestBiome
extends WorldScreen
## Las przed chatą alchemika: pierwsze miejsce za drzwiami bazy. Na razie służy do spacerów.
##
## Mapa jest w [ForestLayout], a jej obrazek i położenie chaty ustala tools/forest/generate_forest.py.

## Drzwi chaty; ekran jest już ciemny.
signal hut_requested

## Plama słońca na ziemi i miękki snop, który pada na nią z lewej góry.
const SUN_SPOT_SIZE := Vector2(150.0, 78.0)
const SUN_BEAM_SIZE := Vector2(74.0, 250.0)
const SUN_BEAM_POSITION := Vector2(-40.0, -78.0)
const SUN_BEAM_ANGLE := -0.47
const SUN_COLOR := Color(1.0, 0.89, 0.58)

@export var layout: ForestLayout

@onready var hut: RoomProp = %Hut
@onready var ambience: ForestAmbience = %Ambience
@onready var dread: ForestDread = %Dread
@onready var _sunlight: Node2D = %Sunlight
@onready var _hut_lights: SpriteFrames = hut.sprite.emissive_frames


## Miejsce tuż przed progiem chaty, w kaflach.
func get_door_tile() -> Vector2:
	var door := hut.get_use_rect()
	return Vector2(door.get_center().x, door.end.y + PATH_MARGIN + 0.1)


func _build_world() -> void:
	%Map.build(layout, %Walls)
	dread.setup(layout, hut)
	for spot in layout.sun_spots:
		_sunlight.add_child(_create_sun_glow(spot, SUN_SPOT_SIZE, 0.32))
		var beam := _create_sun_glow(spot + SUN_BEAM_POSITION, SUN_BEAM_SIZE, 0.17)
		beam.rotation = SUN_BEAM_ANGLE
		_sunlight.add_child(beam)


func _create_navigation() -> TileNavigation:
	return ForestNavigation.new(layout, [hut.get_blocked_rect()], PATH_MARGIN)


func _place_alchemist() -> void:
	alchemist.tile = get_door_tile()
	# Właśnie wyszedł, więc patrzy w las.
	alchemist.look_at_tile(alchemist.tile + Vector2(0.0, 1.0))


func _get_view_bounds() -> Rect2:
	return Rect2(Vector2.ZERO, layout.size)


func _activate(action: StringName) -> void:
	match action:
		&"enter_hut":
			ambience.stop(FADE_OUT_TIME)
			fade_out(hut_requested.emit)
		_:
			super(action)


func _on_day_changed() -> void:
	super()
	var is_night := player.day_cycle.is_night()
	# W dzień okna i lampion są tylko namalowane, w nocy świecą mimo ciemnego otoczenia.
	hut.sprite.emissive_frames = _hut_lights if is_night else null
	_sunlight.visible = not is_night
	%DayAir.visible = not is_night
	%Fireflies.visible = is_night
	dread.set_active(is_night)
	ambience.play(is_night)


func _create_sun_glow(spot: Vector2, glow_size: Vector2, alpha: float) -> RoomGlow:
	var glow := RoomGlow.new()
	glow.position = spot
	glow.color = SUN_COLOR
	glow.pulse_color = SUN_COLOR
	glow.halo_size = glow_size
	glow.halo_alpha = alpha
	# Korony się kołyszą, więc każda plama powoli jaśnieje i gaśnie we własnym tempie.
	glow.rhythm = RoomGlow.Rhythm.PULSE
	glow.amount = 0.22
	glow.period = 5.0 + fmod(spot.x * 0.37 + spot.y * 0.11, 3.0)
	return glow
