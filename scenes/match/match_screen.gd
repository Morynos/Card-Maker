class_name MatchScreen
extends Control
## Główna scena meczu: łączy [CardMatch] z kartami, planszą i panelami.

signal hub_requested

@export var config: MatchConfig

## Ustawiany przed dodaniem do drzewa. Bez niego ekran działa samodzielnie,
## z talią startową i bez nagród.
var player: PlayerState
var card_match: CardMatch

@onready var hand: MatchHand = %Hand
@onready var board: MatchBoard = %Board
@onready var fight_button: Button = %FightButton
@onready var results: Control = %Results
@onready var next_button: Button = %NextButton
@onready var hub_button: Button = %HubButton
@onready var reset_button: Button = %ResetButton
@onready var _card_manager: CardManager = %CardManager
@onready var _battle_view: BattleBoardView = %BattleView
@onready var _enemy_cover: Control = %EnemyCover
@onready var _synergy_label: Label = %SynergyLabel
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
	get_viewport().size_changed.connect(_on_viewport_resized)
	card_match.start_round()
	_show_setup()


func _process(delta: float) -> void:
	if card_match.phase == CardMatch.Phase.BATTLE:
		_battle_view.refresh(card_match.simulation.advance(delta))
		if card_match.phase == CardMatch.Phase.RESULTS:
			_show_results()


func _show_setup() -> void:
	results.hide()
	_battle_view.clear()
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
	_battle_view.bind(simulation)


func _on_next_pressed() -> void:
	if card_match.start_round():
		_show_setup()


func _on_reset_pressed() -> void:
	card_match.reset_deck()
	_show_setup()


func _show_results() -> void:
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
	# W trakcie walki plansza ustawiania jest już pusta; panel pokazuje wtedy
	# synergie, z którymi drużyna weszła do walki.
	if card_match.phase == CardMatch.Phase.SETUP:
		_synergy_label.text = BattleText.describe_synergies(card_match.get_active_synergies())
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
