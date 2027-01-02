class_name DuelScreen
extends Control
## Ekran meczu trzech rund: łączy [Duel] z paskiem ręki, planszą, licznikiem rund i wynikiem.
## Kartę z ręki wybiera się dotknięciem, a stawia dotknięciem pola albo jej samej.

signal hub_requested
## Gracz porzuca mecz przed walką, żeby zmienić talię.
signal deck_change_requested

const BATTLE_SCALE := 1.0
## Przy wystawianiu plansza jest mniejsza, żeby zmieściła się pod nią ręka.
const DEPLOY_SCALE := 0.83
const DEPLOY_TOP := 68.0
const BATTLE_TOP := 140.0
## W walce znika prawy panel, więc plansza przesuwa się tam, żeby nie chować się pod synergiami.
const BATTLE_SHIFT := 148.0
const ZOOM_TIME := 0.3
const MESSAGE_TIME := 4.0
## Po tylu sekundach baner rundy sam przechodzi dalej.
const BANNER_TIME := 5.0
const ROUND_RESULTS: Dictionary[BattleResult.Outcome, String] = {
	BattleResult.Outcome.PLAYER_WIN: "Wygrana!",
	BattleResult.Outcome.ENEMY_WIN: "Przegrana",
	BattleResult.Outcome.DRAW: "Remis",
}
const RESULT_COLORS: Dictionary[BattleResult.Outcome, Color] = {
	BattleResult.Outcome.PLAYER_WIN: Color("f6cf5e"),
	BattleResult.Outcome.ENEMY_WIN: Color("ff6a5c"),
	BattleResult.Outcome.DRAW: Color("a9b4c0"),
}

@export var config: DuelConfig

## Ustawiany przed dodaniem do drzewa; bez niego mecz nie daje łupu.
var player: PlayerState
var duel: Duel
var playback: BattlePlayback
var selected: CardInstance

var _message_tween: Tween
var _zoom_tween: Tween
var _banner_time_left := 0.0

@onready var hand: HBoxContainer = %Hand
@onready var deploy_board: DeployBoard = %DeployBoard
@onready var battle_view: BattleBoardView = %BattleView
@onready var fight_button: Button = %FightButton
@onready var message: Label = %Message
@onready var banner: Control = %Banner
@onready var next_button: Button = %NextButton
@onready var summary: Control = %Summary
@onready var rematch_button: Button = %RematchButton
@onready var hub_button: Button = %HubButton
@onready var change_deck_button: Button = %ChangeDeckButton
@onready var _board_root: Control = %BoardRoot
@onready var _enemy_cover: Control = %EnemyCover
@onready var _hand_scroll: ScrollContainer = %HandScroll
@onready var _side_panel: Control = %SidePanel
@onready var _synergies: SynergyPanel = %Synergies


func _ready() -> void:
	duel = Duel.new(config, RandomNumberGenerator.new(), player)
	duel.changed.connect(_refresh)
	playback = BattlePlayback.new(battle_view)
	playback.finished.connect(_show_banner)
	deploy_board.cell_pressed.connect(_on_cell_pressed)
	fight_button.pressed.connect(_on_fight_pressed)
	next_button.pressed.connect(_on_next_pressed)
	rematch_button.pressed.connect(start_match)
	hub_button.pressed.connect(hub_requested.emit)
	change_deck_button.pressed.connect(deck_change_requested.emit)
	start_match()


func _process(delta: float) -> void:
	playback.advance(delta)
	if banner.visible:
		_banner_time_left -= delta
		if _banner_time_left <= 0.0:
			_on_next_pressed()


## Nowy mecz tymi samymi taliami.
func start_match() -> void:
	if duel.start():
		_show_deployment()


func select(card: CardInstance) -> void:
	# Drugie dotknięcie stawia kartę na polu pasującym do jej zasięgu.
	if selected == card and duel.player.board.size() < Duel.MAX_DEPLOYED:
		duel.deploy(card, duel.suggest_cell(card.definition))
		return
	selected = card if selected != card else null
	_mark_selected()


func _show_deployment() -> void:
	banner.hide()
	summary.hide()
	battle_view.clear()
	_zoom_board(DEPLOY_SCALE, Vector2(0.0, DEPLOY_TOP), false)
	for node: Control in [deploy_board, _enemy_cover, _hand_scroll, _side_panel]:
		node.show()
	_hand_scroll.scroll_horizontal = 0
	_refresh()
	_show_bonus_message(duel.player.bonus_drawn)


func _on_cell_pressed(cell: Vector2i) -> void:
	if duel.player.board.has(cell):
		duel.return_to_hand(duel.player.board[cell])
	elif selected:
		duel.deploy(selected, cell)


