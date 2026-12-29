class_name UnitShape
extends RefCounted
## Wielokąty placeholderów wspólne dla kart i jednostek na planszy.


static func get_points(shape: UnitDefinition.Shape, radius: float) -> PackedVector2Array:
	match shape:
		UnitDefinition.Shape.SQUARE:
			return _regular_polygon(4, PI / 4.0, radius)
		UnitDefinition.Shape.TRIANGLE:
			return _regular_polygon(3, -PI / 2.0, radius)
		UnitDefinition.Shape.DIAMOND:
			return _regular_polygon(4, 0.0, radius)
		_:
			return _regular_polygon(24, 0.0, radius)


static func _regular_polygon(
	sides: int, start_angle: float, radius: float
) -> PackedVector2Array:
	var points := PackedVector2Array()
	for i in sides:
		points.append(Vector2.from_angle(start_angle + TAU * i / sides) * radius)
	return points
