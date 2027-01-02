class_name BattleBoardView
extends Node2D
## Rysuje siatkę i odgrywa na niej walkę: wyjście modeli z kart, ruch, ciosy i przejęcia.
## Tylko odczytuje stan symulacji. Jednostki sortują się po Y, a pasków i efektów pilnuje z_index.

const CELL_SIZE := 130.0
## Stopy modelu względem środka pola; niżej zostaje miejsce na pasek HP.
const FOOT_OFFSET := Vector2(0.0, 32.0)
## Odstęp między kolejnymi kartami w fali; fala idzie po obu stronach naraz.
const REVEAL_STEP := 0.08
## Chwila, w której widać komplet kart na polach.
const REVEAL_HOLD := 0.12
const FLOOR_COLORS: Dictionary[BattleUnit.Team, Array] = {
	BattleUnit.Team.PLAYER: [Color("29394a"), Color("304357")],
	BattleUnit.Team.ENEMY: [Color("46303a"), Color("523843")],
}
const PIXEL := 3.0

var _views: Dictionary[int, UnitView] = {}


func _init() -> void:
	y_sort_enabled = true
	# Ruch między krokami symulacji wygładza `refresh` w każdej klatce, a nie krok fizyki.
	physics_interpolation_mode = PHYSICS_INTERPOLATION_MODE_OFF


func clear() -> void:
	# Razem z jednostkami znikają karty, pociski i napisy w locie.
	for child in get_children():
		remove_child(child)
		child.queue_free()
	_views.clear()


func bind(simulation: BattleSimulation) -> void:
	clear()
	for unit in simulation.units:
		_add_view(unit)
	simulation.unit_attacked.connect(_on_unit_attacked)
	simulation.unit_splashed.connect(_on_unit_splashed)
	simulation.units_fused.connect(_on_units_fused.bind(simulation))
	simulation.unit_died.connect(func(unit: BattleUnit) -> void: _views[unit.id].die())
	simulation.unit_captured.connect(_on_unit_captured)
	simulation.unit_thawed.connect(func(unit: BattleUnit) -> void: _views[unit.id].thaw())
	for team: BattleUnit.Team in BattleUnit.Team.values():
		_show_debuffs(simulation, team)
	refresh(0.0)


## Kładzie na polach karty zamiast modeli i ożywia je falą. Zwraca czas trwania w sekundach.
func play_reveal() -> float:
	var last_delay := 0.0
	for team: BattleUnit.Team in BattleUnit.Team.values():
		var wave := _views.values().filter(func(v: UnitView) -> bool: return v.unit.team == team)
		# Od krawędzi planszy do środka.
		wave.sort_custom(func(a: UnitView, b: UnitView) -> bool:
			var a_depth := a.unit.cell.x if team == BattleUnit.Team.PLAYER else -a.unit.cell.x
			var b_depth := b.unit.cell.x if team == BattleUnit.Team.PLAYER else -b.unit.cell.x
			return a.unit.cell.y < b.unit.cell.y if a_depth == b_depth else a_depth < b_depth
		)
		for i in wave.size():
			var view: UnitView = wave[i]
			view.wait_for_pop_in()
			var card := CardReveal.new()
			card.setup(view)
			card.position = get_cell_center(view.unit.cell)
			add_child(card)
			var delay := REVEAL_HOLD + REVEAL_STEP * i
			card.play(delay)
			last_delay = maxf(last_delay, delay)
	return last_delay + CardReveal.DURATION


## Pilnuje, żeby walka zaczęła się z kompletem modeli, nawet gdy animacja nie nadążyła,
## i zamraża tych, których na starcie zatrzymuje synergia przeciwnika.
func finish_reveal() -> void:
	for child in get_children():
		if child is CardReveal:
			child.queue_free()
	for view: UnitView in _views.values():
		view.finish_pop_in()
		if view.unit.is_frozen():
			view.freeze()


## [param lead] – czas od ostatniego kroku symulacji, wygładza ruch między krokami.
func refresh(lead: float) -> void:
	for view: UnitView in _views.values():
		# Pokonany zastyga tam, gdzie padł, i czeka na ostatni cios.
		if view.is_dying:
			view.set_walking(false)
			continue
		var unit := view.unit
		var time_left := maxf(unit.move_time_left - lead, 0.0)
		var progress := 1.0 - time_left / BattleSimulation.MOVE_DURATION
		view.position = FOOT_OFFSET + get_cell_center(unit.move_from).lerp(get_cell_center(unit.cell), progress)
		view.set_walking(time_left > 0.0)
	for view: UnitView in _views.values():
		if view.is_frozen() or view.model.is_attacking():
			continue
		var enemy := _find_nearest_enemy(view)
		if enemy:
			view.look_at_point(enemy.position)


