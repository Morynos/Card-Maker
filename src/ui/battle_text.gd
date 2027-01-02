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
	var stat: String = SynergyDefinition.Stat.keys()[definition.stat]
	var text := "%+d%% %s" % [roundi(definition.bonus * 100.0), stat]
	match definition.target:
		SynergyDefinition.Target.ENEMIES:
			return text + " wrogów"
		SynergyDefinition.Target.TEAM:
			return text + " drużyny"
	return text


static func describe_units(definitions: Array[UnitDefinition]) -> String:
	if definitions.is_empty():
		return "–"
	return "\n".join(definitions.map(func(d: UnitDefinition) -> String: return d.display_name))
