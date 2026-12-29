class_name SynergySystem
extends RefCounted
## Wykrywa synergie w drużynie i nalicza ich bonusy.


static func find_active(
	units: Array[BattleUnit], synergies: Array[SynergyDefinition]
) -> Array[ActiveSynergy]:
	var active: Array[ActiveSynergy] = []
	for synergy in synergies:
		var counts: Dictionary[StringName, int] = {}
		for unit in units:
			var key := synergy.get_key(unit.definition)
			if key != &"":
				counts[key] = counts.get(key, 0) + 1
		for key in counts:
			if counts[key] >= synergy.required_count:
				active.append(ActiveSynergy.new(synergy, key, counts[key]))
	return active


## Bonusy dostają tylko jednostki należące do danej grupy; kilka bonusów do
## tej samej statystyki sumuje się względem wartości bazowej.
static func apply(units: Array[BattleUnit], active: Array[ActiveSynergy]) -> void:
	for unit in units:
		var hp_bonus := 0.0
		var atk_bonus := 0.0
		for synergy in active:
			if synergy.definition.get_key(unit.definition) != synergy.key:
				continue
			match synergy.definition.stat:
				SynergyDefinition.Stat.HP:
					hp_bonus += synergy.definition.bonus
				SynergyDefinition.Stat.ATK:
					atk_bonus += synergy.definition.bonus
		unit.apply_bonuses(hp_bonus, atk_bonus)
