class_name UnitStatus
extends Node2D
## Pasek HP w kolorze drużyny i mana pod stopami, a przy głowie ikonki osłabień albo serce uroku.

const BAR_HEIGHT := 12.0
const BAR_TOP := 9.0
const MANA_HEIGHT := 3.0
const PIXEL := 3.0
const BACK_COLOR := Color("0d0f18")
const LOST_COLOR := Color("fff1c4")
const MANA_COLOR := Color("b9a8ff")
const DROP_TIME := 0.25
const LOST_DELAY := 0.2
const ICONS: Dictionary[SynergyDefinition.Stat, Texture2D] = {
	SynergyDefinition.Stat.DEF: preload("res://assets/units/effects/debuff_def.png"),
	SynergyDefinition.Stat.ATK: preload("res://assets/units/effects/debuff_atk.png"),
}
const HEART := preload("res://assets/units/effects/heart.png")
const ICON_SCALE := 2.0
const ICON_DISTANCE := 46.0

var color := Color.WHITE
## Szersza u ogromnych jednostek.
var bar_width := 78.0
## Pokazywana część HP; dogania prawdziwą płynnie.
var ratio := 1.0
var mana_ratio := 0.0
var debuffs: Array[SynergyDefinition.Stat] = []
var is_charmed := false
## Wysokość czubka głowy i strona (-1 lub 1), po której wiszą ikonki.
var icon_height := 0.0
var icon_side := 1.0

var _lost_ratio := 1.0
var _time := 0.0
var _tween: Tween


func drop_to(new_ratio: float) -> void:
	if _tween:
		_tween.kill()
	_tween = create_tween().set_parallel()
	_tween.tween_property(self, ^"ratio", new_ratio, DROP_TIME) \
		.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_tween.tween_property(self, ^"_lost_ratio", new_ratio, DROP_TIME).set_delay(LOST_DELAY)


func _process(delta: float) -> void:
	_time += delta
	queue_redraw()


func _draw() -> void:
	var bar := Rect2(-bar_width / 2.0, BAR_TOP, bar_width, BAR_HEIGHT)
	draw_rect(bar.grow(PIXEL), BACK_COLOR)
	_draw_part(bar, _lost_ratio, LOST_COLOR)
	_draw_part(bar, ratio, color)
	# Połysk na górnej krawędzi, jak na przyciskach i ramkach kart.
	_draw_part(Rect2(bar.position, Vector2(bar.size.x, PIXEL)), ratio, color.lightened(0.45))
	var mana := Rect2(bar.position + Vector2(0.0, bar.size.y + PIXEL), Vector2(bar.size.x, MANA_HEIGHT))
	draw_rect(mana.grow_individual(PIXEL, 0.0, PIXEL, PIXEL), BACK_COLOR)
	_draw_part(mana, mana_ratio, MANA_COLOR)
	_draw_icons()


func _draw_part(bar: Rect2, part: float, part_color: Color) -> void:
	draw_rect(Rect2(bar.position, Vector2(bar.size.x * clampf(part, 0.0, 1.0), bar.size.y)), part_color)


func _draw_icons() -> void:
	var icons: Array[Texture2D] = []
	if is_charmed:
		icons.append(HEART)
	else:
		for stat in debuffs:
			icons.append(ICONS[stat])
	var icon_scale := ICON_SCALE + 1.0 if is_charmed else ICON_SCALE
	# Kolumna obok głowy, od strony pleców: nad głową zasłaniałaby stopy i pasek rzędu wyżej.
	var y := -icon_height + roundf(sin(_time * 4.0) * 1.5) * 2.0
	for icon in icons:
		var icon_size := icon.get_size() * icon_scale
		var x := icon_side * ICON_DISTANCE - icon_size.x / 2.0
		draw_texture_rect(icon, Rect2(Vector2(x, y), icon_size), false)
		y += icon_size.y + PIXEL
