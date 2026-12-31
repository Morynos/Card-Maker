extends GutTest
## Synergia Sukubów: progi 2/4/6 liczone po różnych kartach rasy.

const PLAYER := BattleUnit.Team.PLAYER
const ENEMY := BattleUnit.Team.ENEMY
const COLLECTION := preload("res://data/cards/succubi.tres")

var simulation: BattleSimulation


func before_each() -> void:
	var synergies := BattleTestFactory.default_synergies()
	synergies.append_array(COLLECTION.synergies)
	simulation = BattleSimulation.new(synergies)


## Wystawia [param count] różnych Sukubów; domyślnie nieszkodliwych, żeby walkę prowadził test.
func _place_succubi(count: int, team := PLAYER, overrides := {}) -> Array[BattleUnit]:
	var placed: Array[BattleUnit] = []
	for i in count:
		var races: Array[String] = ["Sukub"]
		var properties := {"id": StringName("succubus_%d" % i), "races": races, "atk": 0, "hp": 1000}
		properties.merge(overrides, true)
		var column := 2 - i / 4 if team == PLAYER else 3 + i / 4
		placed.append(simulation.place_unit(BattleTestFactory.unit(properties), team, Vector2i(column, i % 4)))
	return placed


func _place_enemy(cell: Vector2i, overrides := {}) -> BattleUnit:
	var properties := {"race": &"beast", "trait_id": &"hunter", "atk": 50, "defense": 20}
	properties.merge(overrides, true)
	return simulation.place_unit(BattleTestFactory.unit(properties), ENEMY, cell)


func test_one_succubus_changes_nothing() -> void:
	_place_succubi(1)
	var enemy := _place_enemy(Vector2i(5, 0))
	simulation.start()
	assert_eq([enemy.defense, enemy.atk], [20, 50])


func test_two_succubi_weaken_enemy_defense_only() -> void:
	var succubi := _place_succubi(2, PLAYER, {"atk": 30, "defense": 10})
	var enemy := _place_enemy(Vector2i(5, 0))
	simulation.start()
	assert_eq(enemy.defense, 16, "-20% DEF")
	assert_eq(enemy.atk, 50, "ATK bez zmian")
	assert_eq(enemy.max_hp, 100)
	for unit in succubi:
		assert_eq([unit.defense, unit.atk, unit.max_hp], [10, 30, 1000], "własna drużyna bez zmian")


func test_four_succubi_weaken_enemy_defense_and_attack() -> void:
	_place_succubi(4)
	var enemies: Array[BattleUnit] = [
		_place_enemy(Vector2i(5, 0)), _place_enemy(Vector2i(5, 1), {"race": &"plant", "trait_id": &"mage"}),
	]
	simulation.start()
	for enemy in enemies:
		assert_eq(enemy.defense, 16, "-20% DEF")
		assert_eq(enemy.atk, 40, "-20% ATK")


func test_copies_of_one_card_count_once() -> void:
	_place_succubi(3, PLAYER, {"id": &"succubus_same"})
	var enemy := _place_enemy(Vector2i(5, 0))
	simulation.start()
	assert_eq(enemy.defense, 20)
	assert_eq(simulation.active_synergies[PLAYER].size(), 0)


func test_second_race_still_counts_as_succubus() -> void:
	var races: Array[String] = ["Sukub", "Lodowy"]
	_place_succubi(2, PLAYER, {"races": races})
	var enemy := _place_enemy(Vector2i(5, 0))
	simulation.start()
	assert_eq(enemy.defense, 16)


func test_debuff_adds_up_with_the_enemys_own_bonus() -> void:
	_place_succubi(4)
	var enemy := _place_enemy(Vector2i(5, 0), {"atk": 100})
	_place_enemy(Vector2i(5, 1))
	simulation.start()
	assert_eq(enemy.max_hp, 125, "więź rasy wroga działa dalej")
	assert_eq(enemy.atk, 105, "+25% z więzi cechy i -20% od Sukubów")


