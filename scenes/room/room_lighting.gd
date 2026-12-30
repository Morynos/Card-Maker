class_name RoomLighting
extends CanvasModulate
## Oświetlenie miejsca zależne od pory dnia: ambient, niebo za oknami i siła każdego [RoomGlow].

@export var day_color := Color.WHITE
@export var night_color := Color.WHITE
@export var day_sky := Color.WHITE
@export var night_sky := Color.BLACK
@export var sky: ColorRect


func apply(is_night: bool) -> void:
	color = night_color if is_night else day_color
	sky.color = night_sky if is_night else day_sky
	for glow: RoomGlow in owner.find_children("*", "RoomGlow", true, false):
		glow.is_night = is_night
