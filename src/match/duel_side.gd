class_name DuelSide
extends RefCounted
## Jedna strona meczu [Duel]: jej talia, ręka, karty na planszy i stos odrzuconych.
## Każda z 30 kart jest zawsze w dokładnie jednym z tych miejsc.

var team: BattleUnit.Team
var deck: CardDeck
var hand: Array[CardInstance] = []
var board: Dictionary[Vector2i, CardInstance] = {}
var discard: Array[CardInstance] = []
## Ile kart ponad zwykłe [constant Duel.HAND_SIZE] doszło przy ostatnim doborze.
var bonus_drawn := 0
## Ile kart ponad zwykłe dojdzie przy następnym doborze.
var pending_bonus := 0

var _cards_by_unit: Dictionary[BattleUnit, CardInstance] = {}


func _init(p_team: BattleUnit.Team, definitions: Array[UnitDefinition]) -> void:
	team = p_team
	deck = CardDeck.from_definitions(definitions)


## Dobiera kartę po karcie, aż skończy się talia. Karty zostawione na ręce zostają.
func draw_round(rng: RandomNumberGenerator) -> void:
	var drawn := deck.draw(Duel.HAND_SIZE + pending_bonus, rng)
	bonus_drawn = maxi(drawn.size() - Duel.HAND_SIZE, 0)
	pending_bonus = 0
	hand.append_array(drawn)


func is_deployed(card: CardInstance) -> bool:
	return board.find_key(card) != null


func can_deploy(card: CardInstance, cell: Vector2i) -> bool:
	return (
		hand.has(card) and board.size() < Duel.MAX_DEPLOYED
		and not board.has(cell) and BattleGrid.is_deploy_cell(cell, team)
	)


func deploy(card: CardInstance, cell: Vector2i) -> bool:
	if not can_deploy(card, cell):
		return false
	hand.erase(card)
	board[cell] = card
	return true


func return_to_hand(card: CardInstance) -> bool:
	if not is_deployed(card):
		return false
	board.erase(board.find_key(card))
	hand.append(card)
	return true


func get_free_cells() -> Array[Vector2i]:
	var cells: Array[Vector2i] = []
	for x in BattleGrid.COLUMNS:
		for y in BattleGrid.ROWS:
			var cell := Vector2i(x, y)
			if BattleGrid.is_deploy_cell(cell, team) and not board.has(cell):
				cells.append(cell)
	return cells


## Jednostki z kart na planszy, do podglądu synergii przed walką.
func get_preview_units() -> Array[BattleUnit]:
	var units: Array[BattleUnit] = []
	for cell in board:
		units.append(BattleUnit.new(units.size(), board[cell].definition, team, cell))
	return units


func enter_battle(simulation: BattleSimulation) -> void:
	_cards_by_unit.clear()
	for cell in board:
		var unit := simulation.place_unit(board[cell].definition, team, cell)
		unit.is_spectral = board[cell].is_spectral
		_cards_by_unit[unit] = board[cell]


## Rozlicza karty po walce: zużyte i pokonane odchodzą na stos odrzuconych, a na swoich polach
## zostają te, które podtrzymuje synergia [constant SynergyDefinition.Effect.KEEP_FALLEN].
func leave_battle(active: Array[ActiveSynergy]) -> void:
	for unit in _cards_by_unit:
		var card := _cards_by_unit[unit]
		var is_fallen := not unit.has_survived()
		if is_fallen and SynergySystem.covers(active, SynergyDefinition.Effect.DRAW_FOR_FALLEN, card.definition):
			pending_bonus += 1
		var is_kept := SynergySystem.covers(active, SynergyDefinition.Effect.KEEP_FALLEN, card.definition)
		if is_fallen and is_kept:
			card.is_spectral = true
		# Widmo nie znika do końca meczu, nawet gdy w tej rundzie zabrakło kart do progu.
		if not is_kept and not card.is_spectral:
			board.erase(board.find_key(card))
			discard.append(card)
	_cards_by_unit.clear()
