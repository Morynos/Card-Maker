extends GutTest
## Dźwięk lasu: warstwy dnia i nocy, przejścia oraz same pliki.

const FOREST := preload("res://scenes/biomes/forest_biome.tscn")
const ALCHEMY := preload("res://data/alchemy/default_alchemy.tres")
const MATCH := preload("res://data/match/default_match.tres")
const WIND := ForestAmbience.WIND
const BIRDS := ForestAmbience.BIRDS
const NIGHT := ForestAmbience.NIGHT
const FILES: Dictionary[StringName, String] = {
	WIND: "forest_wind", BIRDS: "forest_birds_day", NIGHT: "forest_night_eerie",
}

var forest: ForestBiome
var ambience: ForestAmbience


func _enter(is_night: bool) -> void:
	forest = FOREST.instantiate()
	forest.player = PlayerState.new(ALCHEMY, MATCH.starting_deck)
	if is_night:
		forest.player.day_cycle.advance_to(DayCycle.Phase.NIGHT)
	add_child_autofree(forest)
	ambience = forest.ambience


func _get_playing() -> Array[StringName]:
	var playing: Array[StringName] = []
	for layer: StringName in [WIND, BIRDS, NIGHT]:
		if ambience.get_player(layer).playing:
			playing.append(layer)
	return playing


## Przewija przejścia głośności bez czekania.
func _finish_fades() -> void:
	for tween: Tween in ambience._tweens.values():
		if tween.is_valid():
			tween.custom_step(10.0)


func test_wind_always_plays_with_the_layer_of_the_phase() -> void:
	assert_eq(ForestAmbience.get_layers(false), [WIND, BIRDS] as Array[StringName])
	assert_eq(ForestAmbience.get_layers(true), [WIND, NIGHT] as Array[StringName])
	_enter(false)
	assert_eq(_get_playing(), [WIND, BIRDS] as Array[StringName])
	_enter(true)
	assert_eq(_get_playing(), [WIND, NIGHT] as Array[StringName])


func test_entering_fades_in_from_silence() -> void:
	_enter(false)
	for layer: StringName in [WIND, BIRDS]:
		assert_almost_eq(ambience.get_player(layer).volume_linear, 0.0, 0.01)
	_finish_fades()
	for layer: StringName in [WIND, BIRDS]:
		assert_almost_eq(ambience.get_player(layer).volume_db, ambience.volumes_db[layer], 0.1)


func test_nightfall_swaps_birds_for_crickets() -> void:
	_enter(false)
	_finish_fades()
	forest.player.day_cycle.advance_to(DayCycle.Phase.NIGHT)
	assert_eq(_get_playing(), [WIND, BIRDS, NIGHT] as Array[StringName], "warstwy się przenikają")
	_finish_fades()
	assert_eq(_get_playing(), [WIND, NIGHT] as Array[StringName])


func test_leaves_are_quieter_at_night() -> void:
	_enter(true)
	_finish_fades()
	assert_almost_eq(ambience.get_player(WIND).volume_db, ambience.volumes_db[WIND] + ambience.night_wind_db, 0.1)
	assert_lt(ambience.night_wind_db, -3.0)


func test_returning_to_the_hut_fades_everything_out() -> void:
	_enter(true)
	_finish_fades()
	forest.use_prop(forest.hut)
	assert_eq(_get_playing(), [WIND, NIGHT] as Array[StringName], "nie urywa się od razu")
	_finish_fades()
	assert_eq(_get_playing(), [] as Array[StringName])


func test_files_are_long_loops_with_headroom() -> void:
	_enter(false)
	for layer in FILES:
		var stream: AudioStreamWAV = ambience.get_player(layer).stream
		assert_string_ends_with(stream.resource_path, "%s.wav" % FILES[layer])
		assert_gt(stream.get_length(), 15.0)
		assert_eq(stream.loop_mode, AudioStreamWAV.LOOP_FORWARD)
		assert_eq(stream.loop_begin, 0)
		assert_almost_eq(float(stream.loop_end) / stream.mix_rate, stream.get_length(), 0.01, "pętla obejmuje cały plik")
		assert_lt(ambience.volumes_db[layer], -10.0, "spokojny poziom")


func test_decoded_sound_is_neither_silent_nor_clipped() -> void:
	_enter(false)
	for layer in FILES:
		var playback := ambience.get_player(layer).stream.instantiate_playback()
		playback.start()
		var peak := 0.0
		var energy := 0.0
		var frames := playback.mix_audio(1.0, 44100 * 14)
		for i in range(0, frames.size(), 3):
			peak = maxf(peak, absf(frames[i].x))
			energy += frames[i].x * frames[i].x
		assert_between(peak, 0.1, 0.9, layer)
		assert_gt(sqrt(energy / (frames.size() / 3.0)), 0.005, layer)
