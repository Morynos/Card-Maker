extends GutTest

const PLAYER := BattleUnit.Team.PLAYER
const ENEMY := BattleUnit.Team.ENEMY


func test_path_is_orthogonal_and_shortest() -> void:
	var path := BattleGrid.new().find_path(Vector2i(0, 0), Vector2i(3, 2))
	assert_eq(path.size(), 6)
	for i in range(1, path.size()):
		assert_eq(BattleGrid.distance(path[i - 1], path[i]), 1)


func test_path_goes_around_occupied_cells() -> void:
	var grid := BattleGrid.new()
	for y in 3:
		grid.set_occupied(Vector2i(1, y), true)
	var path := grid.find_path(Vector2i(0, 0), Vector2i(2, 0))
	assert_eq(path.size(), 9)
	assert_has(path, Vector2i(1, 3))


func test_path_is_empty_when_blocked() -> void:
	var grid := BattleGrid.new()
	for y in BattleGrid.ROWS:
		grid.set_occupied(Vector2i(1, y), true)
	assert_eq(grid.find_path(Vector2i(0, 0), Vector2i(2, 0)).size(), 0)


func test_path_starts_from_own_occupied_cell() -> void:
	var grid := BattleGrid.new()
	grid.set_occupied(Vector2i(0, 0), true)
	assert_eq(grid.find_path(Vector2i(0, 0), Vector2i(2, 0)).size(), 3)
	assert_true(grid.is_occupied(Vector2i(0, 0)), "pole startowe pozostaje zajęte")


func test_placement_rules() -> void:
	var simulation := BattleSimulation.new()
	var definition := BattleTestFactory.unit()
	assert_null(simulation.place_unit(definition, PLAYER, Vector2i(3, 0)), "cudza połowa")
	assert_null(simulation.place_unit(definition, ENEMY, Vector2i(2, 0)), "cudza połowa")
	assert_null(simulation.place_unit(definition, PLAYER, Vector2i(0, 4)), "poza siatką")
	assert_not_null(simulation.place_unit(definition, PLAYER, Vector2i(0, 0)))
	assert_null(simulation.place_unit(definition, PLAYER, Vector2i(0, 0)), "zajęte pole")
	for i in 5:
		assert_not_null(simulation.place_unit(definition, PLAYER, Vector2i(1 + i / 4, i % 4)))
	assert_null(simulation.place_unit(definition, PLAYER, Vector2i(0, 3)), "limit 6 kart")


func test_unit_walks_until_target_in_range() -> void:
	for attack_range: int in [1, 3]:
		var simulation := BattleSimulation.new()
		var walker := simulation.place_unit(
			BattleTestFactory.unit({"range": attack_range}), PLAYER, Vector2i(0, 0)
		)
		# Cel z zasięgiem na całą planszę i bez ataku stoi w miejscu.
		var dummy := simulation.place_unit(
			BattleTestFactory.unit({"range": 9, "atk": 0}), ENEMY, Vector2i(5, 0)
		)
		watch_signals(simulation)
		simulation.start()
		while simulation.state == BattleSimulation.State.RUNNING and dummy.hp == dummy.max_hp:
			simulation.tick()
		assert_eq(walker.cell, Vector2i(5 - attack_range, 0))
		assert_signal_emit_count(simulation, "unit_moved", 5 - attack_range)
		assert_almost_eq(
			simulation.elapsed,
			BattleSimulation.MOVE_DURATION * (5 - attack_range) + BattleSimulation.TICK,
			0.001
		)


func test_units_never_share_a_cell() -> void:
	var simulation := BattleSimulation.new()
	for i in 6:
		simulation.place_unit(BattleTestFactory.unit(), PLAYER, Vector2i(i / 4, i % 4))
		simulation.place_unit(BattleTestFactory.unit(), ENEMY, Vector2i(5 - i / 4, i % 4))
	simulation.start()
	var collisions := 0
	while simulation.state == BattleSimulation.State.RUNNING:
		simulation.tick()
		var cells: Dictionary[Vector2i, bool] = {}
		for unit in simulation.units:
			if unit.is_alive():
				collisions += int(cells.has(unit.cell))
				cells[unit.cell] = true
	assert_eq(collisions, 0)
