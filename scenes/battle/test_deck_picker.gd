class_name TestDeckPicker
extends Control
## Wybór drużyny przed walką testową: karty z całej kolekcji, gotowe zestawy
## i podgląd synergii liczony po każdym dotknięciu.

## Gracz potwierdził drużynę z [member selection].
signal battle_requested
signal back_requested

const CARD_SCENE := preload("res://scenes/cards/card_view.tscn")
## Karty, których nie można już dołożyć do pełnej drużyny.
const LOCKED_COLOR := Color(0.42, 0.44, 0.52)

@export var catalog: CardCatalog
@export var config: MatchConfig

## Ustawiany przed dodaniem do drzewa, żeby drużyna przetrwała powrót na ten ekran.
var selection := TeamSelection.new()

var _cards: Dictionary[UnitDefinition, CardView] = {}
var _marks: Dictionary[UnitDefinition, CardSelectionMark] = {}

@onready var start_button: Button = %StartButton
@onready var counter: Label = %Counter
@onready var _scroll: ScrollContainer = %Scroll
@onready var _grid: GridContainer = %Grid
@onready var _presets: Container = %Presets
@onready var _synergies: SynergyPanel = %Synergies


func _ready() -> void:
	for definition in _get_sorted_cards():
		_add_card(definition)
	for collection in catalog.collections:
		_add_preset(collection)
	%ClearButton.pressed.connect(selection.clear)
	%BackButton.pressed.connect(back_requested.emit)
	start_button.pressed.connect(battle_requested.emit)
	selection.changed.connect(_refresh)
	_refresh()
	# Przewijanie działa dopiero po ułożeniu kart.
	await get_tree().process_frame
	_scroll_to_selection()


func get_card(definition: UnitDefinition) -> CardView:
	return _cards[definition]


func is_marked(definition: UnitDefinition) -> bool:
	return _marks[definition].visible


## Karty zestawami, a należące do dwóch (Mroźny Sukub) na ich styku, więc każdy zestaw
## tworzy na siatce jeden ciąg.
func _get_sorted_cards() -> Array[UnitDefinition]:
	var cards := catalog.get_cards()
	var places: Dictionary[UnitDefinition, float] = {}
	for i in cards.size():
		var sum := 0.0
		var owners := catalog.get_collections_of(cards[i])
		for collection in owners:
			sum += catalog.collections.find(collection)
		# Ułamek z kolejności w kolekcji rozstrzyga remisy.
		places[cards[i]] = sum / maxi(owners.size(), 1) + i * 0.001
	cards.sort_custom(func(a: UnitDefinition, b: UnitDefinition) -> bool: return places[a] < places[b])
	return cards


func _add_card(definition: UnitDefinition) -> void:
	var card: CardView = CARD_SCENE.instantiate()
	card.definition = definition
	card.pressed.connect(selection.toggle.bind(definition))
	var mark := CardSelectionMark.new()
	card.add_child(mark)
	_grid.add_child(card)
	_cards[definition] = card
	_marks[definition] = mark


## Przycisk gotowej drużyny: wszystkie karty, które liczą się do synergii zestawu.
func _add_preset(collection: CardCollection) -> void:
	var members := catalog.get_members(collection)
	var button := Button.new()
	button.name = collection.title
	button.text = "%d× %s" % [mini(members.size(), TeamSelection.MAX_CARDS), collection.title]
	button.custom_minimum_size = Vector2(190, 64)
	button.focus_mode = Control.FOCUS_NONE
	button.pressed.connect(func() -> void:
		selection.set_cards(members)
		_scroll_to_selection()
	)
	_presets.add_child(button)


## Pokazuje wybrane karty, od pierwszej z nich.
func _scroll_to_selection() -> void:
	var selected := _grid.get_children().filter(func(card: CardView) -> bool: return selection.has(card.definition))
	if selected.is_empty():
		return
	_scroll.ensure_control_visible(selected.back())
	_scroll.ensure_control_visible(selected.front())


func _refresh() -> void:
	for definition in _cards:
		var is_selected := selection.has(definition)
		_marks[definition].visible = is_selected
		_cards[definition].modulate = LOCKED_COLOR if selection.is_full() and not is_selected else Color.WHITE
	counter.text = "Wybrano: %d/%d" % [selection.cards.size(), TeamSelection.MAX_CARDS]
	start_button.disabled = not selection.can_start()
	_synergies.show_team(selection.get_preview_units(), config.synergies)
