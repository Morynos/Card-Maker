class_name UnitSprite
extends AnimatedSprite2D
## Animowany model jednostki razem z tym, jak styka się z ziemią. Sceny zapisuje tools/units.

## Elipsa cienia pod stopami w pikselach modelu.
@export var shadow_size := Vector2i(20, 7)
## Wysokość lotu w pikselach modelu; 0 to jednostka stojąca na ziemi.
@export var hover := 0
