class_name BattleSimulation
extends RefCounted
## Deterministyczna symulacja walki o stałym kroku, niezależna od UI.
##
## Użycie: [method place_unit] → [method start] → [method tick] co [constant TICK]
## sekund, aż [member result] przestanie być null.

signal unit_moved(unit: BattleUnit)
signal unit_attacked(attacker: BattleUnit, target: BattleUnit, damage: int, is_ability: bool)
signal unit_died(unit: BattleUnit)
## Odprysk ciosu w jednostkę obok celu (patrz [member UnitDefinition.splash]).
signal unit_splashed(attacker: BattleUnit, target: BattleUnit, damage: int)
## [param members] zniknęli z planszy, a walczy za nich [param fused].
signal units_fused(members: Array[BattleUnit], fused: BattleUnit)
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
## Zasięg odprysków wokół celu, w polach.
const SPLASH_RANGE := 1
## Środek połowy gracza; u przeciwnika jest to pole lustrzane.
const FUSION_CELL := Vector2i(1, 2)
## Po przycięciu gry walka nie nadrabia więcej niż tyle na klatkę.
const MAX_FRAME_DELTA := 0.25

var state: State = State.SETUP
var grid := BattleGrid.new()
## Wszystkie walczące jednostki, także pokonane.
var units: Array[BattleUnit] = []
## Wystawione jednostki, które połączyły się w inną i same już nie walczą.
var fused_units: Array[BattleUnit] = []
var active_synergies: Dictionary[BattleUnit.Team, Array] = {}
var elapsed: float = 0.0
var result: BattleResult

var _synergies: Array[SynergyDefinition] = []
var _accumulator: float = 0.0
## Drużyny, które mają jeszcze niewykorzystane przejęcie.
var _captures: Dictionary[BattleUnit.Team, bool] = {}
## Fuzje, które czekają na pierwszy krok walki albo na [method fuse].
var _fusions: Dictionary[BattleUnit.Team, ActiveSynergy] = {}
var _next_id := 0


class Hit:
	var attacker: BattleUnit
	var target: BattleUnit
	var damage: int
	var is_ability: bool
	var is_splash := false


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
	return _add_unit(definition, team, cell)


func get_team(team: BattleUnit.Team) -> Array[BattleUnit]:
	return units.filter(func(u: BattleUnit) -> bool: return u.team == team)


## Karty wystawione przez [param team], bez jednostek powstałych z fuzji.
func get_fielded(team: BattleUnit.Team) -> Array[BattleUnit]:
	return (units + fused_units).filter(
		func(u: BattleUnit) -> bool: return u.owner_team == team and not u.is_fusion
	)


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
		var fusion := SynergySystem.find_fusion(active_synergies[team])
		if fusion:
			_fusions[team] = fusion
	state = State.RUNNING
	_check_end()


func has_pending_fusion() -> bool:
	return state == State.RUNNING and not _fusions.is_empty()


## Łączy grupy, które osiągnęły próg fuzji. Walka robi to sama w pierwszym kroku; widok woła
## to wcześniej, żeby odegrać fuzję przed startem.
func fuse() -> void:
	for team in _fusions:
		_fuse_team(team, _fusions[team])
	_fusions.clear()


func tick() -> void:
	if state != State.RUNNING:
		return
	fuse()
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
		var hit := _attack(unit, target)
		hits.append(hit)
		hits.append_array(_create_splash(hit, enemies))


func _add_unit(definition: UnitDefinition, team: BattleUnit.Team, cell: Vector2i) -> BattleUnit:
	var unit := BattleUnit.new(_next_id, definition, team, cell)
	_next_id += 1
	units.append(unit)
	grid.set_occupied(cell, true)
	return unit


func _fuse_team(team: BattleUnit.Team, synergy: ActiveSynergy) -> void:
	var members := get_team(team).filter(
		func(u: BattleUnit) -> bool: return synergy.key in synergy.definition.get_keys(u.definition)
	)
	for member in members:
		grid.set_occupied(member.cell, false)
		units.erase(member)
	fused_units.append_array(members)
	var fused := _add_unit(synergy.definition.fusion_unit, team, _find_fusion_cell(team))
	fused.absorb(members, synergy.definition.bonus)
	units_fused.emit(members, fused)


## Wolne pole połowy [param team] najbliżej jej środka.
func _find_fusion_cell(team: BattleUnit.Team) -> Vector2i:
	var center := FUSION_CELL
	if team == BattleUnit.Team.ENEMY:
		center.x = BattleGrid.COLUMNS - 1 - center.x
	var best := center
	var best_distance := BattleGrid.COLUMNS + BattleGrid.ROWS
	for x in BattleGrid.COLUMNS:
		for y in BattleGrid.ROWS:
			var cell := Vector2i(x, y)
			var cell_distance := BattleGrid.distance(cell, center)
			if BattleGrid.is_deploy_cell(cell, team) and not grid.is_occupied(cell) and cell_distance < best_distance:
				best = cell
				best_distance = cell_distance
	return best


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


func _create_splash(hit: Hit, enemies: Array[BattleUnit]) -> Array[Hit]:
	var splash: Array[Hit] = []
	var ratio := hit.attacker.definition.splash
	if ratio <= 0.0:
		return splash
	for enemy in enemies:
		if enemy == hit.target or BattleGrid.distance(enemy.cell, hit.target.cell) > SPLASH_RANGE:
			continue
		var extra := Hit.new()
		extra.attacker = hit.attacker
		extra.target = enemy
		extra.damage = roundi(hit.damage * ratio)
		extra.is_splash = true
		splash.append(extra)
	return splash


func _apply_hit(hit: Hit) -> void:
	# Ktoś mógł zmienić stronę w tym samym kroku, zanim cios doszedł.
	if hit.attacker.team == hit.target.team:
		return
	var was_alive := hit.target.is_alive()
	if was_alive and not hit.is_splash and _captures[hit.attacker.team]:
		_capture(hit)
		return
	var damage := maxi(hit.damage - hit.target.defense, mini(hit.damage, 1))
	hit.target.hp = maxi(hit.target.hp - damage, 0)
	if hit.is_splash:
		unit_splashed.emit(hit.attacker, hit.target, damage)
	else:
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
	for unit in get_fielded(BattleUnit.Team.PLAYER):
		if unit.has_survived():
			result.survivors.append(unit)
		else:
			result.destroyed.append(unit)
	state = State.FINISHED
	battle_ended.emit(result)
