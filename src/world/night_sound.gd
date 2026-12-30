class_name NightSound
extends Resource
## Pojedynczy odgłos z nocnego lasu.

@export var stream: AudioStream
## Głośność z najbliższej odległości.
@export var volume_db := -10.0
## O ile najwyżej cichnie, gdy przychodzi z daleka.
@export var distance_db := 8.0
