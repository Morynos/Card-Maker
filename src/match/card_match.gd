class_name CardMatch
extends RefCounted
## Przebieg meczu niezależny od UI: dociąg → ustawianie → walka → rozliczenie.
##
## Karta jest zawsze w dokładnie jednym miejscu: w talii, na ręce albo na planszy.

## Zmieniła się faza albo położenie którejś karty.
signal changed

enum Phase { IDLE, SETUP, BATTLE, RESULTS }

const HAND_SIZE := 8
const MAX_DEPLOYED := BattleSimulation.MAX_UNITS_PER_TEAM

var phase: Phase = Phase.IDLE
var deck: CardDeck
var hand: Array[CardInstance] = []
var board: Dictionary[Vector2i, CardInstance] = {}
var simulation: BattleSimulation
## Rozliczenie ostatniej walki; ważne w fazie RESULTS.
var outcome: BattleResult.Outcome
var survivors: Array[CardInstance] = []
var destroyed: Array[CardInstance] = []
## Łup za wygraną; pusty po przegranej, remisie i w meczu bez [PlayerState].
var reward: Dictionary[AlchemyItem, int] = {}

var _config: MatchConfig
var _rng: RandomNumberGenerator
var _player: PlayerState
var _cards_by_unit_id: Dictionary[int, CardInstance] = {}


## Z [param player] mecz toczy się jego talią i nagradza go za wygraną; bez niego
## używa osobnej talii startowej z [param config].
func _init(
	config: MatchConfig, rng := RandomNumberGenerator.new(), player: PlayerState = null
) -> void:
	_config = config
	_rng = rng
	_player = player
	deck = player.deck if player else CardDeck.from_definitions(config.starting_deck)


## Dobiera rękę i otwiera fazę ustawiania. Zwraca false w trakcie ustawiania
## lub walki oraz gdy talia jest pusta. W walce testowej ręka zaczyna się od talii startowej.
func start_round() -> bool:
	if phase in [Phase.SETUP, Phase.BATTLE] or (deck.size() == 0 and not _config.is_test):
		return false
	simulation = null
	survivors.clear()
	destroyed.clear()
	reward = {}
	hand.clear()
	if _config.is_test:
		hand.append_array(_take_starting_cards())
	hand.append_array(deck.draw(HAND_SIZE - hand.size(), _rng))
	phase = Phase.SETUP
	changed.emit()
	return true


## Rezygnuje z walki przed jej rozpoczęciem: karty z ręki i planszy wracają do talii.
func cancel_round() -> void:
	if phase != Phase.SETUP:
		return
	hand.append_array(board.values())
	deck.add(hand)
	hand.clear()
	board.clear()
	phase = Phase.IDLE
	changed.emit()


## Porzuca bieżący stan i zaczyna od nowej talii startowej.
func reset_deck() -> void:
	if phase == Phase.BATTLE:
		simulation.battle_ended.disconnect(_on_battle_ended)
	deck.reset(_config.starting_deck)
	hand.clear()
	board.clear()
	phase = Phase.IDLE
	start_round()


func can_deploy(card: CardInstance, cell: Vector2i) -> bool:
	if phase != Phase.SETUP or not BattleGrid.is_deploy_cell(cell, BattleUnit.Team.PLAYER):
		return false
	if board.has(cell):
		return false
	return is_deployed(card) or (hand.has(card) and board.size() < MAX_DEPLOYED)


## Wystawia kartę z ręki albo przestawia ją na inne wolne pole.
func deploy(card: CardInstance, cell: Vector2i) -> bool:
	if not can_deploy(card, cell):
		return false
	if is_deployed(card):
		board.erase(board.find_key(card))
	else:
		hand.erase(card)
	board[cell] = card
	changed.emit()
	return true


func return_to_hand(card: CardInstance) -> bool:
	if phase != Phase.SETUP or not is_deployed(card):
		return false
	board.erase(board.find_key(card))
	hand.append(card)
	changed.emit()
	return true


func is_deployed(card: CardInstance) -> bool:
	return board.find_key(card) != null


## Pole wystawionej karty. Wołać tylko, gdy [method is_deployed].
func get_cell(card: CardInstance) -> Vector2i:
	return board.find_key(card)


func get_active_synergies() -> Array[ActiveSynergy]:
	return SynergySystem.find_active(get_player_units(), _config.synergies)


## Drużyna gracza: w trakcie walki prawdziwa, a przy ustawianiu podgląd z kart na planszy.
func get_player_units() -> Array[BattleUnit]:
	if simulation:
		return simulation.units.filter(
			func(u: BattleUnit) -> bool: return u.owner_team == BattleUnit.Team.PLAYER
		)
	var units: Array[BattleUnit] = []
	for cell in board:
		units.append(
			BattleUnit.new(units.size(), board[cell].definition, BattleUnit.Team.PLAYER, cell)
		)
	return units


func can_start_battle() -> bool:
	return phase == Phase.SETUP and not board.is_empty()


## Zwraca uruchomioną symulację, którą trzeba dalej taktować, albo null.
func start_battle() -> BattleSimulation:
	if not can_start_battle():
		return null
	deck.add(hand)
	hand.clear()
	simulation = BattleSimulation.new(_config.synergies)
	_cards_by_unit_id.clear()
	for cell in board:
		var unit := simulation.place_unit(board[cell].definition, BattleUnit.Team.PLAYER, cell)
		_cards_by_unit_id[unit.id] = board[cell]
	board.clear()
	_place_random_enemies()
	simulation.battle_ended.connect(_on_battle_ended)
	phase = Phase.BATTLE
	simulation.start()
	changed.emit()
	return simulation


func _take_starting_cards() -> Array[CardInstance]:
	var cards: Array[CardInstance] = []
	for definition in _config.starting_deck:
		var card := deck.take(definition)
		cards.append(card if card else CardInstance.new(definition))
	return cards


func _place_random_enemies() -> void:
	var cells: Array[Vector2i] = []
	for x in range(BattleGrid.PLAYER_COLUMNS, BattleGrid.COLUMNS):
		for y in BattleGrid.ROWS:
			cells.append(Vector2i(x, y))
	for i in _rng.randi_range(_config.enemy_count_min, _config.enemy_count_max):
		var cell: Vector2i = cells.pop_at(_rng.randi_range(0, cells.size() - 1))
		var definition := _config.enemy_pool[_rng.randi_range(0, _config.enemy_pool.size() - 1)]
		simulation.place_unit(definition, BattleUnit.Team.ENEMY, cell)


func _on_battle_ended(result: BattleResult) -> void:
	outcome = result.outcome
	for unit in result.survivors:
		survivors.append(_cards_by_unit_id[unit.id])
	for unit in result.destroyed:
		destroyed.append(_cards_by_unit_id[unit.id])
	deck.add(survivors)
	if _player and outcome == BattleResult.Outcome.PLAYER_WIN:
		reward = _player.grant_victory_reward()
	phase = Phase.RESULTS
	changed.emit()
