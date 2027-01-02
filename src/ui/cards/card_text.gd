class_name CardText
extends RefCounted
## Nazwy i kolory rzadkości oraz opisy kart wspólne dla ekranów kolekcji.

const RARITY_NAMES: Dictionary[UnitDefinition.Rarity, String] = {
	UnitDefinition.Rarity.COMMON: "Zwykły",
	UnitDefinition.Rarity.RARE: "Rzadki",
	UnitDefinition.Rarity.EPIC: "Epic",
	UnitDefinition.Rarity.LEGENDARY: "Legendarny",
}
const RARITY_COLORS: Dictionary[UnitDefinition.Rarity, Color] = {
	UnitDefinition.Rarity.COMMON: Color("a9b4c0"),
	UnitDefinition.Rarity.RARE: Color("4a9cf0"),
	UnitDefinition.Rarity.EPIC: Color("b45cff"),
	UnitDefinition.Rarity.LEGENDARY: Color("ff8a1f"),
}


static func describe_races(definition: UnitDefinition) -> String:
	return ", ".join(definition.get_races())


static func describe_classes(definition: UnitDefinition) -> String:
	return ", ".join(definition.get_unit_classes())


## Próg synergii słowami, np. "(2) Obrona (DEF) wrogów −20%".
static func describe_tier(synergy: SynergyDefinition) -> String:
	var text := ""
	if synergy.effect == SynergyDefinition.Effect.CAPTURE_FIRST_ATTACKED:
		text = "Pierwszy zaatakowany wróg walczy po twojej stronie do końca bitwy"
	elif synergy.effect == SynergyDefinition.Effect.FREEZE_ENEMIES:
		text = "Zamraża wszystkich wrogów na pierwsze %d\u00a0s bitwy" % roundi(synergy.duration)
	elif synergy.effect == SynergyDefinition.Effect.DRAW_FOR_FALLEN:
		text = "Każdy poległy daje +1\u00a0kartę w następnej rundzie"
	elif synergy.effect == SynergyDefinition.Effect.KEEP_FALLEN:
		text = "Zostają na planszy do końca meczu, a polegli wracają jako widma"
	elif synergy.effect == SynergyDefinition.Effect.FUSE:
		text = "Na starcie walki łączą się w jednego potwora: %s" % synergy.fusion_unit.display_name
	else:
		text = BattleText.describe_effect(synergy)
	return "(%d) %s" % [synergy.required_count, text]
