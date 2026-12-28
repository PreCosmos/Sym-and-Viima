extends Node
## Everything one can hear. `Sound.play("bell")`, `Sound.music("lake")`,
## `Sound.air("rain", 0.8)`. A sound that has no file yet is simply silent.

const HERE := "res://assets/audio/"
const SFX := HERE + "sfx/"
const MUSIC := HERE + "music/"
## Music that belongs to a place or a time. If one comes back to it soon, it goes on where it was.
const EVERYDAY := ["autumn", "winter", "spring", "summer", "lake", "lake_grey", "night", "rain", "cave",
	"bakery", "forge", "weaver", "wagon", "cottage", "home"]

signal made(id: String, db: float)      # for the test harness, which has no ears

var _players: Array[AudioStreamPlayer] = []
var _next := 0
var _song: AudioStreamPlayer
var _old_song: AudioStreamPlayer
var _song_id := ""
var _fades := {}                         # player -> what is being done to its volume
var _left := {}                          # everyday music -> [how far it had got, when that was]
var _again := {}                         # "music/lake" -> the second from which it starts again
var _echo: AudioEffectReverb
var _airs := {}                          # name -> [player, how loud it should be]
var _cache := {}
var _voice: AudioStreamPlayer
var _press: AudioEffectCompressor
var _width: AudioEffectStereoEnhance
const FELT := {"chop": 0.5, "stone": 0.5, "hoe": 0.3, "thud": 0.45, "cut": 0.15, "harvest": 0.15, "craft": 0.25}      # these one can feel in one's hands


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for bus: String in ["Music", "Effects", "Air", "Voices"]:
		if AudioServer.get_bus_index(bus) < 0:
			AudioServer.add_bus()
			AudioServer.set_bus_name(AudioServer.bus_count - 1, bus)
	for i in 14:
		var p := AudioStreamPlayer.new()
		p.bus = "Effects"
		add_child(p)
		_players.append(p)
	_song = AudioStreamPlayer.new()
	_old_song = AudioStreamPlayer.new()
	for p: AudioStreamPlayer in [_song, _old_song]:
		p.bus = "Music"
		add_child(p)
	_voice = AudioStreamPlayer.new()
	_voice.bus = "Voices"
	add_child(_voice)
	var f := FileAccess.open(HERE + "loops.json", FileAccess.READ)
	if f:
		_again = JSON.parse_string(f.get_as_text())
	_echo = AudioEffectReverb.new()
	_echo.room_size = 0.85
	_echo.damping = 0.35
	_echo.wet = 0.28
	_echo.dry = 0.85
	AudioServer.add_bus_effect(AudioServer.get_bus_index("Effects"), _echo)
	echo(false)
	var lid := AudioEffectHardLimiter.new()                # thunder, rain and an orchestra, all at once
	lid.ceiling_db = -0.8
	AudioServer.add_bus_effect(0, lid)


func _find(dir: String, id: String) -> AudioStream:
	var key := dir + id
	if not _cache.has(key):
		var s: AudioStreamOggVorbis = load(key + ".ogg") if ResourceLoader.exists(key + ".ogg") else null
		var short := key.trim_prefix(HERE)
		if s and _again.has(short):
			s.loop = true
			s.loop_offset = _again[short]
		_cache[key] = s
	return _cache[key]


func has(id: String) -> bool:
	return _take(id) != null


func has_music(id: String) -> bool:
	return _find(MUSIC, id) != null


## In a cave every step comes back.
func echo(on: bool) -> void:
	AudioServer.set_bus_effect_enabled(AudioServer.get_bus_index("Effects"), 0, on)


## Several takes of one sound are called step_grass_1, step_grass_2 ...
func _take(id: String) -> AudioStream:
	if _find(SFX, id + "_1"):
		var n := 1
		while _find(SFX, "%s_%d" % [id, n + 1]):
			n += 1
		return _find(SFX, "%s_%d" % [id, randi_range(1, n)])
	return _find(SFX, id)


func play(id: String, db := 0.0, pitch := 1.0) -> void:
	var s := _take(id)
	if s == null:
		return
	var p := _players[_next]
	_next = (_next + 1) % _players.size()
	p.stream = s
	p.volume_db = db
	p.pitch_scale = pitch * randf_range(0.97, 1.03)
	p.play()
	if FELT.has(id):
		Keys.rumble(FELT[id] * 0.6, FELT[id], 0.09)
	made.emit(id, db)


