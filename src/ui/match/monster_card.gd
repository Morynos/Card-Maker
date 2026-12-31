class_name MonsterCard
extends Card
## Karta Card Framework rysująca portret jednostki, a bez niego jej kształt.

const HAND_CARD_SIZE := Vector2(112, 156)
const BOARD_CARD_SIZE := Vector2(118, 118)

## Najciekawszy fragment portretu (twarz); wycinek skali 1:1 zachowuje równe piksele.
const PORTRAIT_CENTER := Vector2(70, 54)

var instance: CardInstance
var team := BattleUnit.Team.PLAYER

@onready var _name_label: Label = $NameLabel
@onready var _stats_label: Label = $StatsLabel


func _ready() -> void:
	super._ready()
	var definition := instance.definition
	_name_label.text = definition.display_name
	_stats_label.text = "HP %d  ATK %d\n%s\n%s" % [
		definition.hp, definition.atk, ", ".join(definition.get_races()), definition.trait_id
	]
	set_on_board(false)


## Na planszy karta zmniejsza się do rozmiaru pola i ukrywa statystyki.
func set_on_board(on_board: bool) -> void:
	card_size = BOARD_CARD_SIZE if on_board else HAND_CARD_SIZE
	size = card_size
	_stats_label.visible = not on_board
	queue_redraw()


func _draw() -> void:
	var rect := Rect2(Vector2.ZERO, size)
	draw_rect(rect, Color(0.13, 0.15, 0.2))
	draw_rect(rect.grow(-1.5), UnitView.TEAM_COLORS[team], false, 3.0)
	var is_on_board := not _stats_label.visible
	var portrait := instance.definition.portrait
	if portrait:
		var window := Rect2(6.0, 40.0, size.x - 12.0, 72.0 if is_on_board else 58.0)
		draw_texture_rect_region(portrait, window, Rect2(PORTRAIT_CENTER - window.size / 2.0, window.size))
		return
	var center := Vector2(size.x / 2.0, 76.0 if is_on_board else 68.0)
	var points := UnitShape.get_points(instance.definition.shape, 32.0 if is_on_board else 26.0)
	for i in points.size():
		points[i] += center
	draw_colored_polygon(points, instance.definition.color)
