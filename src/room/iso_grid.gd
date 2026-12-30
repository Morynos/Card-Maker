class_name IsoGrid
extends RefCounted
## Przeliczenia między kaflami podłogi a pikselami pokoju (izometria 2:1).
##
## Kafel (0, 0) to tylny róg pokoju; x rośnie w prawo-dół ekranu, y w lewo-dół.
## Te same stałe ma tools/room/generate_room.py.

const HALF_TILE := Vector2(24.0, 12.0)


static func to_screen(tile: Vector2) -> Vector2:
	return Vector2(tile.x - tile.y, tile.x + tile.y) * HALF_TILE


static func to_tile(point: Vector2) -> Vector2:
	var p := point / HALF_TILE
	return Vector2(p.y + p.x, p.y - p.x) / 2.0


## Obrys prostokąta z kafli w pikselach.
static func rect_to_polygon(rect: Rect2) -> PackedVector2Array:
	return PackedVector2Array([
		to_screen(rect.position),
		to_screen(Vector2(rect.end.x, rect.position.y)),
		to_screen(rect.end),
		to_screen(Vector2(rect.position.x, rect.end.y)),
	])


## Obrys prostokąta z kafli z zaokrąglonymi rogami, w pikselach. Nieparzysta liczba punktów
## daje wierzchołek na środku rogu; płaski odcinek zatrzymywałby postać idącą prosto na róg.
static func rounded_rect_to_polygon(rect: Rect2, radius: float, points_per_corner := 7) -> PackedVector2Array:
	var polygon := PackedVector2Array()
	var r := minf(radius, minf(rect.size.x, rect.size.y) / 2.0)
	var inner := rect.grow(-r)
	var centers: Array[Vector2] = [
		inner.end, Vector2(inner.position.x, inner.end.y), inner.position, Vector2(inner.end.x, inner.position.y),
	]
	for corner in 4:
		for i in points_per_corner:
			var angle := PI / 2.0 * (corner + float(i) / (points_per_corner - 1))
			polygon.append(to_screen(centers[corner] + Vector2.from_angle(angle) * r))
	return polygon


## Okrąg na podłodze widziany jako elipsa 2:1.
static func circle_to_polygon(radius: float, points := 16) -> PackedVector2Array:
	var polygon := PackedVector2Array()
	for i in points:
		polygon.append(to_screen(Vector2.from_angle(TAU * i / points) * radius))
	return polygon


## Kierunek na podłodze: znosi skrót perspektywy, żeby wybrać jeden z 8 kierunków postaci.
static func ground_direction(screen_vector: Vector2) -> Vector2:
	return Vector2(screen_vector.x, screen_vector.y * HALF_TILE.x / HALF_TILE.y)


## Normalna ściany na podłodze (w kaflach) dla normalnej [param screen_normal] z ekranu.
static func to_ground_normal(screen_normal: Vector2) -> Vector2:
	var n := screen_normal * HALF_TILE
	return Vector2(n.x + n.y, n.y - n.x).normalized()
