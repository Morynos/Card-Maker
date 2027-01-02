class_name FusionVortex
extends Node2D
## Czarno-fioletowy wir, który wciąga łączące się jednostki, a na końcu rozbłyskuje i wypuszcza
## z siebie tę, którą stworzyły. Początek układu to środek wiru.

## Chwila błysku: wszystkie jednostki są już w środku.
const PULL_TIME := 1.1
const FADE_TIME := 0.35
## Cała fuzja, razem z lądowaniem nowej jednostki.
const DURATION := PULL_TIME + UnitView.POP_TIME + 0.25
const ARMS := 5
const PIXEL := 6.0
const COLORS: Array[Color] = [Color("0b0612"), Color("2a1046"), Color("5a2496"), Color("a45cf4")]
const RADIUS := 150.0

var _time := 0.0
var _strength := 0.0
var _flash := 0.0
var _swirl := CPUParticles2D.new()


## Wciąga [param members] i w chwili błysku pokazuje [param fused].
func play(members: Array[UnitView], fused: UnitView) -> void:
	for i in members.size():
		members[i].be_absorbed(position, PULL_TIME * (0.82 + 0.03 * i))
	var tween := create_tween()
	tween.tween_property(self, ^"_strength", 1.0, PULL_TIME * 0.5).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.tween_interval(PULL_TIME * 0.5)
	tween.tween_callback(_burst.bind(fused))
	tween.tween_property(self, ^"_strength", 0.0, FADE_TIME)
	tween.parallel().tween_property(self, ^"_flash", 0.0, FADE_TIME)
	tween.tween_callback(queue_free)


func _ready() -> void:
	z_index = BattleEffects.Z_PARTICLES
	_swirl.amount = 70
	_swirl.lifetime = 0.7
	_swirl.emission_shape = CPUParticles2D.EMISSION_SHAPE_SPHERE_SURFACE
	_swirl.emission_sphere_radius = RADIUS * 1.25
	_swirl.gravity = Vector2.ZERO
	# Cząsteczki krążą i spadają do środka.
	_swirl.orbit_velocity_min = 0.9
	_swirl.orbit_velocity_max = 1.3
	_swirl.radial_accel_min = -720.0
	_swirl.radial_accel_max = -520.0
	_swirl.scale_amount_min = 5.0
	_swirl.scale_amount_max = 12.0
	_swirl.color_ramp = BattleEffects.create_fade(COLORS[3], COLORS[0])
	add_child(_swirl)


func _process(delta: float) -> void:
	_time += delta
	queue_redraw()


## Spiralne ramiona z kwadratów na siatce, żeby wir pasował do pikselowych modeli.
func _draw() -> void:
	for arm in ARMS:
		for i in 26:
			var part := i / 26.0
			var angle := TAU * arm / ARMS + part * 3.6 - _time * 9.0
			var point := Vector2.from_angle(angle) * RADIUS * part * _strength * Vector2(1.0, 0.72)
			var size := PIXEL * roundf(lerpf(7.0, 1.0, part))
			var color := COLORS[mini(int(part * COLORS.size()), COLORS.size() - 1)]
			_draw_block(point, size * _strength, Color(color, 0.95 - part * 0.35))
	if _flash > 0.0:
		for i in 4:
			var radius := RADIUS * (1.35 - 0.3 * i) * (1.3 - 0.3 * _flash)
			draw_circle(Vector2.ZERO, radius, Color(COLORS[3].lightened(0.3 * i), 0.3 * _flash))


func _draw_block(center: Vector2, size: float, color: Color) -> void:
	draw_rect(Rect2((center / PIXEL).round() * PIXEL - Vector2.ONE * size / 2.0, Vector2.ONE * size), color)


func _burst(fused: UnitView) -> void:
	_swirl.emitting = false
	_flash = 1.0
	BattleEffects.burst(get_parent(), position, COLORS[3], 34, 2.8)
	BattleEffects.burst(get_parent(), position, COLORS[1], 34, 2.2)
	if fused.is_waiting:
		fused.pop_in()
	fused.model.flash(Color("d8b0ff"), 0.5)
	BattleEffects.float_text(
		get_parent(), fused.position + Vector2(0.0, -fused.unit.definition.model_height * 0.55),
		"%s!" % fused.unit.definition.display_name.to_upper(), Color("d8b0ff"), 64, 1.4
	)
