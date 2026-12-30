class_name ForestMap
extends Node2D
## Stawia drzewa, krzewy i głazy z [ForestLayout]. Rysunki leżą pod wspólnym Y-sortem z postacią,
## a kolizje trafiają do dwóch ciał: pnie to małe koła, które postać sama obchodzi, a brzegi mapy
## to gładkie krzywe.

const TRUNK_POINTS := 16


func build(layout: ForestLayout, borders: StaticBody2D) -> void:
	for id in layout.positions.size():
		add_child(_create_sprite(layout, id))
	var trunks := StaticBody2D.new()
	trunks.add_to_group(RoomAlchemist.ROUND_GROUP)
	var shapes: Dictionary[ForestKind, ConvexPolygonShape2D] = {}
	for id in layout.solid_ids:
		var kind := layout.get_kind(id)
		if not shapes.has(kind):
			shapes[kind] = ConvexPolygonShape2D.new()
			shapes[kind].points = IsoGrid.circle_to_polygon(kind.radius, TRUNK_POINTS)
		var trunk := CollisionShape2D.new()
		trunk.shape = shapes[kind]
		trunk.position = layout.positions[id]
		trunks.add_child(trunk)
	add_child(trunks)
	for outline in layout.outlines:
		var border := CollisionPolygon2D.new()
		border.build_mode = CollisionPolygon2D.BUILD_SEGMENTS
		border.polygon = outline
		borders.add_child(border)


func _create_sprite(layout: ForestLayout, id: int) -> Sprite2D:
	var kind := layout.get_kind(id)
	var sprite := Sprite2D.new()
	sprite.texture = kind.get_texture(layout.variants[id])
	sprite.centered = false
	sprite.offset = kind.get_offset()
	sprite.position = layout.positions[id]
	sprite.material = kind.sway
	sprite.self_modulate = Color(Color.WHITE * layout.shades[id], 1.0)
	return sprite
