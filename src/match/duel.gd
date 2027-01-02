class_name Duel
extends RefCounted
## Mecz trzech rund niezależny od UI: dobór → wystawianie → walka → punkt, a po trzeciej
## rundzie wynik. Obie strony grają własnymi taliami po [constant DECK_SIZE] kart.

## Zmieniła się faza albo położenie którejś karty.
signal changed

enum Phase {
	IDLE,
	## Gracz ustawia karty.
	DEPLOY,
	BATTLE,
	## Runda rozliczona; czeka na [method next_round].
	ROUND_END,
	## Rozliczona ostatnia runda; znany jest wynik meczu.
	FINISHED,
}

const ROUNDS := 3
const DECK_SIZE := 30
const HAND_SIZE := 8
const MAX_DEPLOYED := BattleSimulation.MAX_UNITS_PER_TEAM

var phase: Phase = Phase.IDLE
## Numer bieżącej rundy, od 1.
var round_number := 0
var player: DuelSide
var enemy: DuelSide
## Wyniki zakończonych rund, po kolei.
var outcomes: Array[BattleResult.Outcome] = []
var simulation: BattleSimulation
## Łup za wygrany mecz; pusty po porażce, remisie i w meczu bez [PlayerState].
var reward: Dictionary[AlchemyItem, int] = {}

var _config: DuelConfig
var _rng: RandomNumberGenerator
var _owner: PlayerState


## Z [param owner] wygrana w meczu daje mu łup; jego talia z bazy nie bierze udziału.
func _init(config: DuelConfig, rng := RandomNumberGenerator.new(), owner: PlayerState = null) -> void:
	_config = config
	_rng = rng
	_owner = owner


## Zaczyna mecz od nowa. Zwraca false, gdy któraś talia nie ma dokładnie 30 kart.
func start() -> bool:
	if _config.player_deck.size() != DECK_SIZE or _config.enemy_deck.size() != DECK_SIZE:
		return false
	if phase == Phase.BATTLE:
		simulation.battle_ended.disconnect(_on_battle_ended)
	player = DuelSide.new(BattleUnit.Team.PLAYER, _config.player_deck)
	enemy = DuelSide.new(BattleUnit.Team.ENEMY, _config.enemy_deck)
	outcomes.clear()
	reward = {}
	round_number = 0
	_start_round()
	return true


func next_round() -> bool:
	if phase != Phase.ROUND_END:
		return false
	_start_round()
	return true


func can_deploy(card: CardInstance, cell: Vector2i) -> bool:
	return phase == Phase.DEPLOY and player.can_deploy(card, cell)


func deploy(card: CardInstance, cell: Vector2i) -> bool:
	return _change(phase == Phase.DEPLOY and player.deploy(card, cell))


func return_to_hand(card: CardInstance) -> bool:
	return _change(phase == Phase.DEPLOY and player.return_to_hand(card))


## Wolne pole dla karty: walczący wręcz stają z przodu, a strzelcy z tyłu.
## Wołać tylko, gdy plansza nie jest pełna.
func suggest_cell(definition: UnitDefinition) -> Vector2i:
	var cells := player.get_free_cells()
	var is_ranged := definition.range > 1
	cells.sort_custom(func(a: Vector2i, b: Vector2i) -> bool:
		return a.y < b.y if a.x == b.x else (a.x < b.x) == is_ranged
	)
	return cells[0]


func can_start_battle() -> bool:
	return phase == Phase.DEPLOY and not player.board.is_empty()


## Przeciwnik wystawia swoje karty i rusza walka. Zwraca symulację, którą trzeba dalej
## taktować, albo null.
func start_battle() -> BattleSimulation:
	if not can_start_battle():
		return null
	_deploy_enemy()
	simulation = BattleSimulation.new(_config.synergies)
	player.enter_battle(simulation)
	enemy.enter_battle(simulation)
	simulation.battle_ended.connect(_on_battle_ended)
	phase = Phase.BATTLE
	simulation.start()
	changed.emit()
	return simulation


## Drużyna gracza: w walce ta, która do niej weszła, a wcześniej podgląd z kart na planszy.
func get_player_units() -> Array[BattleUnit]:
	if phase == Phase.BATTLE:
		return simulation.get_fielded(BattleUnit.Team.PLAYER)
	return player.get_preview_units()


## Wygrane rundy; remis nie daje punktu nikomu.
func get_score(team: BattleUnit.Team) -> int:
	var win := BattleResult.Outcome.PLAYER_WIN if team == BattleUnit.Team.PLAYER else BattleResult.Outcome.ENEMY_WIN
	return outcomes.count(win)


## Wynik meczu; ważny w fazie FINISHED.
func get_outcome() -> BattleResult.Outcome:
	var lead := get_score(BattleUnit.Team.PLAYER) - get_score(BattleUnit.Team.ENEMY)
	if lead == 0:
		return BattleResult.Outcome.DRAW
	return BattleResult.Outcome.PLAYER_WIN if lead > 0 else BattleResult.Outcome.ENEMY_WIN


func _start_round() -> void:
	round_number += 1
	simulation = null
	player.draw_round(_rng)
	enemy.draw_round(_rng)
	phase = Phase.DEPLOY
	changed.emit()


## Losowe karty z ręki na losowych polach, do pełnej szóstki.
func _deploy_enemy() -> void:
	while enemy.board.size() < MAX_DEPLOYED and not enemy.hand.is_empty():
		var cells := enemy.get_free_cells()
		enemy.deploy(
			enemy.hand[_rng.randi_range(0, enemy.hand.size() - 1)], cells[_rng.randi_range(0, cells.size() - 1)]
		)


func _on_battle_ended(result: BattleResult) -> void:
	outcomes.append(result.outcome)
	for side: DuelSide in [player, enemy]:
		var active: Array[ActiveSynergy] = []
		active.assign(simulation.active_synergies[side.team])
		side.leave_battle(active)
	phase = Phase.FINISHED if round_number == ROUNDS else Phase.ROUND_END
	if phase == Phase.FINISHED and _owner and get_outcome() == BattleResult.Outcome.PLAYER_WIN:
		reward = _owner.grant_victory_reward()
	changed.emit()


func _change(is_done: bool) -> bool:
	if is_done:
		changed.emit()
	return is_done
