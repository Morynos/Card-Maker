class_name BattleSimulation
extends RefCounted
## Deterministyczna symulacja walki o stałym kroku, niezależna od UI.
##
## Użycie: [method place_unit] → [method start] → [method tick] co [constant TICK]
## sekund, aż [member result] przestanie być null.

signal unit_moved(unit: BattleUnit)
signal unit_attacked(attacker: BattleUnit, target: BattleUnit, damage: int, is_ability: bool)
signal unit_died(unit: BattleUnit)
## Jednostka zmieniła stronę; [member BattleUnit.team] jest już nowe.
signal unit_captured(unit: BattleUnit, captor: BattleUnit)
## Minął czas zamrożenia; jednostka działa od następnego kroku.
signal unit_thawed(unit: BattleUnit)
signal battle_ended(result: BattleResult)

enum State { SETUP, RUNNING, FINISHED }

const TICK := 0.05
const MAX_UNITS_PER_TEAM := 6
const MOVE_DURATION := 0.4
const MANA_PER_ATTACK := 10
const MANA_PER_HIT_TAKEN := 5
## Umiejętność: następny atak zadaje zwielokrotnione obrażenia.
const ABILITY_DAMAGE_MULTIPLIER := 2
## Bezpiecznik na walki bez rozstrzygnięcia (np. jednostki z ATK 0) – remis.
const MAX_DURATION := 60.0
const TIME_EPSILON := 0.0001
## Po przycięciu gry walka nie nadrabia więcej niż tyle na klatkę.
const MAX_FRAME_DELTA := 0.25

var state: State = State.SETUP
var grid := BattleGrid.new()
## Wszystkie wystawione jednostki, także pokonane.
var units: Array[BattleUnit] = []
var active_synergies: Dictionary[BattleUnit.Team, Array] = {}
var elapsed: float = 0.0
var result: BattleResult

var _synergies: Array[SynergyDefinition] = []
var _accumulator: float = 0.0
## Drużyny, które mają jeszcze niewykorzystane przejęcie.
var _captures: Dictionary[BattleUnit.Team, bool] = {}


class Hit:
	var attacker: BattleUnit
	var target: BattleUnit
	var damage: int
	var is_ability: bool


func _init(synergies: Array[SynergyDefinition] = []) -> void:
	_synergies = synergies


static func from_setup(setup: BattleSetup) -> BattleSimulation:
	var simulation := BattleSimulation.new(setup.synergies)
	for placement in setup.player_units:
		simulation.place_unit(placement.definition, BattleUnit.Team.PLAYER, placement.cell)
	for placement in setup.enemy_units:
		simulation.place_unit(placement.definition, BattleUnit.Team.ENEMY, placement.cell)
	return simulation


## Zwraca null, gdy ustawienie jest niedozwolone (zła połowa, zajęte pole,
## limit jednostek albo walka już trwa).
func place_unit(
	definition: UnitDefinition, team: BattleUnit.Team, cell: Vector2i
) -> BattleUnit:
	if state != State.SETUP or not BattleGrid.is_deploy_cell(cell, team):
		return null
	if grid.is_occupied(cell) or get_team(team).size() >= MAX_UNITS_PER_TEAM:
		return null
	var unit := BattleUnit.new(units.size(), definition, team, cell)
	units.append(unit)
	grid.set_occupied(cell, true)
	return unit


func get_team(team: BattleUnit.Team) -> Array[BattleUnit]:
	return units.filter(func(u: BattleUnit) -> bool: return u.team == team)


func start() -> void:
	if state != State.SETUP:
		return
	for team: BattleUnit.Team in BattleUnit.Team.values():
		active_synergies[team] = SynergySystem.find_active(get_team(team), _synergies)
	for team: BattleUnit.Team in BattleUnit.Team.values():
		var rival := BattleUnit.Team.ENEMY if team == BattleUnit.Team.PLAYER else BattleUnit.Team.PLAYER
		SynergySystem.apply(get_team(team), active_synergies[team], active_synergies[rival])
		_captures[team] = SynergySystem.can_capture(active_synergies[team])
		var freeze_duration := SynergySystem.get_freeze_duration(active_synergies[rival])
		for unit in get_team(team):
			unit.freeze_time_left = freeze_duration
	state = State.RUNNING
	_check_end()


func tick() -> void:
	if state != State.RUNNING:
		return
	elapsed += TICK
	# Obrażenia wchodzą dopiero po decyzjach wszystkich jednostek, więc kolejność
	# na liście nie decyduje o tym, kto zdąży oddać cios.
	var hits: Array[Hit] = []
	for unit in units:
		if unit.is_alive():
			_act(unit, hits)
	for hit in hits:
		_apply_hit(hit)
	_check_end()


## Przesuwa walkę o [param delta] sekund czasu rzeczywistego. Zwraca czas od
## ostatniego kroku, potrzebny widokowi do wygładzenia ruchu.
func advance(delta: float) -> float:
	_accumulator += minf(delta, MAX_FRAME_DELTA)
	while _accumulator >= TICK:
		_accumulator -= TICK
		tick()
	return _accumulator


