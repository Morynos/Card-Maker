class_name BattleSandbox
extends Node2D
## Scena testowa silnika walki: odtwarza [member setup] i pokazuje rozliczenie.

const MAX_FRAME_DELTA := 0.25
const OUTCOME_LABELS: Dictionary[BattleResult.Outcome, String] = {
	BattleResult.Outcome.PLAYER_WIN: "WYGRANA",
	BattleResult.Outcome.ENEMY_WIN: "PRZEGRANA",
	BattleResult.Outcome.DRAW: "REMIS",
}

@export var setup: BattleSetup

var simulation: BattleSimulation

var _accumulator := 0.0

@onready var board: BattleBoardView = $Board
@onready var _synergy_label: Label = $UI/Panel/SynergyLabel
@onready var _result_label: Label = $UI/Panel/ResultLabel
@onready var _reset_button: Button = $UI/Panel/ResetButton


func _ready() -> void:
	_reset_button.pressed.connect(reset_battle)
	reset_battle()


## Zaczyna walkę od nowa z tego samego ustawienia początkowego.
func reset_battle() -> void:
	_accumulator = 0.0
	simulation = BattleSimulation.from_setup(setup)
	simulation.battle_ended.connect(_on_battle_ended)
	board.bind(simulation)
	_result_label.text = "Walka trwa…"
	simulation.start()
	_synergy_label.text = "GRACZ\n%s\n\nPRZECIWNIK\n%s" % [
		_describe_synergies(BattleUnit.Team.PLAYER),
		_describe_synergies(BattleUnit.Team.ENEMY),
	]


func _process(delta: float) -> void:
	if simulation.state != BattleSimulation.State.RUNNING:
		return
	_accumulator += minf(delta, MAX_FRAME_DELTA)
	while _accumulator >= BattleSimulation.TICK:
		_accumulator -= BattleSimulation.TICK
		simulation.tick()
	board.refresh(_accumulator)


func _describe_synergies(team: BattleUnit.Team) -> String:
	var lines: Array[String] = []
	for synergy: ActiveSynergy in simulation.active_synergies[team]:
		var stat: String = SynergyDefinition.Stat.keys()[synergy.definition.stat]
		lines.append("%d× %s: +%d%% %s" % [
			synergy.count, synergy.key, roundi(synergy.definition.bonus * 100.0), stat
		])
	return "brak synergii" if lines.is_empty() else "\n".join(lines)


func _on_battle_ended(result: BattleResult) -> void:
	_result_label.text = "%s (%.1f s)\n\nOcalałe:\n%s\n\nZniszczone:\n%s" % [
		OUTCOME_LABELS[result.outcome],
		result.duration,
		_describe_units(result.survivors),
		_describe_units(result.destroyed),
	]


func _describe_units(units: Array[BattleUnit]) -> String:
	if units.is_empty():
		return "–"
	return "\n".join(units.map(func(u: BattleUnit) -> String: return u.definition.display_name))
