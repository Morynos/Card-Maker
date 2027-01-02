class_name BattleUnit
extends RefCounted
## Stan jednej jednostki w trakcie walki. Nie modyfikuje swojej definicji.

enum Team { PLAYER, ENEMY }

## Unikalne w obrębie walki; rozróżnia kopie tej samej karty.
var id: int
var definition: UnitDefinition
## Po czyjej stronie jednostka walczy; przejęcie to zmienia.
var team: Team
## Do kogo należy karta; decyduje o rozliczeniu po walce.
var owner_team: Team
## Zajmowane pole. Podczas ruchu jest to już pole docelowe.
var cell: Vector2i
var move_from: Vector2i
var move_time_left: float = 0.0
var attack_cooldown: float = 0.0
## Zamrożona jednostka nie chodzi i nie atakuje, a odliczanie do ciosu stoi.
var freeze_time_left: float = 0.0
var max_hp: int
var hp: int
var atk: int
var defense: int
var mana: int = 0
## Jednostka, z którą ta się połączyła; od tej chwili walczy tylko tamta.
var fused_into: BattleUnit
## Powstała z połączenia innych, więc nie stoi za nią żadna karta.
var is_fusion := false
## Poległa w poprzedniej rundzie i wróciła jako widmo; tylko wygląd.
var is_spectral := false


func _init(p_id: int, p_definition: UnitDefinition, p_team: Team, p_cell: Vector2i) -> void:
	id = p_id
	definition = p_definition
	team = p_team
	owner_team = p_team
	cell = p_cell
	move_from = p_cell
	apply_bonuses(0.0, 0.0)


func apply_bonuses(hp_bonus: float, atk_bonus: float, defense_bonus: float = 0.0) -> void:
	max_hp = roundi(definition.hp * (1.0 + hp_bonus))
	hp = max_hp
	atk = roundi(definition.atk * (1.0 + atk_bonus))
	defense = maxi(roundi(definition.defense * (1.0 + defense_bonus)), 0)


func is_alive() -> bool:
	return hp > 0


## Los karty po walce; połączone dzielą los jednostki, którą stworzyły.
func has_survived() -> bool:
	return fused_into.is_alive() if fused_into else is_alive()


## Przejmuje zsumowane HP i ATK oraz najwyższy DEF [param members], z premią [param bonus].
func absorb(members: Array[BattleUnit], bonus: float) -> void:
	var total_hp := 0
	var total_atk := 0
	var best_defense := 0
	for member in members:
		total_hp += member.hp
		total_atk += member.atk
		best_defense = maxi(best_defense, member.defense)
		freeze_time_left = maxf(freeze_time_left, member.freeze_time_left)
		member.fused_into = self
	max_hp = roundi(total_hp * (1.0 + bonus))
	hp = max_hp
	atk = roundi(total_atk * (1.0 + bonus))
	defense = roundi(best_defense * (1.0 + bonus))
	is_fusion = true


func is_frozen() -> bool:
	return freeze_time_left > 0.0


func is_ability_ready() -> bool:
	return definition.mana > 0 and mana >= definition.mana


func gain_mana(amount: int) -> void:
	mana = mini(mana + amount, definition.mana)
