class_name DayIndicator
extends PanelContainer
## Pora dnia w rogu ekranu: słońce albo księżyc i „Dzień 1 — Noc”.

const DAY_ICON := preload("res://assets/room/phase_day.png")
const NIGHT_ICON := preload("res://assets/room/phase_night.png")
const ICON_SIZE := 32.0

var icon: TextureRect
var label: Label


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.07, 0.05, 0.1, 0.55)
	style.content_margin_left = 12.0
	style.content_margin_right = 16.0
	style.content_margin_top = 8.0
	style.content_margin_bottom = 8.0
	add_theme_stylebox_override("panel", style)
	var row := HBoxContainer.new()
	row.mouse_filter = MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 10)
	add_child(row)
	icon = TextureRect.new()
	icon.mouse_filter = MOUSE_FILTER_IGNORE
	icon.texture_filter = TEXTURE_FILTER_NEAREST
	icon.custom_minimum_size = Vector2(ICON_SIZE, ICON_SIZE)
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	row.add_child(icon)
	label = Label.new()
	label.add_theme_font_size_override("font_size", 22)
	label.add_theme_color_override("font_color", Color(1.0, 0.95, 0.8))
	row.add_child(label)


func show_cycle(cycle: DayCycle) -> void:
	icon.texture = NIGHT_ICON if cycle.is_night() else DAY_ICON
	label.text = describe(cycle)


static func describe(cycle: DayCycle) -> String:
	return "Dzień %d — %s" % [cycle.day, "Noc" if cycle.is_night() else "Dzień"]