## Jednostki, które jeszcze walczą; bez tych, które właśnie znikają.
func get_view_count() -> int:
	return _views.values().filter(func(v: UnitView) -> bool: return not v.is_dying).size()


func get_view(unit: BattleUnit) -> UnitView:
	return _views.get(unit.id)


static func get_cell_center(cell: Vector2i) -> Vector2:
	return (Vector2(cell) + Vector2.ONE * 0.5) * CELL_SIZE


func _draw() -> void:
	for x in BattleGrid.COLUMNS:
		for y in BattleGrid.ROWS:
			var team := BattleUnit.Team.PLAYER if x < BattleGrid.PLAYER_COLUMNS else BattleUnit.Team.ENEMY
			var color: Color = FLOOR_COLORS[team][(x + y) % 2]
			var tile := Rect2(Vector2(x, y) * CELL_SIZE, Vector2.ONE * CELL_SIZE).grow(-1.0)
			draw_rect(tile, color.darkened(0.45))
			draw_rect(tile.grow_individual(-PIXEL, -PIXEL, -PIXEL, -PIXEL * 2.0), color.lightened(0.12))
			draw_rect(tile.grow_individual(-PIXEL * 2.0, -PIXEL * 2.0, -PIXEL, -PIXEL * 2.0), color)


func _find_nearest_enemy(view: UnitView) -> UnitView:
	var nearest: UnitView = null
	for other: UnitView in _views.values():
		if other.shown_team == view.shown_team or other.is_dying:
			continue
		if nearest == null or view.position.distance_squared_to(other.position) < view.position.distance_squared_to(nearest.position):
			nearest = other
	return nearest


func _add_view(unit: BattleUnit) -> UnitView:
	var view := UnitView.new()
	view.setup(unit)
	view.died.connect(func() -> void: _views.erase(unit.id))
	add_child(view)
	_views[unit.id] = view
	return view


## Ikonki osłabień, które na drużynę [param team] nakładają synergie jej przeciwnika.
func _show_debuffs(simulation: BattleSimulation, team: BattleUnit.Team) -> void:
	var rival := BattleUnit.Team.ENEMY if team == BattleUnit.Team.PLAYER else BattleUnit.Team.PLAYER
	var active: Array[ActiveSynergy] = []
	active.assign(simulation.active_synergies.get(rival, []))
	for unit in simulation.get_team(team):
		_views[unit.id].status.debuffs = SynergySystem.get_enemy_debuffs(active)


func _on_unit_attacked(attacker: BattleUnit, target: BattleUnit, damage: int, is_ability: bool) -> void:
	var color := BattleStrike.get_color(attacker.definition)
	_strike(attacker, target, func(view: UnitView, direction: Vector2) -> void:
		view.take_hit(damage, is_ability, direction, color)
	)


## Odprysk leci razem z głównym ciosem, więc atakujący nie zamachuje się drugi raz.
func _on_unit_splashed(attacker: BattleUnit, target: BattleUnit, damage: int) -> void:
	var color := BattleStrike.get_color(attacker.definition)
	_launch(attacker, target, func(view: UnitView, direction: Vector2) -> void:
		view.take_hit(damage, false, direction, color)
	)


func _on_units_fused(members: Array[BattleUnit], fused: BattleUnit, simulation: BattleSimulation) -> void:
	var absorbed: Array[UnitView] = []
	for member in members:
		absorbed.append(_views[member.id])
		_views.erase(member.id)
	var view := _add_view(fused)
	view.wait_for_pop_in()
	_show_debuffs(simulation, fused.team)
	refresh(0.0)
	var vortex := FusionVortex.new()
	vortex.position = view.get_chest()
	add_child(vortex)
	vortex.play(absorbed, view)


func _on_unit_captured(unit: BattleUnit, captor: BattleUnit) -> void:
	_strike(captor, unit, func(view: UnitView, _direction: Vector2) -> void: view.charm(captor.team))


func _strike(attacker: BattleUnit, target: BattleUnit, on_landed: Callable) -> void:
	if _launch(attacker, target, on_landed):
		_views[attacker.id].attack(_views[target.id])


func _launch(attacker: BattleUnit, target: BattleUnit, on_landed: Callable) -> bool:
	# Kilka ciosów w tym samym kroku może trafić jednostkę, która zdążyła już zniknąć.
	if not _views.has(attacker.id) or not _views.has(target.id):
		return false
	var source := _views[attacker.id]
	var view := _views[target.id]
	view.expect_hit()
	var strike := BattleStrike.new()
	add_child(strike)
	strike.launch(source, view, on_landed)
	return true
