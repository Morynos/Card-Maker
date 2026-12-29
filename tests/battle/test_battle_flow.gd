extends GutTest

const PLAYER := BattleUnit.Team.PLAYER
const ENEMY := BattleUnit.Team.ENEMY
const Outcome := BattleResult.Outcome


func _duel(player: Dictionary, enemy: Dictionary) -> BattleSimulation:
	var simulation := BattleSimulation.new()
	simulation.place_unit(BattleTestFactory.unit(player), PLAYER, Vector2i(2, 0))
	simulation.place_unit(BattleTestFactory.unit(enemy), ENEMY, Vector2i(3, 0))
	return simulation


func test_stronger_side_wins() -> void:
	assert_eq(_duel({"atk": 50}, {}).run_to_end().outcome, Outcome.PLAYER_WIN)
	assert_eq(_duel({}, {"atk": 50}).run_to_end().outcome, Outcome.ENEMY_WIN)


func test_mirror_duel_is_a_draw() -> void:
	var result := _duel({}, {}).run_to_end()
	assert_eq(result.outcome, Outcome.DRAW)
	assert_eq(result.survivors.size(), 0)
	assert_eq(result.destroyed.size(), 1)


func test_attack_speed_controls_attack_rate() -> void:
	for attack_speed: float in [0.7, 1.0, 1.3]:
		var simulation := _duel({"attack_speed": attack_speed}, {"atk": 0, "hp": 9999})
		simulation.start()
		for i in roundi(20.0 / BattleSimulation.TICK):
			simulation.tick()
		var attacks := (9999 - simulation.get_team(ENEMY)[0].hp) / 10
		# Pierwszy cios pada od razu, kolejne co 1 / attack_speed.
		assert_between(attacks, roundi(20.0 * attack_speed), roundi(20.0 * attack_speed) + 1)


func test_ability_fires_when_mana_is_full() -> void:
	var simulation := _duel({"mana": 20}, {"atk": 0, "hp": 9999, "attack_speed": 0.1})
	var log: Array[Array] = []
	simulation.unit_attacked.connect(
		func(attacker: BattleUnit, _t: BattleUnit, damage: int, is_ability: bool) -> void:
			if attacker.team == PLAYER:
				log.append([damage, is_ability])
	)
	simulation.start()
	while log.size() < 5:
		simulation.tick()
	# 5 many za przyjęty cios + 10 za atak: dwa zwykłe ataki, potem umiejętność.
	assert_eq(log, [[10, false], [10, false], [20, true], [10, false], [10, false]] as Array[Array])


func test_stalemate_ends_in_draw_after_time_limit() -> void:
	var result := _duel({"atk": 0}, {"atk": 0}).run_to_end()
	assert_eq(result.outcome, Outcome.DRAW)
	assert_almost_eq(result.duration, BattleSimulation.MAX_DURATION, 0.001)
	assert_eq(result.survivors.size(), 1)


func test_full_boards_always_resolve() -> void:
	seed(1234)
	var pool: Array[UnitDefinition] = []
	for file in ["clay_golem", "crossbow_automaton", "dire_wolf", "spitting_toad"]:
		pool.append(load("res://data/units/%s.tres" % file))
	var unresolved := 0
	var longest := 0.0
	for i in 100:
		var simulation := BattleSimulation.new(BattleTestFactory.default_synergies())
		for team: BattleUnit.Team in [PLAYER, ENEMY]:
			while simulation.get_team(team).size() < BattleSimulation.MAX_UNITS_PER_TEAM:
				var cell := Vector2i(randi_range(0, 2) + (3 if team == ENEMY else 0), randi_range(0, 3))
				simulation.place_unit(pool.pick_random(), team, cell)
		var result := simulation.run_to_end()
		longest = maxf(longest, result.duration)
		unresolved += int(result.duration >= BattleSimulation.MAX_DURATION - 0.01)
	gut.p("Najdłuższa walka: %.1f s" % longest)
	assert_eq(unresolved, 0)


func test_same_setup_gives_same_result() -> void:
	var setup: BattleSetup = load("res://data/battles/test_battle.tres")
	var first := BattleSimulation.from_setup(setup).run_to_end()
	var second := BattleSimulation.from_setup(setup).run_to_end()
	assert_eq(first.outcome, second.outcome)
	assert_eq(first.duration, second.duration)
	assert_eq(first.survivors.size(), second.survivors.size())