## Rozgrywa całą walkę natychmiast.
func run_to_end() -> BattleResult:
	start()
	while state == State.RUNNING:
		tick()
	return result


func _act(unit: BattleUnit, hits: Array[Hit]) -> void:
	if unit.is_frozen():
		unit.freeze_time_left -= TICK
		if unit.freeze_time_left <= TIME_EPSILON:
			unit.freeze_time_left = 0.0
			unit_thawed.emit(unit)
		return
	# Ujemna reszta (do jednego kroku) wyrównuje średnie tempo do attack_speed.
	unit.attack_cooldown = maxf(unit.attack_cooldown - TICK, -TICK)
	if unit.move_time_left > 0.0:
		unit.move_time_left -= TICK
		if unit.move_time_left > TIME_EPSILON:
			return
		unit.move_time_left = 0.0
	var enemies := _get_living_enemies(unit)
	var target := _find_target_in_range(unit, enemies)
	if target == null:
		_step_towards(unit, enemies)
	elif unit.attack_cooldown <= TIME_EPSILON:
		hits.append(_attack(unit, target))


func _get_living_enemies(unit: BattleUnit) -> Array[BattleUnit]:
	return units.filter(
		func(u: BattleUnit) -> bool: return u.team != unit.team and u.is_alive()
	)


## Najbliższy wróg w zasięgu; przy remisie ten z mniejszym HP.
func _find_target_in_range(unit: BattleUnit, enemies: Array[BattleUnit]) -> BattleUnit:
	var best: BattleUnit = null
	var best_distance := unit.definition.range
	for enemy in enemies:
		var enemy_distance := BattleGrid.distance(unit.cell, enemy.cell)
		if enemy_distance > unit.definition.range:
			continue
		if (
			best == null
			or enemy_distance < best_distance
			or (enemy_distance == best_distance and enemy.hp < best.hp)
		):
			best = enemy
			best_distance = enemy_distance
	return best


func _step_towards(unit: BattleUnit, enemies: Array[BattleUnit]) -> void:
	var target_cells: Array[Vector2i] = []
	for enemy in enemies:
		target_cells.append(enemy.cell)
	var path := grid.find_path_into_range(unit.cell, target_cells, unit.definition.range)
	if path.size() < 2:
		return  # Droga zablokowana – jednostka czeka.
	grid.set_occupied(unit.cell, false)
	grid.set_occupied(path[1], true)
	unit.move_from = unit.cell
	unit.cell = path[1]
	unit.move_time_left = MOVE_DURATION
	unit_moved.emit(unit)


func _attack(unit: BattleUnit, target: BattleUnit) -> Hit:
	var hit := Hit.new()
	hit.attacker = unit
	hit.target = target
	hit.damage = unit.atk
	hit.is_ability = unit.is_ability_ready()
	if hit.is_ability:
		hit.damage *= ABILITY_DAMAGE_MULTIPLIER
		unit.mana = 0
	else:
		unit.gain_mana(MANA_PER_ATTACK)
	unit.attack_cooldown += 1.0 / unit.definition.attack_speed
	return hit


func _apply_hit(hit: Hit) -> void:
	# Ktoś mógł zmienić stronę w tym samym kroku, zanim cios doszedł.
	if hit.attacker.team == hit.target.team:
		return
	var was_alive := hit.target.is_alive()
	if was_alive and _captures[hit.attacker.team]:
		_capture(hit)
		return
	var damage := maxi(hit.damage - hit.target.defense, mini(hit.damage, 1))
	hit.target.hp = maxi(hit.target.hp - damage, 0)
	unit_attacked.emit(hit.attacker, hit.target, damage, hit.is_ability)
	if hit.target.is_alive():
		hit.target.gain_mana(MANA_PER_HIT_TAKEN)
	elif was_alive:
		grid.set_occupied(hit.target.cell, false)
		unit_died.emit(hit.target)


## Cios zamiast ranić przeciąga cel na stronę atakującego. Statystyki i bonusy synergii
## jednostki zostają takie, jakie miała, a karta po walce nadal należy do właściciela.
func _capture(hit: Hit) -> void:
	_captures[hit.attacker.team] = false
	hit.target.team = hit.attacker.team
	unit_captured.emit(hit.target, hit.attacker)


func _check_end() -> void:
	var alive := func(u: BattleUnit) -> bool: return u.is_alive()
	var player_alive := get_team(BattleUnit.Team.PLAYER).any(alive)
	var enemy_alive := get_team(BattleUnit.Team.ENEMY).any(alive)
	if player_alive and enemy_alive and elapsed < MAX_DURATION - TIME_EPSILON:
		return
	result = BattleResult.new()
	result.duration = elapsed
	if player_alive == enemy_alive:
		result.outcome = BattleResult.Outcome.DRAW
	elif player_alive:
		result.outcome = BattleResult.Outcome.PLAYER_WIN
	else:
		result.outcome = BattleResult.Outcome.ENEMY_WIN
	for unit in units:
		if unit.owner_team != BattleUnit.Team.PLAYER:
			continue
		if unit.is_alive():
			result.survivors.append(unit)
		else:
			result.destroyed.append(unit)
	state = State.FINISHED
	battle_ended.emit(result)
