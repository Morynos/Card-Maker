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
		var stat: String = SynergyDefinition.Stat.keys()[synergy.definition.stat]
		lines.append("%d× %s: +%d%% %s" % [
			synergy.count, synergy.key, roundi(synergy.definition.bonus * 100.0), stat
		])
	return "brak synergii" if lines.is_empty() else "\n".join(lines)


static func describe_units(definitions: Array[UnitDefinition]) -> String:
	if definitions.is_empty():
		return "–"
	return "\n".join(definitions.map(func(d: UnitDefinition) -> String: return d.display_name))
