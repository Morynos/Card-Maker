@tool
class_name MatchHand
extends Hand
## Ręka gracza. Upuszczenie karty z planszy cofa jej wystawienie.

var card_match: CardMatch


func move_cards(cards: Array, index: int = -1, _with_history: bool = true) -> bool:
	var card: MonsterCard = cards[0]
	if not has_card(card):
		if not card_match.return_to_hand(card.instance):
			return false
		card.set_on_board(false)
	return super.move_cards(cards, index, false)
