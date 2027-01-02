class_name MatchScreen
extends Control
## Główna scena meczu: łączy [CardMatch] z kartami, planszą i panelami.

signal hub_requested
## W walce testowej: gracz chce wrócić do wyboru drużyny.
signal team_change_requested

## Przebieg na ekranie; [CardMatch] zna tylko rozliczenie, a nie animacje.
enum Stage {
	## Gracz ustawia karty.
	SETUP,
	## Karty leżą po obu stronach i zamieniają się w modele; symulacja jeszcze stoi.
	REVEAL,
	FIGHT,
	## Walka rozstrzygnięta, dogrywają się ostatnie ciosy.
	OUTRO,
	RESULTS,
}

const OUTRO_TIME := 1.2
## W trakcie walki nie ma ręki, więc plansza zjeżdża na środek ekranu.
const BATTLE_OFFSET := Vector2(0.0, 72.0)
const BOARD_SLIDE_TIME := 0.25

@export var config: MatchConfig

## Ustawiany przed dodaniem do drzewa. Bez niego ekran działa samodzielnie,
## z talią startową i bez nagród.
var player: PlayerState
var card_match: CardMatch
var stage := Stage.SETUP

var _stage_time_left := 0.0

@onready var hand: MatchHand = %Hand
@onready var board: MatchBoard = %Board
@onready var fight_button: Button = %FightButton
@onready var results: Control = %Results
@onready var next_button: Button = %NextButton
@onready var hub_button: Button = %HubButton
@onready var reset_button: Button = %ResetButton
@onready var change_team_button: Button = %ChangeTeamButton
@onready var _card_manager: CardManager = %CardManager
@onready var _battle_view: BattleBoardView = %BattleView
@onready var _enemy_cover: Control = %EnemyCover
@onready var _synergies: SynergyPanel = %Synergies
@onready var _leave_button: Button = %LeaveButton
@onready var _deployed_label: Label = %DeployedLabel
@onready var _deck_label: Label = %DeckLabel


func _ready() -> void:
	card_match = CardMatch.new(config, RandomNumberGenerator.new(), player)
	hand.card_match = card_match
	board.card_match = card_match
	card_match.changed.connect(_refresh_panels)
	fight_button.pressed.connect(_on_fight_pressed)
	next_button.pressed.connect(_on_next_pressed)
	hub_button.visible = player != null
	hub_button.pressed.connect(hub_requested.emit)
	reset_button.pressed.connect(_on_reset_pressed)
	change_team_button.visible = config.is_test and player != null
	change_team_button.pressed.connect(team_change_requested.emit)
	_leave_button.pressed.connect(_on_leave_pressed)
	if config.is_test:
		next_button.text = "Rewanż"
		hub_button.text = "Powrót do bazy"
		# Rewanż i tak uzupełnia karty testowe, a reset skasowałby resztę talii gracza.
		reset_button.hide()
	get_viewport().size_changed.connect(_on_viewport_resized)
	card_match.start_round()
	_show_setup()


func _process(delta: float) -> void:
	match stage:
		Stage.REVEAL:
			_stage_time_left -= delta
			if _stage_time_left <= 0.0:
				_battle_view.finish_reveal()
				stage = Stage.FIGHT
		Stage.FIGHT:
			_battle_view.refresh(card_match.simulation.advance(delta))
			if card_match.phase == CardMatch.Phase.RESULTS:
				_stage_time_left = OUTRO_TIME
				stage = Stage.OUTRO
		Stage.OUTRO:
			_battle_view.refresh(0.0)
			_stage_time_left -= delta
			if _stage_time_left <= 0.0:
				_show_results()


func _show_setup() -> void:
	stage = Stage.SETUP
	results.hide()
	_battle_view.clear()
	_battle_view.position = Vector2.ZERO
	_leave_button.visible = config.is_test and player != null
	_enemy_cover.show()
	_clear_cards()
	hand.show()
	board.show()
	var factory: MonsterCardFactory = _card_manager.card_factory
	for instance in card_match.hand:
		factory.create_monster_card(instance, hand)


func _on_fight_pressed() -> void:
	var simulation := card_match.start_battle()
	if simulation == null:
		return
	hand.hide()
	board.hide()
	_enemy_cover.hide()
	_leave_button.hide()
	_battle_view.bind(simulation)
	_stage_time_left = _battle_view.play_reveal()
	stage = Stage.REVEAL
	create_tween().tween_property(_battle_view, ^"position", BATTLE_OFFSET, BOARD_SLIDE_TIME) \
		.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


func _on_next_pressed() -> void:
	if card_match.start_round():
		_show_setup()


func _on_reset_pressed() -> void:
	card_match.reset_deck()
	_show_setup()


func _on_leave_pressed() -> void:
	card_match.cancel_round()
	team_change_requested.emit()


func _show_results() -> void:
	stage = Stage.RESULTS
	%OutcomeLabel.text = BattleText.OUTCOMES[card_match.outcome]
	%SurvivorsLabel.text = _describe_cards(card_match.survivors)
	%DestroyedLabel.text = _describe_cards(card_match.destroyed)
	next_button.disabled = card_match.deck.size() == 0
	%RemainingLabel.text = (
		"Talia jest pusta – uwarz nowe karty w Kotle albo ją zresetuj."
		if next_button.disabled
		else "Kart w talii: %d" % card_match.deck.size()
	)
	%RewardLabel.visible = not card_match.reward.is_empty()
	%RewardLabel.text = "Zdobyto: %s" % AlchemyText.describe_items(card_match.reward)
	results.show()


func _refresh_panels() -> void:
	# W trakcie walki panel pokazuje synergie, z którymi drużyna do niej weszła.
	if card_match.phase in [CardMatch.Phase.SETUP, CardMatch.Phase.BATTLE]:
		_synergies.show_team(card_match.get_player_units(), config.synergies)
	if card_match.phase == CardMatch.Phase.SETUP:
		_deployed_label.text = "%d/%d" % [card_match.board.size(), CardMatch.MAX_DEPLOYED]
	_deck_label.text = str(card_match.deck.size())
	fight_button.disabled = not card_match.can_start_battle()


func _clear_cards() -> void:
	hand.clear_cards()
	board.clear_cards()
	# Card Framework liczy wskazane karty w zmiennych statycznych; karta usunięta
	# pod kursorem nie zmniejsza licznika i zablokowałaby kolejne przeciąganie.
	Card.hovering_card_count = 0
	Card.holding_card_count = 0


func _on_viewport_resized() -> void:
	hand.update_card_ui.call_deferred()
	board.update_card_ui.call_deferred()


func _describe_cards(cards: Array[CardInstance]) -> String:
	var definitions: Array[UnitDefinition] = []
	for card in cards:
		definitions.append(card.definition)
	return BattleText.describe_units(definitions)
