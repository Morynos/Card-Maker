extends GutTest

const PLAYER := BattleUnit.Team.PLAYER
const ENEMY := BattleUnit.Team.ENEMY
const SANDBOX := preload("res://scenes/sandbox/battle_sandbox.tscn")


func test_cards_are_split_into_survivors_and_destroyed() -> void:
	var simulation := BattleSimulation.new()
	# Dwie kopie tej samej karty: ginie tylko ta na pierwszej linii.
	var card := BattleTestFactory.unit({"hp": 20, "range": 4, "atk": 10})
	var front := simulation.place_unit(card, PLAYER, Vector2i(2, 0))
	var back := simulation.place_unit(card, PLAYER, Vector2i(0, 0))
	simulation.place_unit(
		BattleTestFactory.unit({"hp": 30, "atk": 20, "attack_speed": 0.5}), ENEMY, Vector2i(3, 0)
	)
	watch_signals(simulation)
	var result := simulation.run_to_end()
	assert_eq(result.outcome, BattleResult.Outcome.PLAYER_WIN)
	assert_eq(result.survivors, [back] as Array[BattleUnit])
	assert_eq(result.destroyed, [front] as Array[BattleUnit])
	assert_signal_emit_count(simulation, "battle_ended", 1)


func test_lost_battle_destroys_all_player_cards_and_no_enemy_ones() -> void:
	var simulation := BattleSimulation.new()
	var a := simulation.place_unit(BattleTestFactory.unit({"hp": 1}), PLAYER, Vector2i(2, 0))
	var b := simulation.place_unit(BattleTestFactory.unit({"hp": 1}), PLAYER, Vector2i(2, 1))
	simulation.place_unit(BattleTestFactory.unit({"hp": 999}), ENEMY, Vector2i(3, 0))
	var result := simulation.run_to_end()
	assert_eq(result.outcome, BattleResult.Outcome.ENEMY_WIN)
	assert_eq(result.survivors.size(), 0)
	assert_eq(result.destroyed, [a, b] as Array[BattleUnit])


func test_sandbox_reset_restores_starting_state() -> void:
	var sandbox: BattleSandbox = add_child_autofree(SANDBOX.instantiate())
	sandbox.set_process(false)  # Czas płynie tylko wtedy, gdy każe test.
	var unit_count := sandbox.setup.player_units.size() + sandbox.setup.enemy_units.size()
	var finished := sandbox.simulation
	finished.run_to_end()
	assert_lt(sandbox.board.get_view_count(), unit_count, "pokonane znikają z planszy")

	sandbox.reset_battle()
	await wait_process_frames(1)
	assert_ne(sandbox.simulation, finished)
	assert_eq(sandbox.simulation.state, BattleSimulation.State.RUNNING)
	assert_null(sandbox.simulation.result)
	assert_eq(sandbox.board.get_child_count(), unit_count, "brak osieroconych widoków")
	for i in unit_count:
		var unit := sandbox.simulation.units[i]
		var player_count := sandbox.setup.player_units.size()
		var placement := (
			sandbox.setup.player_units[i]
			if i < player_count
			else sandbox.setup.enemy_units[i - player_count]
		)
		assert_eq(unit.move_from, placement.cell)
		assert_eq(unit.hp, unit.max_hp)
