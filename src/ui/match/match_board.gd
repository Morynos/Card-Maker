@tool
class_name MatchBoard
extends CardContainer
## Lewa połowa siatki jako strefa upuszczania. O tym, czy ruch jest dozwolony
## i na którym polu leży karta, decyduje wyłącznie [CardMatch].

const CELL_SIZE := BattleBoardView.CELL_SIZE

var card_match: CardMatch


func move_cards(cards: Array, _index: int = -1, _with_history: bool = true) -> bool:
	var card: MonsterCard = cards[0]
	if not card_match.deploy(card.instance, _get_cell_under_mouse()):
		return false
	card.set_on_board(true)
	return super.move_cards(cards, -1, false)


func get_target_pose_for(card: Card) -> Dictionary:
	var cell := card_match.get_cell((card as MonsterCard).instance)
	var margin := (Vector2.ONE * CELL_SIZE - MonsterCard.BOARD_CARD_SIZE) / 2.0
	return {"position": global_position + Vector2(cell) * CELL_SIZE + margin, "rotation": 0.0}


func _card_can_be_added(cards: Array) -> bool:
	# move_cards() sprawdza to po raz drugi już po wystawieniu karty.
	var instance := (cards[0] as MonsterCard).instance
	var cell := _get_cell_under_mouse()
	return card_match.board.get(cell) == instance or card_match.can_deploy(instance, cell)


func _update_target_positions() -> void:
	for card in _held_cards:
		var pose := get_target_pose_for(card)
		card.move(pose["position"], pose["rotation"])


func _get_cell_under_mouse() -> Vector2i:
	return Vector2i((get_local_mouse_position() / CELL_SIZE).floor())
