class_name RecipeRow
extends PanelContainer
## Wiersz Szybkiej produkcji: karta, jej koszt i przycisk warzenia.

signal brew_requested

var brew_button := Button.new()


func _init(recipe: AlchemyRecipe, cost: Dictionary[AlchemyItem, int]) -> void:
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	# Przepuszcza gest przewijania do listy.
	mouse_filter = Control.MOUSE_FILTER_PASS
	var margin := MarginContainer.new()
	for side: String in ["left", "top", "right", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 8)
	margin.mouse_filter = Control.MOUSE_FILTER_PASS
	add_child(margin)
	var box := HBoxContainer.new()
	box.mouse_filter = Control.MOUSE_FILTER_PASS
	margin.add_child(box)

	var texts := VBoxContainer.new()
	texts.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	texts.alignment = BoxContainer.ALIGNMENT_CENTER
	texts.mouse_filter = Control.MOUSE_FILTER_PASS
	box.add_child(texts)
	texts.add_child(_create_label(recipe.result.display_name, 20))
	texts.add_child(_create_label(AlchemyText.describe_items(cost), 15))

	brew_button.text = "Uwarz"
	brew_button.custom_minimum_size = Vector2(120, 64)
	brew_button.focus_mode = Control.FOCUS_NONE
	brew_button.add_theme_font_size_override("font_size", 22)
	brew_button.pressed.connect(brew_requested.emit)
	box.add_child(brew_button)


func _create_label(text: String, font_size: int) -> Label:
	var label := Label.new()
	label.text = text
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_font_size_override("font_size", font_size)
	return label
