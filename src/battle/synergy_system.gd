class_name SynergySystem
extends RefCounted
## Wykrywa synergie w drużynie i nalicza ich bonusy.


static func find_active(
	units: Array[BattleUnit], synergies: Array[SynergyDefinition]
) -> Array[ActiveSynergy]:
	var active: Array[ActiveSynergy] = []
	for synergy in synergies:
		var groups: Dictionary[StringName, Array] = {}
		for unit in units:
			for key in synergy.get_keys(unit.definition):
				var group: Array = groups.get_or_add(key, [])
				if not (synergy.unique_only and _has_copy(group, unit.definition)):
					group.append(unit.definition)
		for key in groups:
			if groups[key].size() >= synergy.required_count:
				active.append(ActiveSynergy.new(synergy, key, groups[key].size()))
	return active


## Nalicza jednostkom bonusy ich drużyny i osłabienia narzucone przez przeciwnika.
## Kilka bonusów do tej samej statystyki sumuje się względem wartości bazowej.
static func apply(
	units: Array[BattleUnit], active: Array[ActiveSynergy], enemy_active: Array[ActiveSynergy] = []
) -> void:
	for unit in units:
		var bonuses: Dictionary[SynergyDefinition.Stat, float] = {}
		for synergy in active:
			if (
				synergy.definition.target == SynergyDefinition.Target.MEMBERS
				and synergy.key in synergy.definition.get_keys(unit.definition)
			):
				_add_bonus(bonuses, synergy.definition)
		for synergy in enemy_active:
			if synergy.definition.target == SynergyDefinition.Target.ENEMIES:
				_add_bonus(bonuses, synergy.definition)
		unit.apply_bonuses(
			bonuses.get(SynergyDefinition.Stat.HP, 0.0),
			bonuses.get(SynergyDefinition.Stat.ATK, 0.0),
			bonuses.get(SynergyDefinition.Stat.DEF, 0.0)
		)


static func can_capture(active: Array[ActiveSynergy]) -> bool:
	return active.any(func(synergy: ActiveSynergy) -> bool:
		return synergy.definition.effect == SynergyDefinition.Effect.CAPTURE_FIRST_ATTACKED
	)


static func _add_bonus(
	bonuses: Dictionary[SynergyDefinition.Stat, float], definition: SynergyDefinition
) -> void:
	if definition.effect == SynergyDefinition.Effect.STAT:
		bonuses[definition.stat] = bonuses.get(definition.stat, 0.0) + definition.bonus


## Ta sama karta to to samo id albo, gdy go brak, ten sam zasób.
static func _has_copy(group: Array, definition: UnitDefinition) -> bool:
	return group.any(func(other: UnitDefinition) -> bool:
		return other == definition or (definition.id != &"" and other.id == definition.id)
	)
