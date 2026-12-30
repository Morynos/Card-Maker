class_name ForestAmbience
extends Node
## Dźwięki lasu: wiatr gra zawsze, a na nim warstwa dnia (ptaki) albo nocy (świerszcze).
## Każde włączenie i wyłączenie to płynne przejście głośności, bez nagłych skoków.

const WIND := &"Wind"
const BIRDS := &"Birds"
const NIGHT := &"Night"
## Wejście do lasu i przejście między ptakami a świerszczami w sekundach.
const FADE_IN_TIME := 2.5

## Docelowa głośność każdej warstwy; zapas chroni małe głośniki telefonu przed charczeniem.
@export var volumes_db: Dictionary[StringName, float] = {WIND: -13.0, BIRDS: -13.0, NIGHT: -17.0}

var _tweens: Dictionary[StringName, Tween] = {}


## Warstwy, które mają grać o danej porze.
static func get_layers(is_night: bool) -> Array[StringName]:
	return [WIND, NIGHT if is_night else BIRDS]


func get_player(layer: StringName) -> AudioStreamPlayer:
	return get_node(NodePath(layer))


## Doprowadza do głosu warstwy tej pory, a pozostałe wycisza.
func play(is_night: bool) -> void:
	var wanted := get_layers(is_night)
	for layer: StringName in [WIND, BIRDS, NIGHT]:
		_fade(layer, db_to_linear(volumes_db[layer]) if layer in wanted else 0.0, FADE_IN_TIME)


## Wycisza cały las.
func stop(fade_time: float) -> void:
	for layer: StringName in [WIND, BIRDS, NIGHT]:
		_fade(layer, 0.0, fade_time)


func _fade(layer: StringName, volume: float, time: float) -> void:
	var player := get_player(layer)
	if volume == 0.0 and not player.playing:
		return
	if _tweens.has(layer):
		_tweens[layer].kill()
	if not player.playing:
		player.volume_linear = 0.0
		player.play()
	var tween := create_tween()
	tween.tween_property(player, ^"volume_linear", volume, time)
	if volume == 0.0:
		tween.tween_callback(player.stop)
	_tweens[layer] = tween
