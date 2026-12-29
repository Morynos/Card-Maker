@tool
class_name MonsterCardFactory
extends CardFactory
## Tworzy widoki kart z [CardInstance] zamiast z plików JSON.

const CARD_SCENE := preload("res://src/ui/match/monster_card.tscn")


func create_monster_card(instance: CardInstance, target: CardContainer) -> MonsterCard:
	var card: MonsterCard = CARD_SCENE.instantiate()
	card.instance = instance
	target.add_card(card)
	return card
