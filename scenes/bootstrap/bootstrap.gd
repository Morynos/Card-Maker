extends Control
## Ekran startowy: uruchamia grę i pobiera jej nowe wersje jako paczkę .pck.
##
## Nie może preloadować ani typować niczego z gry (stąd ścieżka jako tekst):
## zasób wczytany przed zamontowaniem paczki zostałby w pamięci w starej wersji.

const GAME_SCENE := "res://scenes/match/match_screen.tscn"
const GAME_STARTED_META := &"game_started"
const VERSION_TIMEOUT := 15.0
const PATCH_TIMEOUT := 300.0

var release_url := "https://github.com/Morynos/Card-Maker/releases/download/latest/"
var patch_path := "user://patch.pck"
var version_path := "user://version.txt"

@onready var play_button: Button = %PlayButton
@onready var update_button: Button = %UpdateButton
@onready var status_label: Label = %StatusLabel
@onready var _version_label: Label = %VersionLabel
@onready var _progress: ProgressBar = %Progress
@onready var _request: HTTPRequest = %Request


func _ready() -> void:
	play_button.pressed.connect(_on_play_pressed)
	update_button.pressed.connect(_on_update_pressed)
	# Strona WWW jest zawsze aktualna, a CORS i tak blokuje pobieranie z GitHuba.
	update_button.visible = not OS.has_feature("web")
	set_process(false)
	_refresh_version()


func _process(_delta: float) -> void:
	var total := _request.get_body_size()
	if total > 0:
		_progress.value = 100.0 * _request.get_downloaded_bytes() / total


func _on_play_pressed() -> void:
	if FileAccess.file_exists(patch_path):
		if not ProjectSettings.load_resource_pack(patch_path, true):
			DirAccess.remove_absolute(patch_path)
			_refresh_version()
			status_label.text = (
				"Paczka aktualizacji była uszkodzona i została usunięta.\n"
				+ "Pobierz ją ponownie albo zagraj w wersję wbudowaną."
			)
			return
	Engine.set_meta(GAME_STARTED_META, true)
	var error := get_tree().change_scene_to_file(GAME_SCENE)
	if error != OK:
		status_label.text = "Nie udało się uruchomić gry: %s." % error_string(error)


func _on_update_pressed() -> void:
	play_button.disabled = true
	update_button.disabled = true
	var installed := await _update()
	_progress.hide()
	_refresh_version()
	# Silnik trzyma w pamięci skrypty już uruchomionej gry, więc nową wersję
	# wczyta dopiero świeży proces.
	if installed and Engine.has_meta(GAME_STARTED_META):
		await _restart()
		return
	play_button.disabled = false
	update_button.disabled = false


## Zwraca [code]true[/code], jeśli zainstalowano nową paczkę.
func _update() -> bool:
	status_label.text = "Sprawdzanie wersji…"
	_request.timeout = VERSION_TIMEOUT
	var response := await _download("version.txt")
	if response.is_empty():
		return false
	var remote_version := (response[0] as PackedByteArray).get_string_from_utf8().strip_edges()
	if remote_version.is_empty():
		status_label.text = "Błąd aktualizacji: serwer podał pusty numer wersji."
		return false
	if remote_version == _local_version():
		status_label.text = "Masz najnowszą wersję."
		return false

	status_label.text = "Pobieranie wersji %s…" % remote_version
	_progress.value = 0.0
	_progress.show()
	set_process(true)
	_request.timeout = PATCH_TIMEOUT
	# Przerwane pobieranie nie może zepsuć działającej paczki.
	var temporary_path := patch_path + ".tmp"
	response = await _download("patch.pck", temporary_path)
	set_process(false)
	if response.is_empty():
		DirAccess.remove_absolute(temporary_path)
		return false
	var error := DirAccess.rename_absolute(temporary_path, patch_path)
	if error == OK:
		error = _save_version(remote_version)
	if error != OK:
		status_label.text = "Nie udało się zapisać aktualizacji: %s." % error_string(error)
		return false
	status_label.text = "Zainstalowano wersję %s." % remote_version
	return true


## Zwraca [code][treść][/code], a przy błędzie pokazuje go i zwraca pustą tablicę.
func _download(file: String, target_path := "") -> Array:
	_request.download_file = target_path
	var error := _request.request(release_url + file)
	if error != OK:
		status_label.text = "Błąd aktualizacji: %s." % error_string(error)
		return []
	var response: Array = await _request.request_completed
	var result: int = response[0]
	var code: int = response[1]
	if result != HTTPRequest.RESULT_SUCCESS or code != 200:
		status_label.text = "Błąd aktualizacji: %s" % _describe_failure(result, code)
		return []
	return [response[3]]


func _describe_failure(result: int, code: int) -> String:
	match result:
		HTTPRequest.RESULT_SUCCESS:
			if code == 404:
				return "nie znaleziono wydania na GitHubie (404)."
			return "serwer odpowiedział kodem %d." % code
		HTTPRequest.RESULT_CANT_RESOLVE, HTTPRequest.RESULT_CANT_CONNECT:
			return "brak połączenia z internetem."
		HTTPRequest.RESULT_CONNECTION_ERROR, HTTPRequest.RESULT_NO_RESPONSE, \
		HTTPRequest.RESULT_CHUNKED_BODY_SIZE_MISMATCH:
			return "połączenie zostało przerwane."
		HTTPRequest.RESULT_TIMEOUT:
			return "przekroczono czas oczekiwania."
		HTTPRequest.RESULT_TLS_HANDSHAKE_ERROR:
			return "nie udało się nawiązać bezpiecznego połączenia."
		HTTPRequest.RESULT_DOWNLOAD_FILE_CANT_OPEN, HTTPRequest.RESULT_DOWNLOAD_FILE_WRITE_ERROR:
			return "nie można zapisać pliku (brak miejsca?)."
	return "pobieranie nie powiodło się (kod %d)." % result


func _restart() -> void:
	status_label.text += "\nUruchamiam ponownie…"
	await get_tree().create_timer(1.0).timeout
	# Na Androidzie create_instance() samo zastępuje bieżący proces nowym.
	if OS.create_instance([]) == -1:
		status_label.text = "Zainstalowano aktualizację. Zamknij i uruchom grę ponownie."
	elif not OS.has_feature("mobile"):
		get_tree().quit()


## Wersja pobranej paczki; pusta, gdy paczki nie ma.
func _local_version() -> String:
	if not FileAccess.file_exists(patch_path) or not FileAccess.file_exists(version_path):
		return ""
	return FileAccess.get_file_as_string(version_path).strip_edges()


func _save_version(version: String) -> Error:
	var file := FileAccess.open(version_path, FileAccess.WRITE)
	if file == null:
		return FileAccess.get_open_error()
	file.store_string(version)
	return OK


func _refresh_version() -> void:
	var version := _local_version()
	_version_label.text = "Wersja: %s" % ("wbudowana" if version.is_empty() else version)
