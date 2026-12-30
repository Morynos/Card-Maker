class_name ForestLayout
extends Resource
## Mapa lasu: co gdzie rośnie i dokąd można dojść. Zapisuje ją tools/forest/generate_forest.py
## razem z podłożem, więc cienie i ścieżki na obrazku zgadzają się z obiektami.
##
## Pozycje są w pikselach świata, a (0, 0) to lewy górny róg mapy.

@export var size: Vector2
@export var kinds: Array[ForestKind] = []
@export var positions := PackedVector2Array()
## Indeks w [member kinds] dla każdej pozycji.
@export var kind_ids := PackedInt32Array()
## Obrót rysunku dla każdej pozycji.
@export var variants := PackedInt32Array()
## Jasność: im głębiej w lesie, tym ciemniej.
@export var shades := PackedFloat32Array()
## Obiekty stojące wśród ścieżek, które mają własną kolizję; resztę zatrzymuje granica.
@export var solid_ids := PackedInt32Array()
## Gładkie granice chodzenia: pierwsza otacza całą mapę, następne to gęstwiny w jej środku.
@export var outlines: Array[PackedVector2Array] = []
## Miejsca, w których słońce przebija się przez korony.
@export var sun_spots := PackedVector2Array()


func get_kind(id: int) -> ForestKind:
	return kinds[kind_ids[id]]


## Czy punkt leży na ścieżce lub polanie, a nie w gęstwinie.
func is_open_ground(point: Vector2) -> bool:
	if not Geometry2D.is_point_in_polygon(point, outlines[0]):
		return false
	for i in range(1, outlines.size()):
		if Geometry2D.is_point_in_polygon(point, outlines[i]):
			return false
	return true
