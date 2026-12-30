class_name DayCycle
extends RefCounted
## Pora dnia i licznik dni. Trzyma je [PlayerState], więc przeżywają zmianę ekranu.
##
## To nie jest autoload: aktualizacja gry przychodzi jako paczka .pck wczytywana już po starcie,
## a wtedy nowy autoload z project.godot nie powstaje.

## Zmieniła się pora albo dzień.
signal changed

enum Phase { DAY, NIGHT }

## Numer dnia, od 1. Noc należy do dnia, po którym zapada.
var day := 1
var phase := Phase.DAY


func is_night() -> bool:
	return phase == Phase.NIGHT


## Przeskakuje do najbliższego początku pory [param target]. Tylko noc po dniu wypada tego samego
## dnia; każda inna para przechodzi przez poranek, czyli dodaje dzień.
func advance_to(target: Phase) -> void:
	if not (phase == Phase.DAY and target == Phase.NIGHT):
		day += 1
	phase = target
	changed.emit()
