class_name DeployBoard
extends Control
## Połowa gracza przed walką: karty leżące na polach i podświetlenie wolnych pól, gdy karta
## jest wybrana. Dotknięcie pola zgłasza, a o ruchu decyduje [Duel].

signal cell_pressed(cell: Vector2i)

const CARD_SCENE := preload("res://src/ui/match/monster_card.tscn")
const CELL_SIZE := BattleBoardView.CELL_SIZE
const HIGHLIGHT := Color("ffd75e")

## Czy gracz trzyma wybraną kartę i szuka dla niej pola.
var is_choosing := false:
	set(value):
		is_choosing = value
		queue_redraw()

var _board: Dictionary[Vector2i, CardInstance] = {}


func _init() -> void:
	custom_minimum_size = Vector2(BattleGrid.PLAYER_COLUMNS, BattleGrid.ROWS) * CELL_SIZE
	size = custom_minimum_size


func show_cards(board: Dictionary[Vector2i, CardInstance]) -> void:
	_board = board.duplicate()
	for child in get_children():
		remove_child(child)
		child.queue_free()
	for cell in board:
		_add_card(board[cell], cell)
	queue_redraw()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
		var cell := Vector2i((event.position / CELL_SIZE).floor())
		if BattleGrid.is_deploy_cell(cell, BattleUnit.Team.PLAYER):
			cell_pressed.emit(cell)


func _draw() -> void:
	if not is_choosing:
		return
	for x in BattleGrid.PLAYER_COLUMNS:
		for y in BattleGrid.ROWS:
			if not _board.has(Vector2i(x, y)):
				var tile := Rect2(Vector2(x, y) * CELL_SIZE, Vector2.ONE * CELL_SIZE).grow(-8.0)
				draw_rect(tile, Color(HIGHLIGHT, 0.14))
				draw_rect(tile, Color(HIGHLIGHT, 0.85), false, 4.0)


func _add_card(instance: CardInstance, cell: Vector2i) -> void:
	var card: MonsterCard = CARD_SCENE.instantiate()
	card.instance = instance
	add_child(card)
	# Karta jest tu tylko obrazkiem; dotknięcia zbiera plansza.
	card.mouse_filter = MOUSE_FILTER_IGNORE
	card.set_on_board(true)
	card.position = (Vector2(cell) + Vector2.ONE * 0.5) * CELL_SIZE - card.size / 2.0
	if instance.is_spectral:
		card.self_modulate = Color("c9b8ff")
		var wisps := BattleEffects.create_wisps(card.size.y)
		wisps.position = card.size / 2.0
		card.add_child(wisps)
