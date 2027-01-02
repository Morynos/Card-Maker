class_name BattleSandbox
extends Node2D
## Scena testowa silnika walki: odtwarza [member setup] i pokazuje rozliczenie.

@export var setup: BattleSetup

var simulation: BattleSimulation

@onready var board: BattleBoardView = $Board
@onready var _synergy_label: Label = $UI/Panel/SynergyLabel
@onready var _result_label: Label = $UI/Panel/ResultLabel
@onready var _reset_button: Button = $UI/Panel/ResetButton


func _ready() -> void:
	_reset_button.pressed.connect(reset_battle)
	reset_battle()


## Zaczyna walkę od nowa z tego samego ustawienia początkowego.
func reset_battle() -> void:
	simulation = BattleSimulation.from_setup(setup)
	simulation.battle_ended.connect(_on_battle_ended)
	_result_label.text = "Walka trwa…"
	# Plansza czyta HP i osłabienia już po naliczeniu synergii.
	simulation.start()
	board.bind(simulation)
	# Bez kart i ich odkrywania: od razu stan z początku walki.
	board.finish_reveal()
	_synergy_label.text = "GRACZ\n%s\n\nPRZECIWNIK\n%s" % [
		BattleText.describe_synergies(simulation.active_synergies[BattleUnit.Team.PLAYER]),
		BattleText.describe_synergies(simulation.active_synergies[BattleUnit.Team.ENEMY]),
	]


func _process(delta: float) -> void:
	if simulation.state == BattleSimulation.State.RUNNING:
		board.refresh(simulation.advance(delta))


func _on_battle_ended(result: BattleResult) -> void:
	_result_label.text = "%s (%.1f s)\n\nOcalałe:\n%s\n\nZniszczone:\n%s" % [
		BattleText.OUTCOMES[result.outcome],
		result.duration,
		BattleText.describe_units(_get_definitions(result.survivors)),
		BattleText.describe_units(_get_definitions(result.destroyed)),
	]


func _get_definitions(units: Array[BattleUnit]) -> Array[UnitDefinition]:
	var definitions: Array[UnitDefinition] = []
	for unit in units:
		definitions.append(unit.definition)
	return definitions
