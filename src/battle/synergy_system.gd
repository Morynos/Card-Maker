class_name SynergySystem
extends RefCounted
## Wykrywa synergie w drużynie i nalicza ich bonusy.


## Synergie, które osiągnęły próg, bez progów zastąpionych przez wyższe.
static func find_active(
	units: Array[BattleUnit], synergies: Array[SynergyDefinition]
) -> Array[ActiveSynergy]:
	var active: Array[ActiveSynergy] = []
	for synergy in synergies:
		var groups := _group(units, synergy)
		for key in groups:
			if groups[key].size() >= synergy.required_count:
				active.append(ActiveSynergy.new(synergy, key, groups[key].size()))
	return active.filter(func(synergy: ActiveSynergy) -> bool:
		return not active.any(func(other: ActiveSynergy) -> bool:
			return other.definition.replaces(synergy.definition)
		)
	)


## Ile jednostek liczy się do synergii jednej rasy, cechy lub klasy, także poniżej jej progu.
static func count_members(units: Array[BattleUnit], synergy: SynergyDefinition) -> int:
	return _group(units, synergy).get(synergy.only_key, []).size()


## Czym synergie drużyny osłabiają przeciwników.
static func get_enemy_debuffs(active: Array[ActiveSynergy]) -> Array[SynergyDefinition.Stat]:
	var stats: Array[SynergyDefinition.Stat] = []
	for synergy in active:
		var definition := synergy.definition
		if (
			definition.target == SynergyDefinition.Target.ENEMIES
			and definition.effect == SynergyDefinition.Effect.STAT
			and definition.bonus < 0.0
			and not stats.has(definition.stat)
		):
			stats.append(definition.stat)
	return stats


## Nalicza jednostkom bonusy ich drużyny i osłabienia narzucone przez przeciwnika.
## Kilka bonusów do tej samej statystyki sumuje się względem wartości bazowej.
static func apply(
	units: Array[BattleUnit], active: Array[ActiveSynergy], enemy_active: Array[ActiveSynergy] = []
) -> void:
	for unit in units:
		var bonuses: Dictionary[SynergyDefinition.Stat, float] = {}
		for synergy in active:
			var target := synergy.definition.target
			if target == SynergyDefinition.Target.TEAM or (
				target == SynergyDefinition.Target.MEMBERS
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


## Na ile sekund synergie drużyny zamrażają przeciwników na starcie; 0 = wcale.
static func get_freeze_duration(active: Array[ActiveSynergy]) -> float:
	var duration := 0.0
	for synergy in active:
		if synergy.definition.effect == SynergyDefinition.Effect.FREEZE_ENEMIES:
			duration = maxf(duration, synergy.definition.duration)
	return duration


## Czy któraś z aktywnych synergii o efekcie [param effect] obejmuje kartę [param definition].
static func covers(
	active: Array[ActiveSynergy], effect: SynergyDefinition.Effect, definition: UnitDefinition
) -> bool:
	return active.any(func(synergy: ActiveSynergy) -> bool:
		return synergy.definition.effect == effect and synergy.key in synergy.definition.get_keys(definition)
	)


## Synergia łącząca grupę w jedną jednostkę albo null.
static func find_fusion(active: Array[ActiveSynergy]) -> ActiveSynergy:
	for synergy in active:
		if synergy.definition.effect == SynergyDefinition.Effect.FUSE:
			return synergy
	return null


static func _group(
	units: Array[BattleUnit], synergy: SynergyDefinition
) -> Dictionary[StringName, Array]:
	var groups: Dictionary[StringName, Array] = {}
	for unit in units:
		for key in synergy.get_keys(unit.definition):
			var group: Array = groups.get_or_add(key, [])
			if not (synergy.unique_only and _has_copy(group, unit.definition)):
				group.append(unit.definition)
	return groups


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
