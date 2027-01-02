class_name GroundMarker
extends Node2D
## Cień kontaktowy i cienki pierścień drużyny pod stopami. Elipsy składają się z pełnych pikseli
## modelu, więc mają tę samą siatkę co sprite. Pod lewitującą jednostką cień pulsuje.

const PIXEL := 3.0
const SHADOW_ALPHA := 0.3
const CORE_ALPHA := 0.24
const RING_ALPHA := 0.7
## O ile pierścień jest większy od cienia.
const RING_MARGIN := Vector2i(8, 4)
## Zmiana szerokości cienia w kolejnych klatkach lotu: im wyżej model, tym mniejszy cień.
const PULSE: Array[int] = [0, -4, -2, 2]

var ring_color := Color.WHITE:
	set(value):
		ring_color = value
		queue_redraw()
var shadow_size := Vector2i(20, 7)

var _sprite: UnitSprite


func setup(model: UnitModel) -> void:
	_sprite = model.sprite
	if _sprite == null:
		return
	shadow_size = _sprite.shadow_size
	if _sprite.hover > 0:
		_sprite.frame_changed.connect(queue_redraw)


func _draw() -> void:
	var size := shadow_size
	if _sprite and _sprite.hover > 0:
		size.x += PULSE[_sprite.frame % PULSE.size()]
	_draw_ellipse(size, Color(0.0, 0.0, 0.0, SHADOW_ALPHA))
	_draw_ellipse(size - Vector2i(6, 2), Color(0.0, 0.0, 0.0, CORE_ALPHA))
	_draw_ring(shadow_size + RING_MARGIN, Color(ring_color, RING_ALPHA))


## Połowa szerokości elipsy w pikselach w kolejnych wierszach.
static func get_half_widths(size: Vector2i) -> PackedInt32Array:
	var widths := PackedInt32Array()
	for row in size.y:
		var y := (row + 0.5) / (size.y / 2.0) - 1.0
		widths.append(roundi(size.x / 2.0 * sqrt(1.0 - y * y)))
	return widths


func _draw_ellipse(size: Vector2i, color: Color) -> void:
	var widths := get_half_widths(size)
	for row in widths.size():
		_draw_row(row - size.y / 2, -widths[row], widths[row], color)


func _draw_ring(size: Vector2i, color: Color) -> void:
	var widths := get_half_widths(size)
	for row in widths.size():
		var outer_row := row - 1 if row < size.y / 2.0 else row + 1
		var outer := widths[outer_row] if outer_row >= 0 and outer_row < widths.size() else 0
		var inner := mini(outer, widths[row] - 1)
		_draw_row(row - size.y / 2, -widths[row], -inner, color)
		_draw_row(row - size.y / 2, inner, widths[row], color)


func _draw_row(y: int, from_x: int, to_x: int, color: Color) -> void:
	if to_x > from_x:
		draw_rect(Rect2(Vector2(from_x, y) * PIXEL, Vector2(to_x - from_x, 1.0) * PIXEL), color)
