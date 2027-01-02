class_name DeckCardTile
extends VBoxContainer
## Karta na ekranie budowania talii: portret z nazwą i statystykami oraz przyciski „−” i „+”
## z liczbą kopii między nimi.

signal add_requested
signal remove_requested

const WIDTH := 156.0
const PICTURE_SIZE := Vector2(WIDTH, 176)
const BUTTON_SIZE := Vector2(54, 64)
const FONT := HandCard.FONT
const PIXEL := 3.0

var definition: UnitDefinition
var add_button := Button.new()
var remove_button := Button.new()
var count_label := Label.new()

var _picture := Control.new()
var _count := 0
var _tap := TapArea.new()


func setup(p_definition: UnitDefinition) -> void:
	definition = p_definition
	name = definition.id
	mouse_filter = MOUSE_FILTER_PASS
	add_theme_constant_override(&"separation", 0)
	_picture.custom_minimum_size = PICTURE_SIZE
	_picture.texture_filter = TEXTURE_FILTER_NEAREST
	_picture.mouse_filter = MOUSE_FILTER_PASS
	_picture.draw.connect(_draw_picture)
	_picture.gui_input.connect(_on_picture_input)
	add_child(_picture)
	var row := HBoxContainer.new()
	row.mouse_filter = MOUSE_FILTER_PASS
	row.add_theme_constant_override(&"separation", 0)
	add_child(row)
	_add_button(row, remove_button, "−", remove_requested)
	count_label.size_flags_horizontal = SIZE_EXPAND_FILL
	count_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	count_label.add_theme_font_size_override(&"font_size", 44)
	row.add_child(count_label)
	_add_button(row, add_button, "+", add_requested)
	show_count(0, true)


func show_count(count: int, can_add: bool) -> void:
	_count = count
	count_label.text = str(count)
	count_label.modulate = Color("f6cf5e") if count > 0 else Color("7b7f92")
	remove_button.disabled = count == 0
	add_button.disabled = not can_add
	_picture.queue_redraw()


## Szerokie marginesy z motywu zabrałyby miejsce na dwucyfrową liczbę kopii.
func _ready() -> void:
	for button: Button in [remove_button, add_button]:
		for state: StringName in [&"normal", &"hover", &"pressed", &"disabled"]:
			var box := button.get_theme_stylebox(state).duplicate()
			box.content_margin_left = 0.0
			box.content_margin_right = 0.0
			button.add_theme_stylebox_override(state, box)


func _notification(what: int) -> void:
	if what == NOTIFICATION_SCROLL_BEGIN:
		_tap.cancel()


func _add_button(row: Control, button: Button, text: String, request: Signal) -> void:
	button.text = text
	button.custom_minimum_size = BUTTON_SIZE
	button.focus_mode = FOCUS_NONE
	button.mouse_filter = MOUSE_FILTER_PASS
	button.add_theme_font_size_override(&"font_size", 44)
	button.pressed.connect(request.emit)
	row.add_child(button)


## Dotknięcie obrazka to szybkie „+”.
func _on_picture_input(event: InputEvent) -> void:
	if _tap.is_tap(event):
		add_requested.emit()


func _draw_picture() -> void:
	var rect := Rect2(Vector2.ZERO, PICTURE_SIZE)
	_picture.draw_rect(rect, Color("07090f"))
	_picture.draw_rect(rect.grow(-PIXEL), HandCard.GOLD if _count > 0 else CardText.RARITY_COLORS[definition.rarity].darkened(0.25))
	_picture.draw_rect(rect.grow(-PIXEL * 2.0), HandCard.BACK)
	# Portret w skali 1:1, bez dolnego brzegu, na którym leży wstęga z nazwą.
	var window := Rect2(PIXEL * 2.0, PIXEL * 2.0, 144.0, 114.0)
	_picture.draw_texture_rect_region(definition.portrait, window, Rect2(Vector2.ZERO, window.size))
	var ribbon := Rect2(window.position.x, window.end.y, window.size.x, 24.0)
	_picture.draw_rect(ribbon, CardText.RARITY_COLORS[definition.rarity].lightened(0.35))
	_picture.draw_string(FONT, ribbon.position + Vector2(0.0, 19.0), definition.display_name, HORIZONTAL_ALIGNMENT_CENTER, ribbon.size.x, HandCard.fit(definition.display_name, 20, ribbon.size.x), HandCard.INK)
	var stats := "HP %d  ATK %d  DEF %d" % [definition.hp, definition.atk, definition.defense]
	_picture.draw_string(FONT, Vector2(window.position.x, ribbon.end.y + 19.0), stats, HORIZONTAL_ALIGNMENT_CENTER, ribbon.size.x, 16, HandCard.TEXT)
