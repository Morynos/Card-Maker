class_name AlchemyItemButton
extends Button
## Placeholder zasobu w plecaku albo slotu kotła: kolorowe koło z podpisem.

const RADIUS := 26.0

var _item: AlchemyItem
var _caption := Label.new()


func _init() -> void:
	custom_minimum_size = Vector2(120, 112)
	focus_mode = Control.FOCUS_NONE
	_caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_caption.add_theme_font_size_override("font_size", 18)
	_caption.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_caption)
	_caption.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_caption.offset_top = -36.0


## [param item] równe null oznacza pusty slot.
func show_item(item: AlchemyItem, caption: String) -> void:
	_item = item
	_caption.text = caption
	queue_redraw()


func _draw() -> void:
	var center := Vector2(size.x / 2.0, 42.0)
	if _item == null:
		draw_arc(center, RADIUS, 0.0, TAU, 32, Color(1, 1, 1, 0.25), 3.0, true)
		return
	draw_circle(center, RADIUS, Color(_item.color, 0.3 if disabled else 1.0))
