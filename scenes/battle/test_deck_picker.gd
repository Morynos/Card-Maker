class_name TestDeckPicker
extends Control
## Budowanie talii 30 kart przed meczem: kopie każdej karty z kolekcji, gotowe talie
## i podgląd synergii, które talia może złożyć.

## Gracz potwierdził talię z [member selection].
signal battle_requested
signal back_requested

## Nazwy zestawów w dopełniaczu, do przycisków gotowych talii.
const PRESET_NAMES: Dictionary[String, String] = {
	"Sługusy": "Sługusów", "Sukuby": "Sukubów", "Lodowi": "Lodowych",
}

@export var catalog: CardCatalog
@export var config: DuelConfig

## Ustawiany przed dodaniem do drzewa, żeby talia przetrwała powrót na ten ekran.
var selection := DeckSelection.new()

var _tiles: Dictionary[UnitDefinition, DeckCardTile] = {}

@onready var start_button: Button = %StartButton
@onready var counter: Label = %Counter
@onready var _scroll: ScrollContainer = %Scroll
@onready var _grid: GridContainer = %Grid
@onready var _presets: Container = %Presets
@onready var _synergies: SynergyPanel = %Synergies


func _ready() -> void:
	var collections := catalog.collections.duplicate()
	# Najnowszy zestaw na górze.
	collections.reverse()
	for collection: CardCollection in collections:
		_add_preset(collection)
		for definition in collection.cards:
			_add_tile(definition)
	%FillButton.pressed.connect(func() -> void: selection.fill_randomly(catalog.get_cards()))
	%ClearButton.pressed.connect(selection.clear)
	%BackButton.pressed.connect(back_requested.emit)
	start_button.pressed.connect(battle_requested.emit)
	selection.changed.connect(_refresh)
	_refresh()


func get_tile(definition: UnitDefinition) -> DeckCardTile:
	return _tiles[definition]


func _add_tile(definition: UnitDefinition) -> void:
	var tile := DeckCardTile.new()
	tile.setup(definition)
	tile.add_requested.connect(selection.add.bind(definition))
	tile.remove_requested.connect(selection.remove.bind(definition))
	_grid.add_child(tile)
	_tiles[definition] = tile


## Gotowa talia: po równo kopii kart, które liczą się do synergii zestawu.
func _add_preset(collection: CardCollection) -> void:
	var members := catalog.get_members(collection)
	var button := Button.new()
	button.name = collection.title
	button.text = "Talia %s (%d)" % [PRESET_NAMES.get(collection.title, collection.title), Duel.DECK_SIZE]
	button.custom_minimum_size = Vector2(0, 64)
	button.focus_mode = Control.FOCUS_NONE
	button.add_theme_font_size_override(&"font_size", 22)
	button.pressed.connect(func() -> void:
		selection.fill_evenly(members)
		_scroll.ensure_control_visible(_tiles[members.back()])
		_scroll.ensure_control_visible(_tiles[members.front()])
	)
	_presets.add_child(button)


func _refresh() -> void:
	for definition in _tiles:
		_tiles[definition].show_count(selection.get_count(definition), not selection.is_full())
	counter.text = "Talia: %d / %d" % [selection.size(), Duel.DECK_SIZE]
	counter.modulate = SynergyPanel.ACTIVE_COLOR if selection.can_start() else Color.WHITE
	start_button.disabled = not selection.can_start()
	_synergies.show_team(selection.get_preview_units(), config.synergies)
