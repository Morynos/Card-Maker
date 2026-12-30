extends GutTest
## Rytm świateł: waha się, ale nie gaśnie i nie wychodzi poza zadany zakres.


func test_rhythms_stay_within_the_amount() -> void:
	assert_eq(RoomGlow.get_intensity(RoomGlow.Rhythm.STEADY, 3.0, 0.5, 2.0), 1.0)
	for kind: RoomGlow.Rhythm in [RoomGlow.Rhythm.FLICKER, RoomGlow.Rhythm.PULSE]:
		var lowest := INF
		var highest := -INF
		for i in 600:
			var value := RoomGlow.get_intensity(kind, i / 60.0, 0.2, 2.0)
			lowest = minf(lowest, value)
			highest = maxf(highest, value)
		assert_between(lowest, 0.8, 0.95)
		assert_between(highest, 1.05, 1.2)
