extends GutTest
## Losowe odgłosy nocy: tylko w nocy, z różnych stron, nigdy dwa naraz, oraz same pliki.

const FOREST := preload("res://scenes/biomes/forest_biome.tscn")
const ALCHEMY := preload("res://data/alchemy/default_alchemy.tres")
const MATCH := preload("res://data/match/default_match.tres")
const FILES := ["night_wolf_howl", "night_wing_flap", "night_twig_snap", "night_owl_or_creak"]

var forest: ForestBiome
var player: ForestNightSounds


func before_each() -> void:
	forest = FOREST.instantiate()
	forest.player = PlayerState.new(ALCHEMY, MATCH.starting_deck)
	add_child_autofree(forest)
	player = forest.ambience.night_sounds


func _set_phase(phase: DayCycle.Phase) -> void:
	forest.player.day_cycle.advance_to(phase)


func _finish_fade() -> void:
	player._tween.custom_step(10.0)


func test_sounds_come_only_at_night() -> void:
	assert_false(player.is_active)
	assert_false(player.is_processing(), "w dzień nic nie odlicza")
	_set_phase(DayCycle.Phase.NIGHT)
	assert_true(player.is_active)
	assert_false(player.playing, "najpierw cisza")
	player._process(NightSoundPicker.WAIT_MAX)
	assert_true(player.playing)
	_set_phase(DayCycle.Phase.DAY)
	assert_false(player.is_active)
	assert_false(player.is_processing())
	_finish_fade()
	assert_false(player.playing)


func test_returning_to_the_hut_fades_the_sound_out() -> void:
	_set_phase(DayCycle.Phase.NIGHT)
	player._process(NightSoundPicker.WAIT_MAX)
	var volume := player.volume_linear
	forest.use_prop(forest.hut)
	assert_true(player.playing, "nie urywa się od razu")
	assert_almost_eq(player.volume_linear, volume, 0.001)
	player._tween.custom_step(WorldScreen.FADE_OUT_TIME / 2.0)
	assert_almost_eq(player.volume_linear, volume / 2.0, 0.01)
	_finish_fade()
	assert_false(player.playing)
	assert_false(player.is_processing(), "nic już się nie odezwie")


func test_picked_sounds_vary_within_limits_and_never_overlap() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var picker := NightSoundPicker.new(player.sounds, rng)
	assert_between(picker.pick_wait(), NightSoundPicker.WAIT_MIN, NightSoundPicker.WAIT_MAX)
	var counts: Dictionary[NightSound, int] = {}
	var left := 0
	for i in 400:
		var previous := picker.sound
		picker.pick()
		var wait := picker.pick_wait()
		counts[picker.sound] = counts.get(picker.sound, 0) + 1
		left += int(picker.side < 0.0)
		var is_good := (
			picker.sound != previous
			and picker.pitch >= 0.88 and picker.pitch <= 1.12
			and absf(picker.side) > 0.5 and absf(picker.side) <= 1.0
			and picker.volume_db <= picker.sound.volume_db
			and picker.volume_db >= picker.sound.volume_db - picker.sound.distance_db
			and wait >= NightSoundPicker.WAIT_MIN and wait <= NightSoundPicker.WAIT_MAX
			and wait > picker.get_duration()
		)
		if not is_good:
			fail_test("zły los %d: %s, przerwa %f" % [i, picker.sound.stream.resource_path, wait])
			return
	assert_eq(counts.size(), 4)
	assert_gt(counts.values().min(), 60, "każdy odgłos trafia się regularnie")
	assert_between(left, 150, 250, "obie strony lasu")


func test_a_sound_longer_than_the_wait_still_ends_first() -> void:
	var long := NightSound.new()
	long.stream = load("res://assets/audio/ambient/forest_wind.wav")
	var picker := NightSoundPicker.new([long, long.duplicate()] as Array[NightSound])
	picker.pick()
	assert_gt(picker.pick_wait(), picker.get_duration())


func test_sound_is_heard_from_its_side() -> void:
	_set_phase(DayCycle.Phase.NIGHT)
	# Zostaje sam odgłos, bez podkładu.
	for layer: StringName in [ForestAmbience.WIND, ForestAmbience.BIRDS, ForestAmbience.NIGHT]:
		forest.ambience.get_player(layer).stream = null
	var center := player.get_viewport_rect().get_center().x
	for i in 3:
		player._process(100.0)
		var is_left := player.picker.side < 0.0
		assert_eq(player.global_position.x < center, is_left)
		var loudest := [0.0, 0.0]
		for frame in 30:
			await wait_process_frames(1)
			# Mikser idzie w czasie rzeczywistym, także gdy testy biegną ze stałym krokiem.
			OS.delay_msec(15)
			loudest[0] = maxf(loudest[0], db_to_linear(AudioServer.get_bus_peak_volume_left_db(0, 0)))
			loudest[1] = maxf(loudest[1], db_to_linear(AudioServer.get_bus_peak_volume_right_db(0, 0)))
		var near: float = loudest[0 if is_left else 1]
		var far: float = loudest[1 if is_left else 0]
		assert_gt(near, 0.001, "słychać")
		assert_gt(near, far * 1.8, "głośniej z tej strony")
		assert_gt(far, 0.0, "druga strona nie jest głucha")
		player.stop()
		await wait_process_frames(2)
		OS.delay_msec(150)


func test_files_are_single_shots_with_headroom() -> void:
	assert_eq(player.sounds.size(), FILES.size())
	for i in FILES.size():
		var stream: AudioStreamWAV = player.sounds[i].stream
		assert_eq(stream.resource_path.get_file(), "%s.wav" % FILES[i])
		assert_eq(stream.loop_mode, AudioStreamWAV.LOOP_DISABLED)
		assert_between(stream.get_length(), 1.5, 7.0)
		assert_false(stream.stereo, "stronę wybiera gra")
		assert_lt(player.sounds[i].volume_db, -5.0)
		var playback := stream.instantiate_playback()
		playback.start()
		var peak := 0.0
		for frame in playback.mix_audio(1.0, int(AudioServer.get_mix_rate() * stream.get_length())):
			peak = maxf(peak, absf(frame.x))
		assert_between(peak, 0.2, db_to_linear(-1.0), FILES[i])
