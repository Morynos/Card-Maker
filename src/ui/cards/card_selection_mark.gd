class_name CardSelectionMark
extends Control
## Złota ramka i znaczek na karcie wybranej do drużyny. Nakłada się na [CardView].

const PIXEL := 4.0
const GOLD := Color("ffd75e")
const LIGHT := Color("fff3b8")
const DARK := Color("2a1a10")
const GREEN := Color("3f9a4a")
## Ptaszek w siatce 9×7 „pikseli”.
const TICK: Array[Vector2] = [
	Vector2(0, 3), Vector2(1, 4), Vector2(2, 5), Vector2(3, 4), Vector2(4, 3), Vector2(5, 2), Vector2(6, 1), Vector2(7, 0),
]


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_preset(PRESET_FULL_RECT)


func _draw() -> void:
	var frame := Rect2(Vector2.ZERO, size)
	draw_rect(frame.grow(-PIXEL * 0.5), DARK, false, PIXEL)
	draw_rect(frame.grow(-PIXEL * 1.5), GOLD, false, PIXEL)
	draw_rect(frame.grow(-PIXEL * 2.5), LIGHT, false, PIXEL)
	var badge := Rect2(Vector2(size.x - PIXEL * 13.0, 0.0), Vector2(13.0, 12.0) * PIXEL)
	draw_rect(badge, DARK)
	draw_rect(badge.grow(-PIXEL), GOLD)
	draw_rect(badge.grow(-PIXEL * 2.0), GREEN)
	for point in TICK:
		var at := badge.position + (point + Vector2(2.5, 3.0)) * PIXEL
		draw_rect(Rect2(at, Vector2(1.0, 2.0) * PIXEL), Color.WHITE)
