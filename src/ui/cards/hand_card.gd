class_name HandCard
extends Control
## Mała karta na pasku ręki: portret, nazwa, klasy i statystyki. Wybrana wysuwa się w górę.

signal pressed

const FONT := preload("res://assets/fonts/jersey_10.ttf")
const CARD_SIZE := Vector2(138, 180)
const PIXEL := 3.0
const RAISE := 12.0
const BACK := Color("141a2a")
const PAPER := Color("e8d3a0")
const INK := Color("48202a")
const TEXT := Color("fdebbd")
const MUTED := Color("a9b0c4")
const GOLD := Color("ffd75e")
const PORTRAIT_SIZE := Vector2(126, 84)

var card: CardInstance
var is_selected := false:
	set(value):
		is_selected = value
		queue_redraw()

var _tap := TapArea.new()


func setup(p_card: CardInstance) -> void:
	card = p_card
	custom_minimum_size = CARD_SIZE + Vector2(0.0, RAISE)
	texture_filter = TEXTURE_FILTER_NEAREST
	# Lista pod palcem dalej się przewija.
	mouse_filter = MOUSE_FILTER_PASS


func _gui_input(event: InputEvent) -> void:
	if _tap.is_tap(event):
		pressed.emit()


func _notification(what: int) -> void:
	if what == NOTIFICATION_SCROLL_BEGIN:
		_tap.cancel()


func _draw() -> void:
	var definition := card.definition
	var rect := Rect2(Vector2(0.0, 0.0 if is_selected else RAISE), CARD_SIZE)
	var frame := GOLD if is_selected else CardText.RARITY_COLORS[definition.rarity]
	draw_rect(rect, Color("07090f"))
	draw_rect(rect.grow(-PIXEL), frame)
	draw_rect(rect.grow(-PIXEL * 2.0), BACK)
	var window := Rect2(rect.position + Vector2.ONE * PIXEL * 2.0, PORTRAIT_SIZE)
	var tint := Color("c9b8ff") if card.is_spectral else Color.WHITE
	if definition.portrait:
		draw_texture_rect_region(definition.portrait, window, Rect2(MonsterCard.PORTRAIT_CENTER - PORTRAIT_SIZE / 2.0, PORTRAIT_SIZE), tint)
	else:
		var points := UnitShape.get_points(definition.shape, 30.0)
		for i in points.size():
			points[i] += window.get_center()
		draw_colored_polygon(points, definition.color)
	var banner := Rect2(window.position + Vector2(0.0, PORTRAIT_SIZE.y), Vector2(PORTRAIT_SIZE.x, 24.0))
	draw_rect(banner, PAPER)
	_draw_line(definition.display_name, banner.position.y + 18.0, fit(definition.display_name, 20), INK)
	var classes := CardText.describe_classes(definition)
	_draw_line(classes, banner.end.y + 17.0, fit(classes, 16), MUTED)
	var stats := [["HP", definition.hp], ["ATK", definition.atk], ["DEF", definition.defense]]
	var width := PORTRAIT_SIZE.x / stats.size()
	for i in stats.size():
		var left := window.position.x + width * i
		draw_string(FONT, Vector2(left, banner.end.y + 33.0), stats[i][0], HORIZONTAL_ALIGNMENT_CENTER, width, 16, MUTED)
		draw_string(FONT, Vector2(left, banner.end.y + 53.0), str(stats[i][1]), HORIZONTAL_ALIGNMENT_CENTER, width, 24, TEXT)


func _draw_line(text: String, y: float, font_size: int, color: Color) -> void:
	draw_string(FONT, Vector2(PIXEL * 2.0, y), text, HORIZONTAL_ALIGNMENT_CENTER, PORTRAIT_SIZE.x, font_size, color)


## Największy rozmiar do [param font_size], przy którym tekst mieści się w [param width].
static func fit(text: String, font_size: int, width := PORTRAIT_SIZE.x) -> int:
	while font_size > 10 and FONT.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x > width - 4.0:
		font_size -= 1
	return font_size