## The same, but from a place in the valley.
func play_at(id: String, at: Vector3, parent: Node, db := 0.0, reach := 30.0) -> void:
	var s := _take(id)
	if s == null:
		return
	var p := AudioStreamPlayer3D.new()
	p.stream = s
	p.bus = "Effects"
	p.volume_db = db
	p.max_distance = reach
	p.unit_size = 5.0
	parent.add_child(p)
	p.global_position = at
	p.finished.connect(p.queue_free)
	p.play()
	made.emit(id, db)


## A syllable. Everybody has their own pitch; Rhea signs and has none.
func voice(who: String, letter: String) -> void:
	if who in ["rhea", "universe", "someone"]:
		return
	var s := _find(SFX, "voice_%d" % (letter.to_lower().unicode_at(0) % 5 + 1))
	if s == null:
		return
	_voice.stream = s
	_voice.pitch_scale = clampf(People.ALL[who].voice * randf_range(0.94, 1.07), 0.4, 2.2)
	_voice.volume_db = -6.0
	_voice.play()


## The old piece fades away, and then the new one begins as it was written, from its first note.
func music(id: String, fade := 2.5) -> void:
	if id == _song_id:
		return
	var now := Time.get_ticks_msec() / 1000.0
	if _song.playing:
		_left[_song_id] = [_song.get_playback_position(), now]
	_song_id = id
	var old := _song
	_song = _old_song
	_old_song = old
	var wait := 0.0
	var away := _slide(old)                                # also if it was only just about to begin
	if old.playing:
		away.tween_property(old, "volume_db", -60.0, fade)
		away.tween_callback(old.stop)
		wait = fade * 0.6
	else:
		away.kill()
	var s := _find(MUSIC, id) if id != "" else null
	var t := _slide(_song)
	_song.stop()
	if s == null:
		t.kill()
		return
	var from := 0.0
	if id in EVERYDAY and _left.has(id) and now - float(_left[id][1]) < 300.0:
		from = _left[id][0]
	made.emit("music " + id, from)
	_song.stream = s
	_song.volume_db = -40.0 if from > 0.0 else 0.0
	if wait > 0.0:
		t.tween_interval(wait)
	t.tween_callback(_song.play.bind(from))
	t.tween_property(_song, "volume_db", 0.0, 2.5 if from > 0.0 else 0.01).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)


func _slide(p: AudioStreamPlayer) -> Tween:
	if _fades.has(p) and is_instance_valid(_fades[p]):
		(_fades[p] as Tween).kill()
	_fades[p] = create_tween()
	return _fades[p]


func song() -> String:
	return _song_id


## How far the music has got, in seconds. Below zero while it has not begun.
func at() -> float:
	return _song.get_playback_position() + AudioServer.get_time_since_last_mix() if _song.playing else -1.0


## Rain, wind, birds, crickets: loops that swell and fade.
func air(id: String, loud: float) -> void:
	if not _airs.has(id):
		if loud <= 0.01:
			return
		var s := _find(SFX, id)
		if s == null:
			return
		var p := AudioStreamPlayer.new()
		p.stream = s
		p.bus = "Air"
		p.volume_db = -60.0
		add_child(p)
		p.play()
		_airs[id] = [p, 0.0, 0.0]
	_airs[id][1] = loud


func _process(delta: float) -> void:
	for id: String in _airs:
		var a: Array = _airs[id]
		a[2] = move_toward(a[2], a[1], delta * 0.35)
		var p: AudioStreamPlayer = a[0]
		p.volume_db = linear_to_db(maxf(a[2], 0.0008))
		p.stream_paused = a[2] < 0.005


## mono: the same in both ears. even: nothing much louder than anything else, for late at night.
func set_ears(mono: bool, even: bool) -> void:
	if _press == null:
		_press = AudioEffectCompressor.new()
		_press.threshold = -26.0
		_press.ratio = 3.5
		_press.attack_us = 8000.0
		_press.release_ms = 260.0
		_press.gain = 7.0
		_width = AudioEffectStereoEnhance.new()
		_width.pan_pullout = 0.0
		AudioServer.add_bus_effect(0, _press, 0)
		AudioServer.add_bus_effect(0, _width, 1)
	AudioServer.set_bus_effect_enabled(0, 0, even)
	AudioServer.set_bus_effect_enabled(0, 1, mono)


func set_loudness(bus: String, k: float) -> void:
	var i := AudioServer.get_bus_index(bus)
	if i >= 0:
		AudioServer.set_bus_volume_db(i, linear_to_db(maxf(k, 0.0001)))
		AudioServer.set_bus_mute(i, k < 0.01)
