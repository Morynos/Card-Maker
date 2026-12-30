class_name ForestNightSounds
extends AudioStreamPlayer2D
## Losowe odgłosy z ciemności: raz z lewej, raz z prawej strony lasu, nigdy dwa naraz.
##
## Węzeł leży poza światem gry, więc słuchaczem jest środek ekranu, a stronę daje samo
## przesunięcie w bok. Panorama nie potrzebuje osobnej szyny audio.

@export var sounds: Array[NightSound] = []

var is_active := false
var picker: NightSoundPicker

var _wait := 0.0
var _tween: Tween


func _ready() -> void:
	picker = NightSoundPicker.new(sounds)
	set_process(false)


func _process(delta: float) -> void:
	_wait -= delta
	if _wait <= 0.0:
		_play_next()


func start() -> void:
	if is_active:
		return
	is_active = true
	_wait = picker.pick_wait()
	set_process(true)


## Kończy losowanie, a odgłos, który jeszcze trwa, płynnie wycisza.
func fade_out(time: float) -> void:
	is_active = false
	set_process(false)
	if not playing:
		return
	_kill_tween()
	_tween = create_tween()
	_tween.tween_property(self, ^"volume_linear", 0.0, time)
	_tween.tween_callback(stop)


func _play_next() -> void:
	_kill_tween()
	picker.pick()
	stream = picker.sound.stream
	pitch_scale = picker.pitch
	volume_db = picker.volume_db
	var screen := get_viewport_rect()
	global_position = screen.get_center() + Vector2(screen.size.x * picker.side, 0.0)
	play()
	_wait = picker.pick_wait()


func _kill_tween() -> void:
	if _tween:
		_tween.kill()
