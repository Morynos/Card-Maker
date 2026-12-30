class_name NightSoundPicker
extends RefCounted
## Losuje, co, skąd i kiedy odzywa się w nocnym lesie. Samym graniem zajmuje się [ForestNightSounds].

## Od początku jednego odgłosu do początku następnego, w sekundach.
const WAIT_MIN := 8.0
const WAIT_MAX := 18.0
## Najkrótsza cisza między odgłosami.
const MIN_SILENCE := 1.0
const PITCH_MIN := 0.88
const PITCH_MAX := 1.12
## Odległość na bok w szerokościach ekranu; wszystko powyżej 0,5 leży już poza kadrem.
const SIDE_MIN := 0.6
const SIDE_MAX := 1.0

var sound: NightSound
var pitch := 1.0
var volume_db := 0.0
## Ujemna to lewa strona, dodatnia prawa.
var side := 0.0

var _sounds: Array[NightSound] = []
var _rng: RandomNumberGenerator


func _init(sounds: Array[NightSound], rng := RandomNumberGenerator.new()) -> void:
	_sounds = sounds
	_rng = rng


## Losuje następny odgłos; ten sam nie trafia się dwa razy z rzędu.
func pick() -> void:
	var others := _sounds.filter(func(other: NightSound) -> bool: return other != sound)
	sound = others[_rng.randi_range(0, others.size() - 1)]
	pitch = _rng.randf_range(PITCH_MIN, PITCH_MAX)
	volume_db = sound.volume_db - _rng.randf_range(0.0, sound.distance_db)
	side = _rng.randf_range(SIDE_MIN, SIDE_MAX) * (1.0 if _rng.randf() < 0.5 else -1.0)


## Ile trwa wylosowany odgłos; niższy gra dłużej.
func get_duration() -> float:
	return sound.stream.get_length() / pitch


## Czas do następnego odgłosu. Zawsze dłuższy niż ten, który właśnie się zaczyna.
func pick_wait() -> float:
	var wait := _rng.randf_range(WAIT_MIN, WAIT_MAX)
	return maxf(wait, get_duration() + MIN_SILENCE) if sound else wait
