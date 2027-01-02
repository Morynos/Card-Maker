class_name BattlePlayback
extends RefCounted
## Etapy pokazu walki na [BattleBoardView]: karty zamieniają się w modele, ewentualna fuzja,
## walka i dogranie ostatnich ciosów. Symulacja stoi, dopóki trwa wstęp.

signal finished

enum Stage {
	IDLE,
	## Karty leżą po obu stronach i zamieniają się w modele.
	REVEAL,
	## Grupa z synergią fuzji łączy się w jedną jednostkę.
	FUSION,
	FIGHT,
	## Walka rozstrzygnięta, dogrywają się ostatnie ciosy.
	OUTRO,
}

const OUTRO_TIME := 1.2

var stage := Stage.IDLE
var time_left := 0.0

var _view: BattleBoardView
var _simulation: BattleSimulation


func _init(view: BattleBoardView) -> void:
	_view = view


## [param simulation] jest już uruchomiona, ale jeszcze bez żadnego kroku.
func start(simulation: BattleSimulation) -> void:
	_simulation = simulation
	_view.bind(simulation)
	time_left = _view.play_reveal()
	stage = Stage.REVEAL


func advance(delta: float) -> void:
	match stage:
		Stage.REVEAL:
			time_left -= delta
			if time_left <= 0.0:
				_view.finish_reveal()
				_start_fusion_or_fight()
		Stage.FUSION:
			time_left -= delta
			if time_left <= 0.0:
				_view.finish_reveal()
				stage = Stage.FIGHT
		Stage.FIGHT:
			_view.refresh(_simulation.advance(delta))
			if _simulation.state == BattleSimulation.State.FINISHED:
				time_left = OUTRO_TIME
				stage = Stage.OUTRO
		Stage.OUTRO:
			_view.refresh(0.0)
			time_left -= delta
			if time_left <= 0.0:
				stage = Stage.IDLE
				finished.emit()


func _start_fusion_or_fight() -> void:
	if not _simulation.has_pending_fusion():
		stage = Stage.FIGHT
		return
	_simulation.fuse()
	time_left = FusionVortex.DURATION
	stage = Stage.FUSION
