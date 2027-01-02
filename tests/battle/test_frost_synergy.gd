extends GutTest
## Synergia Lodowych: DEF drużyny od 2 i 4 kart, a od 6 zamrożenie wrogów na pierwsze 5 sekund.

const PLAYER := BattleUnit.Team.PLAYER
const ENEMY := BattleUnit.Team.ENEMY
const CATALOG := preload("res://data/cards/all_cards.tres")
const FROST := preload("res://data/cards/frost.tres")
const SUCCUBI := preload("res://data/cards/succubi.tres")
const FROST_SUCCUBUS := preload("res://data/units/succubi/succubus_frost.tres")
const FREEZE_TICKS := 100

var simulation: BattleSimulation


func before_each() -> void:
	simulation = BattleSimulation.new(CATALOG.get_synergies())


## Wystawia [param count] różnych, nieszkodliwych Lodowych z DEF 10.
func _place_frost(count: int, overrides := {}, team := PLAYER) -> Array[BattleUnit]:
	var placed: Array[BattleUnit] = []
	for i in count:
		var races: Array[String] = ["Lodowy"]
		var properties := {"id": StringName("frost_%d" % i), "races": races, "atk": 0, "hp": 1000, "defense": 10}
		properties.merge(overrides, true)
		var column := 2 - i / 4 if team == PLAYER else 3 + i / 4
		placed.append(simulation.place_unit(BattleTestFactory.unit(properties), team, Vector2i(column, i % 4)))
	return placed


func _place_enemy(cell: Vector2i, overrides := {}) -> BattleUnit:
	var properties := {"id": &"target", "atk": 50, "hp": 1000, "defense": 20}
	properties.merge(overrides, true)
	return simulation.place_unit(BattleTestFactory.unit(properties), ENEMY, cell)


func _get_defenses(units: Array[BattleUnit]) -> Array:
	return units.map(func(u: BattleUnit) -> int: return u.defense)


func test_one_frost_card_changes_nothing() -> void:
	var team := _place_frost(1)
	_place_enemy(Vector2i(5, 0))
	simulation.start()
	assert_eq(_get_defenses(team), [10])


func test_two_frost_cards_give_the_whole_team_20_percent_defense() -> void:
	var team := _place_frost(2)
	var stranger := simulation.place_unit(BattleTestFactory.unit({"id": &"stranger", "defense": 20}), PLAYER, Vector2i(0, 3))
	var enemy := _place_enemy(Vector2i(5, 0))
	simulation.start()
	assert_eq(_get_defenses(team), [12, 12])
	assert_eq(stranger.defense, 24, "bonus dostaje cała drużyna, nie tylko Lodowi")
	assert_eq([enemy.defense, enemy.atk], [20, 50], "wrogowie bez zmian")
	assert_false(enemy.is_frozen())


func test_four_frost_cards_give_40_percent_and_not_60() -> void:
	var team := _place_frost(4)
	_place_enemy(Vector2i(5, 0))
	simulation.start()
	assert_eq(_get_defenses(team), [14, 14, 14, 14])
	var active: Array = simulation.active_synergies[PLAYER]
	assert_eq(active.map(func(s: ActiveSynergy) -> int: return s.definition.required_count), [4], "próg 4 zastępuje próg 2")


func test_three_and_five_cards_keep_the_lower_tier() -> void:
	for case: Array in [[3, 12], [5, 14]]:
		simulation = BattleSimulation.new(CATALOG.get_synergies())
		var team := _place_frost(case[0])
		var enemy := _place_enemy(Vector2i(5, 0))
		simulation.start()
		assert_eq(team[0].defense, case[1])
		assert_false(enemy.is_frozen())


func test_copies_of_one_card_count_once() -> void:
	var team := _place_frost(6, {"id": &"frost_same"})
	var enemy := _place_enemy(Vector2i(5, 0))
	simulation.start()
	assert_eq(team[0].defense, 10)
	assert_false(enemy.is_frozen())


