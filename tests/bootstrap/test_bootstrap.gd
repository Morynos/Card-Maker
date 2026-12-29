extends GutTest
## Pobieranie i montowanie paczki wymaga serwera i eksportu, więc tu sprawdzamy
## tylko niezależność od gry i zachowanie przy braku sieci.

const PATH := "res://scenes/bootstrap/bootstrap.tscn"
const PATCH_PATH := "user://test_patch.pck"
const VERSION_PATH := "user://test_version.txt"


func after_each() -> void:
	DirAccess.remove_absolute(PATCH_PATH)
	DirAccess.remove_absolute(VERSION_PATH)


func test_bootstrap_is_the_main_scene_and_loads_nothing_from_the_game() -> void:
	assert_eq(ProjectSettings.get_setting("application/run/main_scene"), PATH)
	var dependencies := ResourceLoader.get_dependencies(PATH)
	assert_eq(dependencies.size(), 1)
	assert_string_contains(dependencies[0], "res://scenes/bootstrap/bootstrap.gd")
	var source := FileAccess.get_file_as_string("res://scenes/bootstrap/bootstrap.gd")
	assert_false(source.contains("load(\"res://"))


func test_failed_update_shows_error_and_keeps_installed_patch() -> void:
	_write(PATCH_PATH, "stara paczka")
	_write(VERSION_PATH, "1-abc")
	var bootstrap: Control = load(PATH).instantiate()
	bootstrap.patch_path = PATCH_PATH
	bootstrap.version_path = VERSION_PATH
	bootstrap.release_url = "http://127.0.0.1:1/"
	add_child_autofree(bootstrap)

	bootstrap.update_button.pressed.emit()
	assert_true(bootstrap.play_button.disabled)
	await wait_until(func() -> bool: return not bootstrap.play_button.disabled, 20.0)

	assert_string_contains(bootstrap.status_label.text, "brak połączenia z internetem")
	assert_false(bootstrap.update_button.disabled)
	assert_eq(FileAccess.get_file_as_string(PATCH_PATH), "stara paczka")
	assert_eq(FileAccess.get_file_as_string(VERSION_PATH), "1-abc")


func _write(path: String, text: String) -> void:
	FileAccess.open(path, FileAccess.WRITE).store_string(text)
