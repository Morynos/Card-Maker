class_name Game
extends Control
## Korzeń gry: trzyma [PlayerState] i przełącza ekrany Baza ↔ Walka.

const HUB_SCENE := preload("res://scenes/alchemy/alchemy_hub.tscn")
const MATCH_SCENE := preload("res://scenes/match/match_screen.tscn")

@export var alchemy_config: AlchemyConfig
@export var match_config: MatchConfig

var player: PlayerState
var screen: Control


func _ready() -> void:
	player = PlayerState.new(alchemy_config, match_config.starting_deck)
	show_hub()


func show_hub() -> void:
	var hub: AlchemyHub = HUB_SCENE.instantiate()
	hub.player = player
	hub.fight_requested.connect(show_match)
	_switch_to(hub)


func show_match() -> void:
	var match_screen: MatchScreen = MATCH_SCENE.instantiate()
	match_screen.config = match_config
	match_screen.player = player
	match_screen.hub_requested.connect(show_hub)
	_switch_to(match_screen)


func _switch_to(new_screen: Control) -> void:
	if screen:
		remove_child(screen)
		screen.queue_free()
	screen = new_screen
	add_child(screen)