func test_six_frost_cards_freeze_every_enemy_for_exactly_five_seconds() -> void:
	# Zasięg na całą planszę: drużyna stoi w miejscu i nie podchodzi do wrogów.
	var team := _place_frost(6, {"range": 9})
	# Jeden stoi przy drużynie i mógłby od razu bić, drugi musiałby podejść.
	var near := _place_enemy(Vector2i(3, 0))
	var far := _place_enemy(Vector2i(5, 3), {"id": &"walker", "atk": 1})
	var enemy_moves: Array[BattleUnit] = []
	var enemy_attacks: Array[BattleUnit] = []
	simulation.unit_moved.connect(func(u: BattleUnit) -> void:
		if u.team == ENEMY:
			enemy_moves.append(u)
	)
	simulation.unit_attacked.connect(func(u: BattleUnit, _t: BattleUnit, _d: int, _a: bool) -> void:
		if u.team == ENEMY:
			enemy_attacks.append(u)
	)
	watch_signals(simulation)
	simulation.start()
	assert_eq(_get_defenses(team), [14, 14, 14, 14, 14, 14], "zamrożenie dochodzi do +40% DEF")
	for enemy: BattleUnit in [near, far]:
		assert_eq(enemy.freeze_time_left, 5.0)
	for unit in team:
		assert_false(unit.is_frozen(), "własna drużyna walczy od razu")

	var cooldown := near.attack_cooldown
	for i in FREEZE_TICKS - 1:
		simulation.tick()
	assert_almost_eq(simulation.elapsed, 4.95, 0.001)
	assert_true(near.is_frozen() and far.is_frozen(), "w 4,95 s lód jeszcze trzyma")
	assert_signal_not_emitted(simulation, "unit_thawed")
	simulation.tick()
	assert_almost_eq(simulation.elapsed, 5.0, 0.001)
	assert_false(near.is_frozen() or far.is_frozen())
	assert_signal_emit_count(simulation, "unit_thawed", 2)
	assert_eq([enemy_moves, enemy_attacks], [[], []], "przez 5 s żaden wróg nie ruszył się ani nie uderzył")
	assert_eq(near.attack_cooldown, cooldown, "ładowanie ciosu też stało")
	assert_eq([near.cell, far.cell], [Vector2i(3, 0), Vector2i(5, 3)])

	simulation.tick()
	assert_eq(enemy_attacks, [near] as Array[BattleUnit], "odmrożony bije od następnego kroku")
	assert_eq(enemy_moves, [far] as Array[BattleUnit], "a dalszy rusza")
	assert_ne(far.cell, Vector2i(5, 3))
	for i in 200:
		simulation.tick()
	assert_signal_emit_count(simulation, "unit_thawed", 2, "zamrożenie działa raz na walkę")


func test_frozen_enemies_can_be_hurt_and_killed() -> void:
	_place_frost(6, {"atk": 60})
	var weak := _place_enemy(Vector2i(3, 0), {"hp": 30})
	var tough := _place_enemy(Vector2i(3, 1), {"id": &"tough"})
	watch_signals(simulation)
	simulation.start()
	for i in FREEZE_TICKS:
		simulation.tick()
	assert_false(weak.is_alive())
	assert_lt(tough.hp, tough.max_hp)
	assert_signal_emit_count(simulation, "unit_thawed", 1, "pokonany już nie odmarza")


func test_enemy_team_of_frost_freezes_the_player() -> void:
	_place_frost(6, {}, ENEMY)
	var mine := simulation.place_unit(BattleTestFactory.unit(), PLAYER, Vector2i(0, 0))
	simulation.start()
	assert_eq(mine.freeze_time_left, 5.0)


func test_frost_succubus_counts_as_succubus_and_as_frost() -> void:
	for collection: CardCollection in [SUCCUBI, FROST]:
		var races: Array[String] = []
		races.append("Sukub" if collection == SUCCUBI else "Lodowy")
		var mate := BattleTestFactory.unit({"id": &"mate", "races": races})
		var units: Array[BattleUnit] = [
			BattleUnit.new(0, FROST_SUCCUBUS, PLAYER, Vector2i.ZERO), BattleUnit.new(1, mate, PLAYER, Vector2i.ONE),
		]
		assert_eq(SynergySystem.count_members(units, collection.synergies[0]), 2, collection.title)


func test_five_frost_cards_and_the_frost_succubus_complete_the_set() -> void:
	var cards := CATALOG.get_members(FROST)
	assert_eq(cards.size(), 6)
	for i in cards.size():
		simulation.place_unit(cards[i], PLAYER, Vector2i(2 - i / 4, i % 4))
	var enemy := _place_enemy(Vector2i(5, 0))
	simulation.start()
	assert_true(enemy.is_frozen())
	for unit in simulation.get_team(PLAYER):
		assert_eq(unit.defense, roundi(unit.definition.defense * 1.4), unit.definition.display_name)


func test_every_match_uses_frost_synergies() -> void:
	for path in ["res://data/match/default_match.tres", "res://data/match/test_duel.tres"]:
		var synergies: Array[SynergyDefinition] = load(path).synergies
		for synergy in FROST.synergies:
			assert_true(synergies.has(synergy), synergy.display_name)