func _on_fight_pressed() -> void:
	var simulation := duel.start_battle()
	if simulation == null:
		return
	for node: Control in [deploy_board, _enemy_cover, _hand_scroll, _side_panel, message]:
		node.hide()
	playback.start(simulation)
	_zoom_board(BATTLE_SCALE, Vector2(BATTLE_SHIFT, BATTLE_TOP), true)


func _on_next_pressed() -> void:
	if not banner.visible:
		return
	if duel.next_round():
		_show_deployment()
	else:
		_show_summary()


func _show_banner() -> void:
	var outcome: BattleResult.Outcome = duel.outcomes.back()
	%BannerLabel.text = "Runda %d — %s" % [duel.round_number, ROUND_RESULTS[outcome]]
	%BannerLabel.modulate = RESULT_COLORS[outcome]
	next_button.text = "Podsumowanie" if duel.phase == Duel.Phase.FINISHED else "Następna runda"
	_banner_time_left = BANNER_TIME
	banner.show()
	_refresh_hud()


func _show_summary() -> void:
	banner.hide()
	var outcome := duel.get_outcome()
	%SummaryTitle.text = "MECZ: %s" % BattleText.OUTCOMES[outcome]
	%SummaryTitle.modulate = RESULT_COLORS[outcome]
	%SummaryScore.text = _describe_score()
	var lines: Array[String] = []
	for i in duel.outcomes.size():
		lines.append("Runda %d — %s" % [i + 1, ROUND_RESULTS[duel.outcomes[i]]])
	%SummaryRounds.text = "\n".join(lines)
	%RewardLabel.visible = not duel.reward.is_empty()
	%RewardLabel.text = "Zdobyto: %s" % AlchemyText.describe_items(duel.reward)
	summary.show()


func _refresh() -> void:
	# Punkt za rundę pojawia się dopiero z banerem, gdy dograją się ostatnie ciosy.
	if duel.phase in [Duel.Phase.ROUND_END, Duel.Phase.FINISHED]:
		return
	_refresh_hud()
	_synergies.show_team(duel.get_player_units(), config.synergies)
	fight_button.disabled = not duel.can_start_battle()
	if duel.phase != Duel.Phase.DEPLOY:
		return
	if not duel.player.hand.has(selected):
		selected = null
	%DeployedLabel.text = "%d / %d" % [duel.player.board.size(), Duel.MAX_DEPLOYED]
	%HandLabel.text = "Ręka: %d" % duel.player.hand.size()
	%DiscardLabel.text = "Odrzucone: %d" % duel.player.discard.size()
	deploy_board.show_cards(duel.player.board)
	_refresh_hand()


func _refresh_hud() -> void:
	%RoundLabel.text = "Runda %d / %d" % [duel.round_number, Duel.ROUNDS]
	%ScoreLabel.text = _describe_score()
	%DeckLabel.text = "Talia: %d" % duel.player.deck.size()


func _describe_score() -> String:
	return "Gracz %d : %d Wróg" % [duel.get_score(BattleUnit.Team.PLAYER), duel.get_score(BattleUnit.Team.ENEMY)]


func _refresh_hand() -> void:
	for child in hand.get_children():
		hand.remove_child(child)
		child.queue_free()
	for card in duel.player.hand:
		var view := HandCard.new()
		view.setup(card)
		view.pressed.connect(select.bind(card))
		hand.add_child(view)
	_mark_selected()


func _mark_selected() -> void:
	for view: HandCard in hand.get_children():
		view.is_selected = view.card == selected
	deploy_board.is_choosing = selected != null and duel.player.board.size() < Duel.MAX_DEPLOYED


func _show_bonus_message(count: int) -> void:
	message.visible = count > 0
	if count == 0:
		return
	message.text = BattleText.describe_bonus_cards(count)
	if _message_tween:
		_message_tween.kill()
	message.modulate.a = 1.0
	_message_tween = create_tween()
	_message_tween.tween_interval(MESSAGE_TIME)
	_message_tween.tween_property(message, ^"modulate:a", 0.0, 0.5)
	_message_tween.tween_callback(message.hide)


## [param top] to środek górnej krawędzi planszy, liczony od środka ekranu.
func _zoom_board(board_scale: float, top: Vector2, is_animated: bool) -> void:
	if _zoom_tween:
		_zoom_tween.kill()
	var target := top - Vector2(_board_root.size.x * board_scale / 2.0, 0.0)
	if not is_animated:
		_board_root.scale = Vector2.ONE * board_scale
		_board_root.position = target
		return
	_zoom_tween = create_tween().set_parallel().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_zoom_tween.tween_property(_board_root, ^"scale", Vector2.ONE * board_scale, ZOOM_TIME)
	_zoom_tween.tween_property(_board_root, ^"position", target, ZOOM_TIME)
