class_name BattleResult
extends RefCounted
## Rozliczenie walki. Listy dotyczą wyłącznie jednostek gracza.

enum Outcome { PLAYER_WIN, ENEMY_WIN, DRAW }

var outcome: Outcome
## Karty wracające do talii.
var survivors: Array[BattleUnit] = []
## Karty trwale niszczone.
var destroyed: Array[BattleUnit] = []
var duration: float
