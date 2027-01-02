extends GutTest
## Synergia Sługusów: karty wielu klas, liczenie klasy i fuzja sześciu kart w Majordomusa.

const PLAYER := BattleUnit.Team.PLAYER
const ENEMY := BattleUnit.Team.ENEMY
const Effect := SynergyDefinition.Effect
const CATALOG := preload("res://data/cards/all_cards.tres")
const SERVANTS := preload("res://data/cards/servants.tres")
const MAJORDOMUS := preload("res://data/units/servants/majordomus.tres")

var simulation: BattleSimulation


func before_each() -> void:
	simulation = BattleSimulation.new(CATALOG.get_synergies())


func _place_servants(count: int, team := PLAYER) -> Array[BattleUnit]:
	var placed: Array[BattleUnit] = []
	for i in count:
		var column := 2 - i / 4 if team == PLAYER else 3 + i / 4
		placed.append(simulation.place_unit(SERVANTS.cards[i], team, Vector2i(column, i % 4)))
	return placed


func _place_enemy(cell: Vector2i, overrides := {}) -> BattleUnit:
	var properties := {"id": StringName("target_%s" % cell), "atk": 0, "hp": 5000}
	properties.merge(overrides, true)
	return simulation.place_unit(BattleTestFactory.unit(properties), ENEMY, cell)


func _make_unit(classes: Array[String], id: StringName) -> BattleUnit:
	return BattleUnit.new(0, BattleTestFactory.unit({"id": id, "unit_classes": classes}), PLAYER, Vector2i.ZERO)


func _sum(units: Array[BattleUnit], stat: StringName) -> int:
	return units.reduce(func(total: int, u: BattleUnit) -> int: return total + u.get(stat), 0)


func _get_tiers(active: Array) -> Array:
	return active.map(func(s: ActiveSynergy) -> int: return s.definition.required_count)


func test_card_with_many_classes_has_them_all() -> void:
	var definition := BattleTestFactory.unit({"unit_classes": ["Sługus", "Mag"] as Array[String]})
	assert_eq(definition.get_unit_classes(), [&"Sługus", &"Mag"] as Array[StringName])


func test_old_single_class_field_still_works() -> void:
	assert_eq(BattleTestFactory.unit({"unit_class": "Fighter"}).get_unit_classes(), [&"Fighter"] as Array[StringName])
	assert_true(BattleTestFactory.unit().get_unit_classes().is_empty())
	for card in CATALOG.get_cards():
		if not SERVANTS.cards.has(card):
			assert_eq(card.get_unit_classes(), [StringName(card.unit_class)] as Array[StringName], card.display_name)
			assert_ne(card.unit_class, "", card.display_name)


func test_class_counts_different_cards_on_any_position_of_the_list() -> void:
	var synergy := SERVANTS.synergies[0]
	var units: Array[BattleUnit] = [
		_make_unit(["Sługus"], &"a"), _make_unit(["Mag", "Sługus"], &"b"), _make_unit(["Mag"], &"c"), _make_unit(["Sługus", "Mag"], &"a"),
	]
	assert_eq(SynergySystem.count_members(units, synergy), 2, "kopia i obca klasa się nie liczą")
	assert_eq(_get_tiers(SynergySystem.find_active(units, SERVANTS.synergies)), [2])


func test_all_reached_tiers_work_together() -> void:
	for case: Array in [[1, []], [2, [2]], [3, [2]], [4, [2, 4]], [5, [2, 4]], [6, [2, 4, 6]]]:
		simulation = BattleSimulation.new(CATALOG.get_synergies())
		_place_servants(case[0])
		_place_enemy(Vector2i(5, 0))
		simulation.start()
		assert_eq(_get_tiers(simulation.active_synergies[PLAYER]), case[1], "%d kart" % case[0])
		assert_eq(simulation.has_pending_fusion(), case[0] == 6)


