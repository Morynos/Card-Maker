class_name RoomPanel
extends Control
## Okienko nad pokojem: tytuł, treść i przycisk zamknięcia. Dotknięcie tła też zamyka.

signal closed

const CARD_SCENE := preload("res://src/ui/match/monster_card.tscn")

var _title: Label
var _content: VBoxContainer
var _close: Button


func _init() -> void:
	var dim := ColorRect.new()
	dim.color = Color(0.03, 0.03, 0.06, 0.6)
	dim.set_anchors_preset(PRESET_FULL_RECT)
	dim.gui_input.connect(_on_dim_input)
	add_child(dim)
	var center := CenterContainer.new()
	center.set_anchors_preset(PRESET_FULL_RECT)
	center.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(center)

	var style := StyleBoxFlat.new()
	style.bg_color = Color("2a1a12")
	style.border_color = Color("a9713f")
	style.set_border_width_all(4)
	style.set_content_margin_all(20)
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", style)
	center.add_child(panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 16)
	panel.add_child(box)

	var header := HBoxContainer.new()
	header.add_theme_constant_override("separation", 32)
	box.add_child(header)
	_title = _label("", 28)
	_title.size_flags_horizontal = SIZE_EXPAND_FILL
	header.add_child(_title)
	_close = _button("Zamknij")
	_close.pressed.connect(close)
	header.add_child(_close)
	_content = VBoxContainer.new()
	_content.add_theme_constant_override("separation", 14)
	box.add_child(_content)
	hide()


func close() -> void:
	hide()
	closed.emit()


func show_deck(cards: Array[CardInstance]) -> void:
	_open("Talia: %s" % AlchemyText.count_cards(cards.size()))
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(860, 420)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_content.add_child(scroll)
	var grid := HFlowContainer.new()
	grid.size_flags_horizontal = SIZE_EXPAND_FILL
	grid.mouse_filter = MOUSE_FILTER_PASS
	grid.add_theme_constant_override("h_separation", 10)
	grid.add_theme_constant_override("v_separation", 10)
	scroll.add_child(grid)
	for instance in cards:
		var slot := Control.new()
		slot.custom_minimum_size = Vector2(112, 156)
		slot.mouse_filter = MOUSE_FILTER_PASS
		grid.add_child(slot)
		var card: MonsterCard = CARD_SCENE.instantiate()
		card.instance = instance
		slot.add_child(card)
		# Podgląd nie należy do żadnego CardContainer, więc nie może reagować na mysz.
		card.mouse_filter = MOUSE_FILTER_IGNORE


func show_supplies(player: PlayerState) -> void:
	_open("Składniki i Papier")
	var grid := GridContainer.new()
	grid.columns = 3
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 12)
	_content.add_child(grid)
	var items: Array[AlchemyItem] = [player.config.paper]
	items.append_array(player.config.ingredients)
	for item in items:
		var button := AlchemyItemButton.new()
		grid.add_child(button)
		button.show_item(item, "%s ×%d" % [item.display_name, player.inventory.get_count(item)])
		button.mouse_filter = MOUSE_FILTER_IGNORE


## Wybór przy drzwiach: walka albo wyprawa po zasoby.
func show_exit(player: PlayerState, on_fight: Callable) -> void:
	_open("Dokąd ruszasz?")
	var message := _label("Wyprawa przynosi Papier i składniki.", 20)
	message.name = "Message"
	message.custom_minimum_size.x = 520
	message.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var fight := _button("Do walki")
	fight.name = "Fight"
	fight.disabled = player.deck.size() == 0
	fight.pressed.connect(on_fight)
	var expedition := _button("Wyprawa")
	expedition.name = "Expedition"
	expedition.pressed.connect(func() -> void:
		message.text = "Wyprawa przyniosła: %s." % AlchemyText.describe_items(player.expedition())
	)
	var row := HBoxContainer.new()
	row.name = "Row"
	row.add_theme_constant_override("separation", 14)
	for button: Button in [fight, expedition]:
		button.size_flags_horizontal = SIZE_EXPAND_FILL
		row.add_child(button)
	_content.add_child(message)
	_content.add_child(row)


## Wybór przy łóżku. [param on_sleep] dostaje porę, do której postać śpi.
func show_sleep(cycle: DayCycle, on_sleep: Callable) -> void:
	_open("Łóżko")
	_close.hide()
	var message := _label("%s. Do kiedy śpisz?" % DayIndicator.describe(cycle), 22)
	message.name = "Message"
	_content.add_child(message)
	var to_night := ["Śpij do kolejnej nocy" if cycle.is_night() else "Śpij do nocy", "Night", DayCycle.Phase.NIGHT]
	var to_morning := ["Śpij do rana", "Morning", DayCycle.Phase.DAY]
	# Najpierw pora, która przyjdzie wcześniej.
	for option: Array in [to_morning, to_night] if cycle.is_night() else [to_night, to_morning]:
		var button := _sleep_button(option[0], option[1])
		button.pressed.connect(func() -> void:
			close()
			on_sleep.call(option[2])
		)
	_sleep_button("Anuluj", "Cancel").pressed.connect(close)


func get_content() -> VBoxContainer:
	return _content


func _open(title: String) -> void:
	_title.text = title
	_close.show()
	for child in _content.get_children():
		_content.remove_child(child)
		child.queue_free()
	show()


func _on_dim_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed:
		close()


func _label(text: String, font_size: int) -> Label:
	var label := Label.new()
	label.text = text
	label.add_theme_font_size_override("font_size", font_size)
	return label


func _sleep_button(text: String, node_name: String) -> Button:
	var button := _button(text)
	button.name = node_name
	button.custom_minimum_size = Vector2(520, 88)
	button.add_theme_font_size_override("font_size", 28)
	_content.add_child(button)
	return button


func _button(text: String) -> Button:
	var button := Button.new()
	button.text = text
	button.custom_minimum_size = Vector2(150, 64)
	button.focus_mode = FOCUS_NONE
	button.add_theme_font_size_override("font_size", 24)
	return button
