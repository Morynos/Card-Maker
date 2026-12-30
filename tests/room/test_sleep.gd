extends GutTest
## Łóżko: okno wyboru, przejście przez ciemność oraz zmiana światła i HUD-u.

const ROOM := preload("res://scenes/room/workshop_room.tscn")
const ALCHEMY := preload("res://data/alchemy/default_alchemy.tres")
const MATCH := preload("res://data/match/default_match.tres")
const DAY := DayCycle.Phase.DAY
const NIGHT := DayCycle.Phase.NIGHT

var room: WorkshopRoom
var cycle: DayCycle


func before_each() -> void:
	room = ROOM.instantiate()
	room.player = PlayerState.new(ALCHEMY, MATCH.starting_deck)
	room.preview_touch_controls = true
	cycle = room.player.day_cycle
	add_child_autofree(room)


func _open_menu() -> Array[String]:
	room.use_prop(room.get_prop(&"bed"))
	var texts: Array[String] = []
	for button: Button in room.panel.get_content().find_children("*", "Button", true, false):
		texts.append(button.text)
		assert_gte(button.custom_minimum_size.y, 80.0, "duży przycisk")
	return texts


func _press(button_name: String) -> void:
	room.panel.get_content().get_node(button_name).pressed.emit()


func _get_energy(path: String) -> float:
	var glow: RoomGlow = room.get_node("%YSort").get_node(path)
	return glow._light.energy


func test_menu_offers_choices_for_the_day_and_for_the_night() -> void:
	assert_eq(_open_menu(), ["Śpij do nocy", "Śpij do rana", "Anuluj"])
	assert_true(room.panel.visible)
	cycle.advance_to(NIGHT)
	assert_eq(_open_menu(), ["Śpij do rana", "Śpij do kolejnej nocy", "Anuluj"])
	await wait_process_frames(2)


func test_cancel_changes_nothing() -> void:
	_open_menu()
	_press("Cancel")
	assert_false(room.panel.visible)
	assert_false(room.is_sleeping)
	assert_eq([cycle.day, cycle.phase], [1, DAY])
	assert_true(room.alchemist.is_physics_processing())


func test_sleep_fades_switches_the_phase_in_the_dark_and_blocks_movement() -> void:
	var phases: Array[float] = []
	cycle.changed.connect(func() -> void: phases.append(room._fade.modulate.a))
	_open_menu()
	_press("Night")
	assert_true(room.is_sleeping)
	assert_true(room._fade.visible)
	assert_false(room.alchemist.is_physics_processing(), "postać nie chodzi we śnie")
	assert_false(room.joystick.is_visible_in_tree())
	assert_eq(cycle.phase, DAY, "pora zmienia się dopiero w ciemności")
	room.sleep_until(NIGHT)
	await wait_until(func() -> bool: return not room.is_sleeping, 4.0)
	assert_eq([cycle.day, cycle.phase], [1, NIGHT], "drugie wywołanie nic nie dodało")
	assert_eq(phases, [1.0] as Array[float])
	assert_false(room._fade.visible)
	assert_true(room.alchemist.is_physics_processing())
	assert_true(room.joystick.is_visible_in_tree())
	assert_eq(room.day_indicator.label.text, "Dzień 1 — Noc")


func test_night_is_darker_but_its_lights_are_stronger() -> void:
	for glow: RoomGlow in room.find_children("*", "RoomGlow"):
		glow.amount = 0.0
		glow._apply()
	var lights: Array[String] = [
		"Cauldron/FireLight", "Cauldron/BrewGlow", "CardTable/LanternLight", "ExitDoor/LanternLight",
	]
	var by_day: Array[float] = []
	for path in lights:
		by_day.append(_get_energy(path))
	var day_ambient := room.lighting.color
	assert_eq(room.day_indicator.icon.texture, DayIndicator.DAY_ICON)
	cycle.advance_to(NIGHT)
	assert_lt(room.lighting.color.get_luminance(), day_ambient.get_luminance() * 0.7)
	assert_gt(room.lighting.color.get_luminance(), 0.3, "noc zostaje czytelna")
	assert_gt(room.lighting.color.b, room.lighting.color.r, "chłodny ambient")
	assert_eq(room.day_indicator.icon.texture, DayIndicator.NIGHT_ICON)
	for i in lights.size():
		assert_gt(_get_energy(lights[i]), by_day[i] * 1.5, lights[i])


func test_phase_survives_leaving_the_room() -> void:
	cycle.advance_to(NIGHT)
	var other: WorkshopRoom = ROOM.instantiate()
	other.player = room.player
	add_child_autofree(other)
	assert_eq(other.lighting.color, other.lighting.night_color)
	assert_eq(other.day_indicator.label.text, "Dzień 1 — Noc")


func test_cauldron_stands_under_the_chimney() -> void:
	var chimney: RoomFurniture = room.get_node("%YSort/Fireplace")
	var cauldron := room.get_prop(&"cauldron")
	assert_almost_eq(
		cauldron.get_blocked_rect().get_center().y, chimney.get_blocked_rect().get_center().y, 0.02
	)
	assert_lt(cauldron.get_blocked_rect().position.x, chimney.get_blocked_rect().end.x, "tuż przy ścianie")
	assert_lt(chimney.position.y, cauldron.position.y, "okap rysuje się za kotłem")
