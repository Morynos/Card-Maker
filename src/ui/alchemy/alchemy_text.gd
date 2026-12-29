class_name AlchemyText
extends RefCounted
## Wspólne opisy tekstowe alchemii i talii.


static func describe_items(items: Dictionary[AlchemyItem, int]) -> String:
	var parts: Array[String] = []
	for item in items:
		parts.append("%d× %s" % [items[item], item.display_name])
	return ", ".join(parts)


static func describe_brew(result: BrewResult) -> String:
	var card_name := result.card.definition.display_name
	if result.recipe == null:
		return "Nieznana mieszanka – powstał %s.\nKarta trafiła do talii." % card_name
	if result.is_new_discovery:
		return (
			"Nowa receptura: %s!\nKarta trafiła do talii, a receptura do Szybkiej produkcji."
			% card_name
		)
	return "Uwarzono: %s.\nKarta trafiła do talii." % card_name


## Np. "1 karta", "3 karty", "12 kart".
static func count_cards(count: int) -> String:
	var noun := "kart"
	if count == 1:
		noun = "karta"
	elif count % 10 in [2, 3, 4] and not count % 100 in [12, 13, 14]:
		noun = "karty"
	return "%d %s" % [count, noun]