func test_five_succubi_do_not_capture() -> void:
	_place_succubi(5, PLAYER, {"atk": 10})
	_place_enemy(Vector2i(3, 0), {"hp": 1000})
	watch_signals(simulation)
	simulation.start()
	for i in 40:
		simulation.tick()
	assert_signal_not_emitted(simulation, "unit_captured")


func test_six_succubi_capture_the_first_attacked_enemy_with_its_bonuses() -> void:
	_place_succubi(6, PLAYER, {"atk": 10})
	# Dwóch w pierwszej linii z więzią rasy i cechy; trzeci stoi daleko.
	var first := _place_enemy(Vector2i(3, 0), {"atk": 100, "hp": 400})
	var second := _place_enemy(Vector2i(3, 1), {"atk": 100, "hp": 400})
	var third := _place_enemy(Vector2i(5, 3), {"race": &"plant", "trait_id": &"mage", "hp": 9000})
	watch_signals(simulation)
	simulation.start()
	var before := [first.max_hp, first.atk, first.defense]
	assert_eq(before, [500, 105, 16], "więź rasy, więź cechy i osłabienie od Sukubów")
	simulation.tick()

	assert_signal_emit_count(simulation, "unit_captured", 1)
	assert_eq(first.team, PLAYER, "pierwszy zaatakowany zmienia stronę")
	assert_eq(first.owner_team, ENEMY)
	assert_eq([first.max_hp, first.atk, first.defense], before, "bonusy synergii bez zmian")
	assert_eq(first.hp, 500, "cios, który przejmuje, nie rani")
	assert_eq(second.team, ENEMY)
	assert_eq(second.atk, 105, "dawna drużyna też zachowuje bonusy")

	for i in roundi(6.0 / BattleSimulation.TICK):
		simulation.tick()
	assert_signal_emit_count(simulation, "unit_captured", 1)
	assert_eq(third.team, ENEMY, "przejęcie działa raz na walkę")
	assert_lt(second.hp, second.max_hp)
	assert_false(second.is_alive() and second.hp > 400, "przejęty bije dawnych sojuszników")
	assert_eq(first.team, PLAYER)


func test_capturing_the_last_enemy_wins_without_taking_its_card() -> void:
	var succubi := _place_succubi(6, PLAYER, {"atk": 10})
	_place_enemy(Vector2i(3, 0))
	var result := simulation.run_to_end()
	assert_eq(result.outcome, BattleResult.Outcome.PLAYER_WIN)
	assert_eq(result.survivors, succubi, "przejęta karta nie trafia do gracza")


func test_captured_player_card_returns_to_its_owner() -> void:
	_place_succubi(6, ENEMY, {"atk": 10})
	var mine := simulation.place_unit(BattleTestFactory.unit(), PLAYER, Vector2i(2, 0))
	var result := simulation.run_to_end()
	assert_eq(result.outcome, BattleResult.Outcome.ENEMY_WIN)
	assert_eq(result.survivors, [mine] as Array[BattleUnit])


func test_defense_reduces_damage_but_never_to_zero() -> void:
	for case: Array in [[10, 4, 6], [10, 10, 1], [10, 50, 1], [10, 0, 10], [0, 5, 0]]:
		var duel := BattleSimulation.new()
		duel.place_unit(BattleTestFactory.unit({"atk": case[0]}), PLAYER, Vector2i(2, 0))
		var target := duel.place_unit(BattleTestFactory.unit({"atk": 0, "defense": case[1]}), ENEMY, Vector2i(3, 0))
		duel.start()
		duel.tick()
		assert_eq(100 - target.hp, case[2], "ATK %d przeciw DEF %d" % [case[0], case[1]])


func test_default_match_uses_succubus_synergies() -> void:
	var config: MatchConfig = load("res://data/match/default_match.tres")
	for synergy in COLLECTION.synergies:
		assert_true(config.synergies.has(synergy), synergy.display_name)
