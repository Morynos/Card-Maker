extends GutTest
## Geometria izometryczna i szukanie drogi, bez sceny.

const SIZE := Vector2(6, 6)
const TABLE := Rect2(2, 2, 2, 1)
const MARGIN := 0.3

var navigation: RoomNavigation


func before_each() -> void:
	navigation = RoomNavigation.new(SIZE, [TABLE] as Array[Rect2], MARGIN)


func _assert_path_is_free(from: Vector2, path: PackedVector2Array) -> void:
	for point in path:
		for i in 21:
			var tile := from.lerp(point, i / 20.0)
			if i > 0 and not navigation.is_walkable(tile):
				fail_test("droga wchodzi w mebel w %s" % tile)
				return
		from = point


func test_iso_conversion_is_reversible_and_uses_48x24_tiles() -> void:
	assert_eq(IsoGrid.to_screen(Vector2(1, 0)), Vector2(24, 12))
	assert_eq(IsoGrid.to_screen(Vector2(0, 1)), Vector2(-24, 12))
	assert_almost_eq(IsoGrid.to_tile(IsoGrid.to_screen(Vector2(3.5, 1.25))), Vector2(3.5, 1.25), Vector2(0.001, 0.001))


func test_clear_way_is_a_single_straight_segment() -> void:
	assert_eq(navigation.find_path(Vector2(1, 5), Vector2(5, 5)), PackedVector2Array([Vector2(5, 5)]))


func test_path_goes_around_furniture() -> void:
	var from := Vector2(3, 1)
	var path := navigation.find_path(from, Vector2(3, 4))
	assert_gt(path.size(), 1)
	assert_eq(path[-1], Vector2(3, 4))
	_assert_path_is_free(from, path)


func test_blocked_goal_leads_to_the_nearest_free_place() -> void:
	for goal: Vector2 in [Vector2(3, 2.9), Vector2(-4, 3), Vector2(20, 20)]:
		var path := navigation.find_path(Vector2(1, 5), goal)
		assert_true(navigation.is_walkable(path[-1]), str(goal))


func test_edge_path_picks_the_closest_side() -> void:
	assert_almost_eq(navigation.find_path_to_edge(Vector2(3, 5), TABLE)[-1], Vector2(3, 3.32), Vector2(0.01, 0.01))
	assert_almost_eq(navigation.find_path_to_edge(Vector2(3, 1), TABLE)[-1], Vector2(3, 1.68), Vector2(0.01, 0.01))


func test_wall_normals_point_along_the_tiles() -> void:
	assert_almost_eq(IsoGrid.to_ground_normal(Vector2(-1, 2)), Vector2.DOWN, Vector2(0.001, 0.001))
	assert_almost_eq(IsoGrid.to_ground_normal(Vector2(1, 2)), Vector2.RIGHT, Vector2(0.001, 0.001))
