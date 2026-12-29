extends GutTest

const PLAYER := BattleUnit.Team.PLAYER
const ENEMY := BattleUnit.Team.ENEMY

var simulation: BattleSimulation


func before_each() -> void:
	simulation = BattleSimulation.new(BattleTestFactory.default_synergies())


func _place(race: StringName, trait_id: StringName, team: BattleUnit.Team, row: int) -> BattleUnit:
	var definition := BattleTestFactory.unit({"race": race, "trait_id": trait_id, "atk": 20})
	return simulation.place_unit(definition, team, Vector2i(0 if team == PLAYER else 5, row))


func test_two_of_same_race_gain_hp_only() -> void:
	var a := _place(&"beast", &"hunter", PLAYER, 0)
	var b := _place(&"beast", &"guardian", PLAYER, 1)
	_place(&"construct", &"mage", ENEMY, 0)
	simulation.start()
	for unit: BattleUnit in [a, b]:
		assert_eq(unit.max_hp, 125)
		assert_eq(unit.hp, 125)
		assert_eq(unit.atk, 20)


func test_two_of_same_trait_gain_atk_only() -> void:
	var a := _place(&"beast", &"hunter", PLAYER, 0)
	var b := _place(&"construct", &"hunter", PLAYER, 1)
	_place(&"construct", &"mage", ENEMY, 0)
	simulation.start()
	for unit: BattleUnit in [a, b]:
		assert_eq(unit.max_hp, 100)
		assert_eq(unit.atk, 25)


func test_only_group_members_get_the_bonus() -> void:
	_place(&"beast", &"hunter", PLAYER, 0)
	_place(&"beast", &"guardian", PLAYER, 1)
	var outsider := _place(&"construct", &"mage", PLAYER, 2)
	_place(&"construct", &"mage", ENEMY, 0)
	simulation.start()
	assert_eq(outsider.max_hp, 100)
	assert_eq(outsider.atk, 20)


func test_teams_are_counted_separately() -> void:
	var ally := _place(&"beast", &"hunter", PLAYER, 0)
	var enemy := _place(&"beast", &"hunter", ENEMY, 0)
	simulation.start()
	assert_eq(ally.max_hp, 100)
	assert_eq(enemy.atk, 20)
	assert_eq(simulation.active_synergies[PLAYER].size(), 0)


func test_bonuses_do_not_modify_definition() -> void:
	var a := _place(&"beast", &"hunter", PLAYER, 0)
	_place(&"beast", &"hunter", PLAYER, 1)
	_place(&"construct", &"mage", ENEMY, 0)
	simulation.start()
	assert_eq(a.max_hp, 125)
	assert_eq(a.definition.hp, 100)
	assert_eq(a.definition.atk, 20)
