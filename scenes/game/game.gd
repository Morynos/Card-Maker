class_name Game
extends Control
## Korzeń gry: trzyma [PlayerState] i przełącza ekrany: pokój (Baza), las, alchemia i walka.

const ROOM_SCENE := preload("res://scenes/room/workshop_room.tscn")
const FOREST_SCENE := preload("res://scenes/biomes/forest_biome.tscn")
const HUB_SCENE := preload("res://scenes/alchemy/alchemy_hub.tscn")
const MATCH_SCENE := preload("res://scenes/match/match_screen.tscn")

@export var alchemy_config: AlchemyConfig
@export var match_config: MatchConfig

var player: PlayerState
var screen: Control


func _ready() -> void:
	player = PlayerState.new(alchemy_config, match_config.starting_deck)
	show_room()


## [param start_at] to akcja sprzętu, przy którym staje postać, a [param from_dark] zaczyna
## od rozjaśnienia ekranu.
func show_room(start_at := &"", from_dark := false) -> void:
	var room: WorkshopRoom = ROOM_SCENE.instantiate()
	room.player = player
	room.start_at = start_at
	room.starts_dark = from_dark
	room.alchemy_requested.connect(show_hub)
	room.forest_requested.connect(show_forest)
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


func _switch_to(new_screen: Control) -> void:
	if screen:
		remove_child(screen)
		screen.queue_free()
	screen = new_screen
	add_child(screen)
