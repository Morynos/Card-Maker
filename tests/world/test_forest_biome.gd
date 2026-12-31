extends GutTest
## Las: granice, kolizje, kamera, Y-sort, pora dnia i dźwięk.

const FOREST := preload("res://scenes/biomes/forest_biome.tscn")
const ALCHEMY := preload("res://data/alchemy/default_alchemy.tres")
const MATCH := preload("res://data/match/default_match.tres")
const STEP := 1.0 / 60.0

var forest: ForestBiome
var alchemist: RoomAlchemist
var layout: ForestLayout


func before_each() -> void:
	forest = FOREST.instantiate()
	forest.player = PlayerState.new(ALCHEMY, MATCH.starting_deck)
	forest.preview_touch_controls = true
	add_child_autofree(forest)
	alchemist = forest.alchemist
	layout = forest.layout


func _is_inside(point: Vector2) -> bool:
	if not Geometry2D.is_point_in_polygon(point, layout.outlines[0]):
		return false
	for i in range(1, layout.outlines.size()):
		if Geometry2D.is_point_in_polygon(point, layout.outlines[i]):
			return false
	return true


## Odległość na podłodze w kaflach.
func _ground_distance(a: Vector2, b: Vector2) -> float:
	return IsoGrid.to_tile(a - b).length()


func _set_night(is_night: bool) -> void:
	forest.player.day_cycle.advance_to(DayCycle.Phase.NIGHT if is_night else DayCycle.Phase.DAY)


func test_alchemist_starts_at_the_door_looking_at_the_forest() -> void:
	assert_almost_eq(alchemist.tile, forest.get_door_tile(), Vector2(0.01, 0.01))
	assert_eq(alchemist.sprite.facing, &"left")
	assert_true(_is_inside(alchemist.position))
	assert_false(forest.hut.get_blocked_rect().grow(RoomAlchemist.RADIUS).has_point(alchemist.tile))
	await wait_physics_frames(3)
	assert_true(forest.hut.is_near)
	assert_true(forest.action_button.visible)
	assert_eq(forest.action_button.text, "Wejdź do bazy")


func test_map_is_about_three_times_bigger_than_the_room() -> void:
	var room: Vector2 = load("res://assets/room/room_back.png").get_size()
	var ground: Sprite2D = forest.get_node("View/Viewport/World/Ground")
	assert_eq(ground.texture.get_size(), layout.size, "obrazek pokrywa całą mapę")
	for ratio: float in [layout.size.x / room.x, layout.size.y / room.y]:
		assert_between(ratio, 2.5, 3.0)


func test_camera_stops_exactly_at_the_edges_of_the_forest() -> void:
	var camera := forest.camera
	assert_eq([camera.limit_left, camera.limit_top], [0, 0])
	assert_eq([camera.limit_right, camera.limit_bottom], [int(layout.size.x), int(layout.size.y)])
	assert_eq(camera.process_callback, Camera2D.CAMERA2D_PROCESS_PHYSICS)
	assert_true(camera.position_smoothing_enabled)


func test_trees_share_the_y_sort_with_the_alchemist() -> void:
	var map: ForestMap = forest.get_node("%Map")
	assert_true(map.y_sort_enabled)
	assert_eq(map.get_parent(), alchemist.get_parent())
	assert_eq(map.find_children("*", "Sprite2D", false, false).size(), layout.positions.size())
	for i in layout.positions.size():
		var sprite: Sprite2D = map.get_child(i)
		assert_eq(sprite.z_index, 0)
		var base := -sprite.offset.y
		if base < sprite.texture.get_height() * 0.5 or base > sprite.texture.get_height():
			fail_test("pivot nie leży u podstawy: %d" % i)
			return


func test_map_has_every_kind_of_object() -> void:
	assert_eq(layout.kinds.size(), 7)
	for kind in layout.kinds.size():
		assert_gt(layout.kind_ids.count(kind), 5, str(kind))
	for id in layout.solid_ids:
		assert_gt(layout.get_kind(id).radius, 0.0)
		assert_lt(layout.get_kind(id).radius, 1.0, "kolizja tylko przy pniu")


func test_borders_are_smooth_and_leave_no_traps() -> void:
	for outline in layout.outlines:
		for i in outline.size():
			var a := IsoGrid.to_tile(outline[i] - outline[i - 1])
			var b := IsoGrid.to_tile(outline[(i + 1) % outline.size()] - outline[i])
			assert_lt(absf(a.angle_to(b)), deg_to_rad(45.0), "ostry róg w %s" % outline[i])
	# Między pniem a czymkolwiek innym mieści się cała postać.
	var width := RoomAlchemist.RADIUS * 2.0
	for i in layout.solid_ids.size():
		var id := layout.solid_ids[i]
		var trunk := layout.get_kind(id).radius
		for outline in layout.outlines:
			for point in outline:
				if _ground_distance(point, layout.positions[id]) < trunk + width:
					fail_test("za wąsko przy granicy: %s" % layout.positions[id])
		for other in layout.solid_ids.slice(i + 1):
			if _ground_distance(layout.positions[other], layout.positions[id]) < trunk + layout.get_kind(other).radius + width:
				fail_test("za wąsko między pniami: %s" % layout.positions[id])