func test_six_servants_merge_into_majordomus() -> void:
	var members := _place_servants(6)
	_place_enemy(Vector2i(5, 0))
	var hp := _sum(members, &"hp")
	var atk := _sum(members, &"atk")
	var best_defense: int = members.map(func(u: BattleUnit) -> int: return u.defense).max()
	watch_signals(simulation)
	simulation.start()
	assert_eq(simulation.get_team(PLAYER).size(), 6, "przed fuzją widać jeszcze szóstkę")
	simulation.fuse()
	var team := simulation.get_team(PLAYER)
	assert_signal_emit_count(simulation, "units_fused", 1)
	assert_eq(team.size(), 1)
	var fused := team[0]
	assert_eq(fused.definition, MAJORDOMUS)
	assert_true(fused.is_fusion)
	assert_eq([fused.hp, fused.max_hp, fused.atk], [roundi(hp * 1.15), roundi(hp * 1.15), roundi(atk * 1.15)])
	assert_eq(fused.defense, roundi(best_defense * 1.15))
	assert_gt(fused.defense, best_defense, "najwyższy DEF z drużyny, jeszcze podbity")
	assert_eq(fused.cell, BattleSimulation.FUSION_CELL)
	for member in members:
		assert_true(member.cell == fused.cell or not simulation.grid.is_occupied(member.cell), "pola szóstki są wolne")
	assert_eq(simulation.get_fielded(PLAYER).size(), 6, "karty dalej należą do drużyny")
	assert_false(simulation.has_pending_fusion())


func test_fusion_happens_by_itself_without_the_view() -> void:
	_place_servants(6)
	_place_enemy(Vector2i(5, 0))
	simulation.start()
	simulation.tick()
	assert_eq(simulation.get_team(PLAYER).size(), 1)
	assert_eq(simulation.get_team(ENEMY).size(), 1)


func test_five_servants_and_copies_do_not_merge() -> void:
	_place_servants(5)
	simulation.place_unit(SERVANTS.cards[0], PLAYER, Vector2i(0, 0))
	_place_enemy(Vector2i(5, 0))
	simulation.start()
	simulation.tick()
	assert_eq(simulation.get_team(PLAYER).size(), 6)


func test_enemy_can_merge_on_its_own_half() -> void:
	_place_servants(6, ENEMY)
	simulation.place_unit(BattleTestFactory.unit(), PLAYER, Vector2i(0, 0))
	simulation.start()
	simulation.fuse()
	var fused := simulation.get_team(ENEMY)[0]
	assert_eq(fused.definition, MAJORDOMUS)
	assert_true(BattleGrid.is_deploy_cell(fused.cell, ENEMY))


func test_frozen_servants_make_a_frozen_majordomus() -> void:
	_place_servants(6)
	for i in 6:
		var races: Array[String] = ["Lodowy"]
		_place_enemy(Vector2i(3 + i / 4, i % 4), {"id": StringName("frost_%d" % i), "races": races})
	simulation.start()
	simulation.fuse()
	assert_eq(simulation.get_team(PLAYER)[0].freeze_time_left, 5.0)


func test_black_hands_also_hit_neighbours_of_the_target() -> void:
	_place_servants(6)
	var target := _place_enemy(Vector2i(3, 2))
	var neighbour := _place_enemy(Vector2i(3, 1))
	var distant := _place_enemy(Vector2i(5, 0))
	var splashed: Array[BattleUnit] = []
	var damages: Array[int] = []
	simulation.unit_splashed.connect(func(_a: BattleUnit, t: BattleUnit, damage: int) -> void:
		splashed.append(t)
		damages.append(damage)
	)
	simulation.start()
	while splashed.is_empty() and simulation.elapsed < 5.0:
		simulation.tick()
	var fused := simulation.get_team(PLAYER)[0]
	assert_eq(splashed.size(), 1)
	assert_true(splashed[0] in [target, neighbour])
	assert_eq(damages[0], roundi(fused.atk * MAJORDOMUS.splash))
	assert_eq(distant.hp, distant.max_hp)


func test_members_share_the_fate_of_majordomus() -> void:
	for enemy_atk: int in [0, 5000]:
		simulation = BattleSimulation.new(CATALOG.get_synergies())
		var members := _place_servants(6)
		_place_enemy(Vector2i(3, 2), {"atk": enemy_atk, "hp": 1 if enemy_atk == 0 else 50000, "attack_speed": 2.0})
		var result := simulation.run_to_end()
		var has_won := enemy_atk == 0
		assert_eq(result.outcome, BattleResult.Outcome.PLAYER_WIN if has_won else BattleResult.Outcome.ENEMY_WIN)
		for member in members:
			assert_eq(member.has_survived(), has_won, member.definition.display_name)
		assert_eq(result.survivors.size(), 6 if has_won else 0)


func test_every_match_uses_the_fusion() -> void:
	for path in ["res://data/match/default_match.tres", "res://data/match/test_duel.tres"]:
		var synergies: Array[SynergyDefinition] = load(path).synergies
		assert_true(synergies.any(func(s: SynergyDefinition) -> bool: return s.effect == Effect.FUSE), path)
