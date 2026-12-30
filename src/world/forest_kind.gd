class_name ForestKind
extends Resource
## Rodzaj obiektu w lesie: rysunek ze SpriteKilna w kilku obrotach, pień i kołysanie.

const VARIANTS: Array[StringName] = [&"idle_s", &"idle_e", &"idle_n", &"idle_w"]

@export var frames: SpriteFrames
## Atlas ze SpriteKilna; stąd bierze się pivot u podstawy.
@export var sheet: JSON
## Promień kolizji przy ziemi w kaflach; zero oznacza, że przez obiekt się przechodzi.
@export var radius := 0.0
## Kołysanie korony; głazy i pieńki go nie mają.
@export var sway: ShaderMaterial


func get_texture(variant: int) -> Texture2D:
	return frames.get_frame_texture(VARIANTS[variant % VARIANTS.size()], 0)


## Przesunięcie rysunku, przy którym podstawa obiektu leży w jego pozycji.
func get_offset() -> Vector2:
	var pivot: Dictionary = sheet.data["spritekiln"]["pivot"]
	return -Vector2(pivot["x"], pivot["y"]).round()
