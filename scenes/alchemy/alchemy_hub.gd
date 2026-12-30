class_name AlchemyHub
extends Control
## Ekran alchemii: kocioł, szybka produkcja i zasoby. Zasady trzyma [PlayerState].

signal fight_requested
signal room_requested

const BOOTSTRAP_SCENE := "res://scenes/bootstrap/bootstrap.tscn"
const CARD_SCENE := preload("res://src/ui/match/monster_card.tscn")

## Trzeba ustawić przed dodaniem do drzewa.
var player: PlayerState

var paper_slot: AlchemyItemButton
var ingredient_slots: Array[AlchemyItemButton] = []
var backpack_buttons: Dictionary[AlchemyItem, AlchemyItemButton] = {}
var recipe_rows: Dictionary[AlchemyRecipe, RecipeRow] = {}

var _item_labels: Dictionary[AlchemyItem, Label] = {}

@onready var tabs: TabContainer = %Tabs
@onready var menu_button: Button = %MenuButton
@onready var room_button: Button = %RoomButton
@onready var brew_button: Button = %BrewButton
@onready var expedition_button: Button = %ExpeditionButton
@onready var fight_button: Button = %FightButton
@onready var message_label: Label = %MessageLabel
@onready var card_preview: Control = %CardPreview
@onready var _deck_label: Label = %DeckLabel


func _ready() -> void:
	tabs.set_tab_title(0, "Kocioł")
	tabs.set_tab_title(1, "Szybka produkcja")
	_create_slots()
	_create_items()
	menu_button.pressed.connect(_on_menu_pressed)
	room_button.pressed.connect(room_requested.emit)
	brew_button.pressed.connect(_on_brew_pressed)
	expedition_button.pressed.connect(_on_expedition_pressed)
	fight_button.pressed.connect(fight_requested.emit)
	player.changed.connect(_refresh)
	_refresh()


func _create_slots() -> void:
	paper_slot = AlchemyItemButton.new()
	paper_slot.pressed.connect(player.take_paper_from_cauldron)
	%PaperSlot.add_child(paper_slot)
	for i in AlchemyConfig.MAX_INGREDIENTS:
		var slot := AlchemyItemButton.new()
		slot.pressed.connect(player.take_ingredient_from_cauldron.bind(i))
		%IngredientSlots.add_child(slot)
		ingredient_slots.append(slot)


func _create_items() -> void:
	var items: Array[AlchemyItem] = [player.config.paper]
	items.append_array(player.config.ingredients)
	for item in items:
		var button := AlchemyItemButton.new()
		button.pressed.connect(player.put_in_cauldron.bind(item))
		%Backpack.add_child(button)
		backpack_buttons[item] = button

		var label := Label.new()
		label.add_theme_font_size_override("font_size", 18)
		label.add_theme_color_override("font_color", item.color)
		%Resources.add_child(label)
		_item_labels[item] = label


func _refresh() -> void:
	_deck_label.text = "Talia: %s" % AlchemyText.count_cards(player.deck.size())
	fight_button.disabled = player.deck.size() == 0
	brew_button.disabled = not player.cauldron.is_ready()
	_show_slot(paper_slot, player.cauldron.paper, "Papier")
	for i in ingredient_slots.size():
		_show_slot(ingredient_slots[i], player.cauldron.slots[i], "Składnik")
	for item in backpack_buttons:
		var count := player.inventory.get_count(item)
		backpack_buttons[item].disabled = count == 0
		backpack_buttons[item].show_item(item, "%s ×%d" % [item.display_name, count])
		_item_labels[item].text = "%s: %d" % [item.display_name, count]
	_refresh_recipes()


func _show_slot(slot: AlchemyItemButton, item: AlchemyItem, empty_caption: String) -> void:
	slot.disabled = item == null
	slot.show_item(item, item.display_name if item else empty_caption)


func _refresh_recipes() -> void:
	%NoRecipesLabel.visible = player.discovered_recipes.is_empty()
	for recipe in player.discovered_recipes:
		if not recipe_rows.has(recipe):
			var row := RecipeRow.new(recipe, player.get_cost(recipe))
			row.brew_requested.connect(_on_quick_brew_requested.bind(recipe))
			%Recipes.add_child(row)
			recipe_rows[recipe] = row
		recipe_rows[recipe].brew_button.disabled = not player.can_quick_brew(recipe)


func _on_menu_pressed() -> void:
	get_tree().change_scene_to_file(BOOTSTRAP_SCENE)


func _on_brew_pressed() -> void:
	_show_brew(player.brew())


func _on_quick_brew_requested(recipe: AlchemyRecipe) -> void:
	_show_brew(player.quick_brew(recipe))


func _on_expedition_pressed() -> void:
	_clear_preview()
	message_label.text = (
		"Wyprawa przyniosła: %s." % AlchemyText.describe_items(player.expedition())
	)


func _show_brew(result: BrewResult) -> void:
	if result == null:
		return
	_clear_preview()
	message_label.text = AlchemyText.describe_brew(result)
	var card: MonsterCard = CARD_SCENE.instantiate()
	card.instance = result.card
	card_preview.add_child(card)
	# Podgląd nie należy do żadnego CardContainer, więc nie może reagować na mysz.
	card.mouse_filter = Control.MOUSE_FILTER_IGNORE


func _clear_preview() -> void:
	for card in card_preview.get_children():
		card_preview.remove_child(card)
		card.queue_free()
