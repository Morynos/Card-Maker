extends GutTest
## Groza nocnego lasu: latarnia, winieta, mgła i oczy w ciemności, a w dzień nic z tego.

const FOREST := preload("res://scenes/biomes/forest_biome.tscn")
const ALCHEMY := preload("res://data/alchemy/default_alchemy.tres")
const MATCH := preload("res://data/match/default_match.tres")
const DEEP := Vector2(870, 900)

var forest: ForestBiome
var dread: ForestDread
var lantern: NightLantern
var eyes: NightEyes


func before_each() -> void:
	forest = FOREST.instantiate()
	forest.player = PlayerState.new(ALCHEMY, MATCH.starting_deck)
	add_child_autofree(forest)
	dread = forest.dread
	lantern = dread.lantern
	eyes = dread.eyes


func _set_phase(phase: DayCycle.Phase) -> void:
	forest.player.day_cycle.advance_to(phase)


## Noc w głębi lasu z kamerą na postaci.
func _go_deep() -> void:
	_set_phase(DayCycle.Phase.NIGHT)
	_stand_at(DEEP)
	await wait_physics_frames(3)
	eyes.set_process(false)


func _stand_at(point: Vector2) -> void:
	forest.alchemist.tile = IsoGrid.to_tile(point)
	forest.snap_camera()


func test_everything_is_on_only_at_night() -> void:
	for phase: DayCycle.Phase in [DayCycle.Phase.DAY, DayCycle.Phase.NIGHT, DayCycle.Phase.DAY]:
		if phase != forest.player.day_cycle.phase:
			_set_phase(phase)
		var is_night := phase == DayCycle.Phase.NIGHT
		assert_eq(dread.is_active, is_night)
		for node: CanvasItem in [lantern, dread.fog, dread.vignette]:
			assert_eq(node.is_visible_in_tree(), is_night, node.name)
		for node: Node in [dread, lantern, eyes]:
			assert_eq(node.can_process(), is_night, node.name)


func test_day_keeps_its_bright_ambient() -> void:
	assert_eq(forest.lighting.color, Color(1, 0.97, 0.88))
	assert_false(eyes.visible)


func test_daybreak_closes_the_eyes() -> void:
	await _go_deep()
	eyes.open_at(eyes.spots[0])
	_set_phase(DayCycle.Phase.DAY)
	assert_false(eyes.is_open)
	assert_false(eyes.visible)


func test_lantern_follows_the_alchemist_and_flickers_gently() -> void:
	await _go_deep()
	assert_almost_eq(lantern.global_position, forest.alchemist.global_position, Vector2(1, 20))
	assert_gt(lantern._light.color.r, lantern._light.color.b, "ciepłe światło")
	lantern.set_physics_process(false)
	lantern.dimmer = 1.0
	var energies: Array[float] = []
	var scales: Array[float] = []
	for i in 1200:
		lantern._physics_process(1.0 / 60.0)
		energies.append(lantern.get_energy() / lantern.energy)
		scales.append(lantern.get_radius_scale())
	for i in range(1, energies.size()):
		if absf(energies[i] - energies[i - 1]) > 0.05 or absf(scales[i] - scales[i - 1]) > 0.01:
			fail_test("światło skacze zamiast drżeć")
			return
	assert_between(energies.min(), 1.0 - lantern.flicker - 0.001, 0.97)
	assert_between(energies.max(), 1.03, 1.0 + lantern.flicker + 0.001)
	assert_between(scales.min(), 1.0 - lantern.breath - 0.001, 0.99)
	assert_between(scales.max(), 1.01, 1.0 + lantern.breath + 0.001)


func test_lantern_is_turned_down_by_the_lit_hut() -> void:
	assert_eq(ForestDread.get_dimmer(0.0), ForestDread.LANTERN_AT_HAVEN)
	assert_eq(ForestDread.get_dimmer(500.0), 1.0)
	_set_phase(DayCycle.Phase.NIGHT)
	await wait_process_frames(2)
	assert_lt(lantern.dimmer, 0.7, "przy drzwiach")
	_stand_at(DEEP)
	await wait_process_frames(2)
	assert_eq(lantern.dimmer, 1.0)


func test_vignette_knows_where_the_lights_are() -> void:
	await _go_deep()
	var shader: ShaderMaterial = dread.vignette.material
	var size: Vector2 = shader.get_shader_parameter(&"view_size")
	assert_eq(size, forest.get_node("%View").size)
	assert_true(Rect2(Vector2.ZERO, size).has_point(shader.get_shader_parameter(&"lantern")))
	assert_lt(shader.get_shader_parameter(&"haven").y, 0.0, "chata jest poza kadrem, u góry")


func test_eyes_wait_only_in_the_dark_thicket() -> void:
	assert_gt(eyes.spots.size(), 100)
	for spot in eyes.spots:
		if spot.distance_to(forest.hut.position) < NightEyes.HUT_DISTANCE:
			fail_test("oczy w świetle chaty: %s" % spot)
			return
	await _go_deep()
	for i in 40:
		assert_true(eyes.try_open())
		assert_false(lantern.covers(eyes.position, NightEyes.OPEN_REACH), "poza kręgiem latarni")
		assert_true(eyes.get_view_rect().has_point(eyes.position), "w kadrze")
		eyes.close()


func test_eyes_show_up_for_a_moment_every_dozen_seconds() -> void:
	await _go_deep()
	eyes.close()
	var opened_at: Array[float] = []
	var closed_at: Array[float] = [0.0]
	var blinks := 0
	var time := 0.0
	while closed_at.size() < 6:
		var was_open := eyes.is_open
		eyes._process(0.05)
		time += 0.05
		if eyes.is_open and eyes.is_blinking():
			blinks += 1
		if eyes.is_open and not was_open:
			opened_at.append(time)
		elif was_open and not eyes.is_open:
			closed_at.append(time)
	for i in opened_at.size():
		assert_between(opened_at[i] - closed_at[i], NightEyes.WAIT_MIN - 0.1, NightEyes.WAIT_MAX + 0.1)
		assert_between(closed_at[i + 1] - opened_at[i], 1.9, 4.1)
	assert_gt(blinks, 5, "mrugają")


func test_eyes_vanish_at_once_when_the_lantern_reaches_them() -> void:
	await _go_deep()
	assert_true(eyes.try_open())
	eyes._process(0.5)
	assert_true(eyes.visible)
	_stand_at(eyes.position + Vector2(40.0, 20.0))
	eyes._process(0.016)
	assert_false(eyes.is_open)
	assert_false(eyes.visible)
