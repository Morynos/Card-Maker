extends GutTest
## Pora dnia i licznik dni, bez sceny.

const DAY := DayCycle.Phase.DAY
const NIGHT := DayCycle.Phase.NIGHT

var cycle: DayCycle


func before_each() -> void:
	cycle = DayCycle.new()


func _start_at(day: int, phase: DayCycle.Phase) -> void:
	cycle.day = day
	cycle.phase = phase


func test_game_starts_on_the_first_day() -> void:
	assert_eq([cycle.day, cycle.phase], [1, DAY])
	assert_false(cycle.is_night())


func test_day_to_night_stays_on_the_same_day() -> void:
	_start_at(3, DAY)
	cycle.advance_to(NIGHT)
	assert_eq([cycle.day, cycle.phase], [3, NIGHT])
	assert_true(cycle.is_night())


func test_day_to_morning_is_the_next_day() -> void:
	_start_at(3, DAY)
	cycle.advance_to(DAY)
	assert_eq([cycle.day, cycle.phase], [4, DAY])


func test_night_to_morning_is_the_next_day() -> void:
	_start_at(3, NIGHT)
	cycle.advance_to(DAY)
	assert_eq([cycle.day, cycle.phase], [4, DAY])


func test_night_to_the_next_night_is_the_next_day() -> void:
	_start_at(3, NIGHT)
	cycle.advance_to(NIGHT)
	assert_eq([cycle.day, cycle.phase], [4, NIGHT])


func test_every_jump_notifies_once() -> void:
	watch_signals(cycle)
	cycle.advance_to(NIGHT)
	cycle.advance_to(NIGHT)
	assert_signal_emit_count(cycle, "changed", 2)


func test_indicator_describes_the_phase() -> void:
	assert_eq(DayIndicator.describe(cycle), "Dzień 1 — Dzień")
	cycle.advance_to(NIGHT)
	cycle.advance_to(NIGHT)
	assert_eq(DayIndicator.describe(cycle), "Dzień 2 — Noc")
