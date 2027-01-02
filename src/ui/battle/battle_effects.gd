class_name BattleEffects
extends RefCounted
## Krótkie efekty na planszy: rozbłyski cząsteczek, serduszka i unoszące się napisy.
## Każdy efekt jest dzieckiem planszy i sam się usuwa.

const FONT := preload("res://assets/fonts/jersey_10.ttf")
const HEART := preload("res://assets/units/effects/heart.png")
const ICE_SHARD := preload("res://assets/units/effects/ice_shard.png")
const TEXT_COLOR_OUTLINE := Color("180d18")
const Z_PARTICLES := 2
const Z_TEXT := 4


## Kwadratowe „piksele” rozpryskujące się z punktu.
static func burst(parent: Node, at: Vector2, color: Color, amount: int, power := 1.0) -> CPUParticles2D:
	var particles := _create_burst(parent, at, amount, 0.4)
	particles.gravity = Vector2(0.0, 260.0)
	particles.initial_velocity_min = 60.0 * power
	particles.initial_velocity_max = 170.0 * power
	particles.scale_amount_min = 3.0
	particles.scale_amount_max = 8.0
	particles.color_ramp = _create_fade(color.lightened(0.5), color)
	return particles


## Rozbłysk uroku: różowe i fioletowe iskry oraz serca.
static func charm(parent: Node, at: Vector2) -> void:
	burst(parent, at, Color("ff6fc4"), 14, 1.5)
	burst(parent, at, Color("9a50f0"), 14, 1.8)
	var hearts := _create_burst(parent, at, 12, 1.1)
	hearts.texture = HEART
	hearts.gravity = Vector2(0.0, -70.0)
	hearts.initial_velocity_min = 70.0
	hearts.initial_velocity_max = 150.0
	hearts.damping_min = 60.0
	hearts.damping_max = 90.0
	hearts.scale_amount_min = 2.0
	hearts.scale_amount_max = 3.0
	hearts.color_ramp = _create_fade(Color.WHITE, Color.WHITE)
	var ring := FlashRing.new()
	ring.position = at
	ring.z_index = Z_PARTICLES
	parent.add_child(ring)


## Pękający lód: odłamki spadają na boki, a nad nimi unosi się szron.
static func shatter(parent: Node, at: Vector2) -> void:
	var shards := _create_burst(parent, at, 16, 0.6)
	shards.texture = ICE_SHARD
	shards.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	shards.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	shards.emission_rect_extents = Vector2(42.0, 54.0)
	shards.gravity = Vector2(0.0, 620.0)
	shards.initial_velocity_min = 90.0
	shards.initial_velocity_max = 210.0
	shards.angle_max = 360.0
	shards.angular_velocity_min = -360.0
	shards.angular_velocity_max = 360.0
	shards.scale_amount_min = 2.0
	shards.scale_amount_max = 4.0
	shards.color_ramp = _create_fade(Color.WHITE, Color.WHITE)
	burst(parent, at, Color("a8ecff"), 12, 1.2)


## Drobinki szronu krążące wokół bryły lodu o wysokości [param height].
static func create_frost(height: float) -> CPUParticles2D:
	var frost := CPUParticles2D.new()
	frost.position.y = -height * 0.45
	frost.z_index = Z_PARTICLES
	frost.amount = 10
	frost.lifetime = 1.2
	frost.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	frost.emission_rect_extents = Vector2(58.0, height * 0.45)
	frost.direction = Vector2.UP
	frost.spread = 60.0
	frost.gravity = Vector2(0.0, 14.0)
	frost.initial_velocity_min = 8.0
	frost.initial_velocity_max = 26.0
	frost.scale_amount_min = 3.0
	frost.scale_amount_max = 6.0
	frost.color_ramp = _create_fade(Color.WHITE, Color("9fe6ff"))
	return frost


## Stały, rzadki strumień serc nad przejętą jednostką.
static func create_hearts(height: float) -> CPUParticles2D:
	var hearts := CPUParticles2D.new()
	hearts.position.y = height
	hearts.z_index = Z_PARTICLES
	hearts.amount = 4
	hearts.lifetime = 1.4
	hearts.texture = HEART
	hearts.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	hearts.emission_rect_extents = Vector2(34.0, 30.0)
	hearts.direction = Vector2.UP
	hearts.spread = 20.0
	hearts.gravity = Vector2.ZERO
	hearts.initial_velocity_min = 24.0
	hearts.initial_velocity_max = 40.0
	hearts.scale_amount_min = 1.0
	hearts.scale_amount_max = 2.0
	hearts.color_ramp = _create_fade(Color.WHITE, Color.WHITE)
	return hearts


static func float_text(
	parent: Node, at: Vector2, text: String, color: Color, font_size: int, time := 0.75
) -> void:
	var label := Label.new()
	label.text = text
	label.add_theme_font_override(&"font", FONT)
	label.add_theme_font_size_override(&"font_size", font_size)
	label.add_theme_color_override(&"font_color", color)
	label.add_theme_color_override(&"font_outline_color", TEXT_COLOR_OUTLINE)
	label.add_theme_constant_override(&"outline_size", 10)
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label.z_index = Z_TEXT
	parent.add_child(label)
	label.size = label.get_minimum_size()
	label.pivot_offset = label.size / 2.0
	label.position = at - label.size / 2.0
	label.scale = Vector2(0.4, 0.4)
	var tween := label.create_tween()
	tween.tween_property(label, ^"scale", Vector2.ONE, 0.14).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tween.parallel().tween_property(label, ^"position:y", label.position.y - 46.0, time) \
		.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.parallel().tween_property(label, ^"modulate:a", 0.0, time * 0.35).set_delay(time * 0.65)
	tween.tween_callback(label.queue_free)


static func _create_burst(parent: Node, at: Vector2, amount: int, lifetime: float) -> CPUParticles2D:
	var particles := CPUParticles2D.new()
	particles.position = at
	particles.z_index = Z_PARTICLES
	particles.one_shot = true
	particles.explosiveness = 0.95
	particles.amount = amount
	particles.lifetime = lifetime
	particles.spread = 180.0
	particles.finished.connect(particles.queue_free)
	parent.add_child(particles)
	return particles


static func _create_fade(from: Color, to: Color) -> Gradient:
	var gradient := Gradient.new()
	gradient.set_color(0, from)
	gradient.set_color(1, Color(to, 0.0))
	gradient.add_point(0.6, to)
	return gradient


## Rozchodzący się pierścień uroku.
class FlashRing:
	extends Node2D

	const TIME := 0.5
	var progress := 0.0

	func _ready() -> void:
		var tween := create_tween()
		tween.tween_property(self, ^"progress", 1.0, TIME).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tween.tween_callback(queue_free)

	func _process(_delta: float) -> void:
		queue_redraw()

	func _draw() -> void:
		var fade := 1.0 - progress
		draw_circle(Vector2.ZERO, 30.0 + 40.0 * progress, Color(1.0, 0.44, 0.77, 0.45 * fade))
		draw_arc(Vector2.ZERO, 24.0 + 80.0 * progress, 0.0, TAU, 24, Color(0.72, 0.4, 1.0, fade), 9.0 * fade + 1.0)
