class_name Game
extends Control
## Korzeń gry: trzyma [PlayerState] i przełącza ekrany: pokój (Baza), las, alchemia i walka.

const ROOM_SCENE := preload("res://scenes/room/workshop_room.tscn")
const FOREST_SCENE := preload("res://scenes/biomes/forest_biome.tscn")
const HUB_SCENE := preload("res://scenes/alchemy/alchemy_hub.tscn")
const MATCH_SCENE := preload("res://scenes/match/match_screen.tscn")
const DUEL_SCENE := preload("res://scenes/battle/duel_screen.tscn")
const PICKER_SCENE := preload("res://scenes/battle/test_deck_picker.tscn")

@export var alchemy_config: AlchemyConfig
@export var match_config: MatchConfig
## Mecz testowy z przycisku „Testuj walkę”; talię gracza buduje się na ekranie przed nim.
@export var test_duel_config: DuelConfig
@export var catalog: CardCatalog

var player: PlayerState
var screen: Control
## Talia do meczu testowego, pamiętana do końca sesji.
var test_deck := DeckSelection.new()


func _ready() -> void:
	player = PlayerState.new(alchemy_config, _get_starting_deck())
	show_room()


## Na czas testów gracz zaczyna też z każdą kartą z kolekcji.
func _get_starting_deck() -> Array[UnitDefinition]:
	return match_config.starting_deck + catalog.get_cards()


## [param start_at] to akcja sprzętu, przy którym staje postać, a [param from_dark] zaczyna
## od rozjaśnienia ekranu.
func show_room(start_at := &"", from_dark := false) -> void:
	var room: WorkshopRoom = ROOM_SCENE.instantiate()
	room.player = player
	room.start_at = start_at
	room.starts_dark = from_dark
	room.alchemy_requested.connect(show_hub)
	room.forest_requested.connect(show_forest)
	room.test_battle_requested.connect(show_test_picker)
	_switch_to(room)


## Las przed chatą; postać staje przed drzwiami.
func show_forest() -> void:
	var forest: ForestBiome = FOREST_SCENE.instantiate()
	forest.player = player
	forest.starts_dark = true
	forest.hut_requested.connect(show_room.bind(&"exit", true))
	_switch_to(forest)


func show_hub() -> void:
	var hub: AlchemyHub = HUB_SCENE.instantiate()
	hub.player = player
	hub.room_requested.connect(show_room.bind(&"cauldron"))
	hub.fight_requested.connect(show_match)
	_switch_to(hub)


func show_match() -> void:
	var match_screen: MatchScreen = MATCH_SCENE.instantiate()
	match_screen.config = match_config
	match_screen.player = player
	match_screen.hub_requested.connect(show_room.bind(&"exit"))
	_switch_to(match_screen)


## Budowanie talii przed meczem testowym, z ostatnio wybranymi kartami.
func show_test_picker() -> void:
	var picker: TestDeckPicker = PICKER_SCENE.instantiate()
	picker.catalog = catalog
	picker.config = test_duel_config
	picker.selection = test_deck
	picker.battle_requested.connect(show_test_duel)
	picker.back_requested.connect(show_room.bind(&"deck"))
	_switch_to(picker)


## Mecz trzech rund zbudowaną talią; po nim gracz wraca do stołu z kartami.
func show_test_duel() -> void:
	var config: DuelConfig = test_duel_config.duplicate()
	config.player_deck = test_deck.get_cards()
	var duel_screen: DuelScreen = DUEL_SCENE.instantiate()
	duel_screen.config = config
	duel_screen.player = player
	duel_screen.hub_requested.connect(show_room.bind(&"deck"))
	duel_screen.deck_change_requested.connect(show_test_picker)
	_switch_to(duel_screen)


func _switch_to(new_screen: Control) -> void:
	if screen:
		remove_child(screen)
		screen.queue_free()
	screen = new_screen
	add_child(screen)