func test_alchemist_never_leaves_the_map_and_slides_along_the_border() -> void:
	await wait_physics_frames(1)
	alchemist.set_physics_process(false)
	var stuck := 0
	var tries := 0
	var outline := layout.outlines[0]
	for i in range(0, outline.size(), 9):
		var along := (outline[(i + 1) % outline.size()] - outline[i]).normalized()
		for side: float in [1.0, -1.0]:
			var inward := along.orthogonal() * side
			var start := outline[i] + inward * 14.0
			if not _is_inside(start) or forest.hut.get_blocked_rect().grow(0.6).has_point(IsoGrid.to_tile(start)):
				continue
			alchemist.position = start
			alchemist.velocity = Vector2.ZERO
			# Pod skosem w brzeg: ma się zsuwać, a nie stanąć ani przejść.
			alchemist.stick = (along * 1.2 - inward).normalized()
			for step in 24:
				alchemist._physics_process(STEP)
			tries += 1
			assert_true(_is_inside(alchemist.position), "uciekł w %s" % alchemist.position)
			if alchemist.position.distance_to(start) < 12.0:
				stuck += 1
	assert_gt(tries, 30)
	assert_eq(stuck, 0, "nigdzie się nie zahacza")


func test_alchemist_walks_around_a_trunk_without_stopping() -> void:
	await wait_physics_frames(1)
	alchemist.set_physics_process(false)
	var checked := 0
	for id in layout.solid_ids:
		var tree := layout.positions[id]
		# Prosto w pień, w tym dokładnie w jego środek.
		for shift: float in [0.0, 1.0, -3.0]:
			alchemist.position = tree + Vector2(-34.0, shift)
			if layout.get_kind(id).radius > 0.4 or not _is_inside(alchemist.position):
				continue
			alchemist.velocity = Vector2.ZERO
			alchemist.stick = Vector2.RIGHT
			for step in 75:
				alchemist._physics_process(STEP)
			assert_gt(alchemist.position.x, tree.x + 4.0, "utknął na pniu w %s" % tree)
			checked += 1
	assert_gt(checked, 30)


func test_click_finds_a_way_through_the_forest() -> void:
	var start := alchemist.tile
	for goal: Vector2 in [Vector2(300, 860), Vector2(1400, 380), Vector2(870, 990)]:
		var path := forest.navigation.find_path(start, IsoGrid.to_tile(goal))
		assert_gt(path.size(), 1)
		assert_lt(_ground_distance(IsoGrid.to_screen(path[-1]), goal), 1.0)
		for point in path:
			assert_true(_is_inside(IsoGrid.to_screen(point)))
	alchemist.tile = forest.get_door_tile() + Vector2(0.0, 5.0)
	var home := forest.navigation.find_path_to_edge(alchemist.tile, forest.hut.get_use_rect())
	assert_lt(home[-1].distance_to(forest.get_door_tile()), 1.2, "pod same drzwi")


func test_clicking_the_door_enters_the_hut() -> void:
	watch_signals(forest)
	alchemist.tile = forest.get_door_tile() + Vector2(0.0, 2.0)
	forest.click(forest.hut.position + Vector2(-59, 6))
	assert_true(forest.hut.highlighted)
	await wait_for_signal(forest.hut_requested, 6.0)
	assert_signal_emit_count(forest, "hut_requested", 1)


func test_day_has_sunlight_and_night_has_fireflies_and_a_lit_hut() -> void:
	var day_air: Node2D = forest.get_node("%DayAir")
	var fireflies: CPUParticles2D = forest.get_node("%Fireflies")
	var sunlight: Node2D = forest.get_node("%Sunlight")
	assert_gt(sunlight.get_child_count(), 10)
	for is_night: bool in [false, true, false]:
		if is_night != forest.player.day_cycle.is_night():
			_set_night(is_night)
		assert_eq(day_air.visible, not is_night)
		assert_eq(sunlight.visible, not is_night)
		assert_eq(fireflies.visible, is_night)
		assert_eq(forest.hut.sprite.emissive_frames != null, is_night, "okna świecą tylko w nocy")
	_set_night(true)
	assert_between(forest.lighting.color.get_luminance(), 0.2, 0.35, "ciemno, ale czytelnie na telefonie")
	assert_lt(fireflies.amount, 80, "świetliki tylko gdzieniegdzie")
	assert_gt(forest.lighting.color.b, forest.lighting.color.r, "chłodny ambient")
	var lantern: RoomGlow = forest.hut.get_node("LanternLight")
	assert_gt(lantern._light.energy, 0.8)
	assert_gt(lantern._light.color.r, lantern._light.color.b, "ciepły lampion")
