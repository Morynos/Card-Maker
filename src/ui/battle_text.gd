class_name BattleText
extends RefCounted
## Wspólne opisy tekstowe dla scen pokazujących walkę.

const OUTCOMES: Dictionary[BattleResult.Outcome, String] = {
	BattleResult.Outcome.PLAYER_WIN: "WYGRANA",
	BattleResult.Outcome.ENEMY_WIN: "PRZEGRANA",
	BattleResult.Outcome.DRAW: "REMIS",
}


static func describe_synergies(active: Array[ActiveSynergy]) -> String:
	var lines: Array[String] = []
	for synergy in active:
		lines.append("%d× %s: %s" % [synergy.count, synergy.key, describe_effect(synergy.definition)])
	return "brak synergii" if lines.is_empty() else "\n".join(lines)


static func describe_effect(definition: SynergyDefinition) -> String:
	if definition.effect == SynergyDefinition.Effect.CAPTURE_FIRST_ATTACKED:
		return "pierwszy zaatakowany wróg przechodzi na twoją stronę"
	if definition.effect == SynergyDefinition.Effect.FREEZE_ENEMIES:
		return "zamraża wrogów na %d s na starcie walki" % roundi(definition.duration)
	match definition.effect:
		SynergyDefinition.Effect.DRAW_FOR_FALLEN:
			return "+1 karta w następnej rundzie za każdego poległego"
		SynergyDefinition.Effect.KEEP_FALLEN:
			return "polegli wracają jako widma do końca meczu"
		SynergyDefinition.Effect.FUSE:
			return "łączą się w jednostkę %s" % definition.fusion_unit.display_name
	var stat: String = SynergyDefinition.Stat.keys()[definition.stat]
	var text := "%+d%% %s" % [roundi(definition.bonus * 100.0), stat]
	match definition.target:
		SynergyDefinition.Target.ENEMIES:
			return text + " wrogów"
		SynergyDefinition.Target.TEAM:
			return text + " drużyny"
	return text


## Komunikat przy doborze, np. "+3 dodatkowe karty za poległych Sługusów!".
static func describe_bonus_cards(count: int) -> String:
	if count == 1:
		return "+1 dodatkowa karta za poległego Sługusa!"
	var has_few_form := count % 10 in [2, 3, 4] and not count % 100 in [12, 13, 14]
	return "+%d %s za poległych Sługusów!" % [count, "dodatkowe karty" if has_few_form else "dodatkowych kart"]


static func describe_units(definitions: Array[UnitDefinition]) -> String:
	if definitions.is_empty():
		return "–"
	return "\n".join(definitions.map(func(d: UnitDefinition) -> String: return d.display_name))
