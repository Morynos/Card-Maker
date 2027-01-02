class_name CardCollectionOverlay
extends Control
## Kolekcja otwierana przy stole z kartami: siatka kart, a po dotknięciu karty jej
## powiększony podgląd z rasami, klasą, progami synergii i obracaniem.

signal closed
## Gracz chce zobaczyć swoją talię zamiast kolekcji.
signal deck_requested
## Gracz chce od razu rozegrać walkę testową.
signal test_battle_requested

const CARD_SCENE := preload("res://scenes/cards/card_view.tscn")

@export var catalog: CardCatalog

@onready var _title: Label = %Title
@onready var _grid: GridContainer = %Grid
@onready var _gallery: Control = %Gallery
@onready var _details: Control = %Details
@onready var _preview: CardView = %Preview
@onready var _back_button: Button = %BackButton
@onready var _deck_button: Button = %DeckButton


func _ready() -> void:
	%CloseButton.pressed.connect(close)
	%FlipButton.pressed.connect(_preview.flip)
	_preview.pressed.connect(_preview.flip)
	_back_button.pressed.connect(show_gallery)
	_deck_button.pressed.connect(func() -> void:
		close()
		deck_requested.emit()
	)
	%TestButton.pressed.connect(test_battle_requested.emit)
	for definition in catalog.get_cards():
		var card: CardView = CARD_SCENE.instantiate()
		card.definition = definition
		card.pressed.connect(show_card.bind(definition))
		_grid.add_child(card)


func open() -> void:
	show_gallery()
	show()


func close() -> void:
	hide()
	closed.emit()


## Krok wstecz: z podglądu do siatki, a z siatki do pokoju.
func go_back() -> void:
	if _details.visible:
		show_gallery()
	else:
		close()


func show_gallery() -> void:
	_title.text = "Kolekcja: %d kart" % catalog.get_cards().size()
	_set_page(_gallery)


func show_card(definition: UnitDefinition) -> void:
	_preview.definition = definition
	_preview.set_face_up(true)
	_title.text = definition.display_name
	%RarityLabel.text = CardText.RARITY_NAMES[definition.rarity]
	%RarityLabel.modulate = CardText.RARITY_COLORS[definition.rarity]
	%Races.text = "Rasy: %s" % CardText.describe_races(definition)
	%UnitClass.text = "%s: %s" % [
		"Klasa" if definition.get_unit_classes().size() == 1 else "Klasy", CardText.describe_classes(definition)
	]
	_show_synergies(definition)
	_set_page(_details)


## Progi każdej synergii, do której liczy się karta; Mroźny Sukub pokazuje dwie.
func _show_synergies(definition: UnitDefinition) -> void:
	for child in %Synergies.get_children():
		%Synergies.remove_child(child)
		child.queue_free()
	for collection in catalog.get_collections_of(definition):
		var title := Label.new()
		title.text = "Synergia: %s" % collection.title
		title.add_theme_color_override(&"font_color", collection.synergies[0].group_color)
		%Synergies.add_child(title)
		var tiers := Label.new()
		tiers.name = collection.title
		tiers.text = "\n".join(collection.synergies.map(CardText.describe_tier))
		tiers.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		%Synergies.add_child(tiers)


func _set_page(page: Control) -> void:
	_gallery.visible = page == _gallery
	_details.visible = page == _details
	_back_button.visible = page == _details
	_deck_button.visible = page == _gallery
	%TestButton.visible = page == _gallery
