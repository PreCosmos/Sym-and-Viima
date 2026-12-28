class_name Keys
## Which key does what. Also knows what to call them on screen, for keyboard and
## for gamepad, whichever was touched last.

const ACTIONS := {
	"left": [KEY_A, KEY_LEFT, "axis:0:-1"], "right": [KEY_D, KEY_RIGHT, "axis:0:1"], "up": [KEY_W, KEY_UP, "axis:1:-1"], "down": [KEY_S, KEY_DOWN, "axis:1:1"],
	"look_left": ["axis:2:-1"], "look_right": ["axis:2:1"], "look_up": ["axis:3:-1"], "look_down": ["axis:3:1"],
	"sprint": [KEY_SHIFT, "axis:5:1", "pad:%d" % JOY_BUTTON_LEFT_STICK], "stroll": [KEY_CTRL], "jump": [KEY_SPACE, "pad:%d" % JOY_BUTTON_B],
	"interact": [KEY_E, KEY_ENTER, "pad:%d" % JOY_BUTTON_A], "use": ["mouse:1", KEY_F, "pad:%d" % JOY_BUTTON_X],
	"knack": [KEY_Q, "pad:%d" % JOY_BUTTON_Y], "knack_next": [KEY_R, "pad:%d" % JOY_BUTTON_DPAD_UP],
	"satchel": [KEY_TAB, KEY_I, "pad:%d" % JOY_BUTTON_BACK], "songbook": [KEY_J, "pad:%d" % JOY_BUTTON_DPAD_DOWN], "menu": [KEY_ESCAPE, "pad:%d" % JOY_BUTTON_START],
	"slot_next": ["pad:%d" % JOY_BUTTON_RIGHT_SHOULDER], "slot_back": ["pad:%d" % JOY_BUTTON_LEFT_SHOULDER], "turn_piece": [KEY_T, "pad:%d" % JOY_BUTTON_DPAD_RIGHT],
	"snap": [KEY_P],
}
const PAD_NAMES := {JOY_BUTTON_RIGHT_STICK: "R3", JOY_BUTTON_DPAD_LEFT: "Pad left", JOY_BUTTON_A: "A", JOY_BUTTON_B: "B", JOY_BUTTON_X: "X", JOY_BUTTON_Y: "Y", JOY_BUTTON_BACK: "View", JOY_BUTTON_START: "Menu", JOY_BUTTON_LEFT_SHOULDER: "LB",
	JOY_BUTTON_RIGHT_SHOULDER: "RB", JOY_BUTTON_DPAD_UP: "Pad up", JOY_BUTTON_DPAD_DOWN: "Pad down", JOY_BUTTON_DPAD_RIGHT: "Pad right", JOY_BUTTON_LEFT_STICK: "L3"}

static var on_pad := false
static var shiver := 1.0                 ## how much a controller may shake
static var _own := {}                    ## action -> {"key": , "pad": }, what the player has chosen instead


## All keys of an action. The player's own choice takes the place of the first of its kind.
static func of(action: String) -> Array:
	var list: Array = ACTIONS.get(action, []).duplicate()
	for pad: bool in [false, true]:
		var mine: Variant = _own.get(action, {}).get("pad" if pad else "key")
		if mine == null:
			continue
		var i := 0
		while i < list.size() and _is_pad(list[i]) != pad:
			i += 1
		if i < list.size():
			list[i] = mine
		elif pad:
			list.append(mine)
		else:
			list.push_front(mine)
	var taken := []                      # a second key that somebody has given to something else
	for a: String in _own:
		if a != action:
			taken.append_array(_own[a].values())
	var mine_all: Array = _own.get(action, {}).values()
	return list.filter(func(k: Variant) -> bool: return mine_all.any(func(m: Variant) -> bool: return same(m, k)) or not taken.any(func(m: Variant) -> bool: return same(m, k)))


static func same(a: Variant, b: Variant) -> bool:
	return typeof(a) == typeof(b) and a == b


static func _is_pad(k: Variant) -> bool:
	return k is String and not (k as String).begins_with("mouse:")


static func first(action: String, pad: bool) -> Variant:
	for k: Variant in of(action):
		if _is_pad(k) == pad:
			return k
	return null


## What somebody has just pressed, or null if that is no good as a key.
static func read(e: InputEvent, pad: bool) -> Variant:
	if pad:
		if e is InputEventJoypadButton and e.pressed and e.button_index != JOY_BUTTON_START:
			return "pad:%d" % e.button_index
		if e is InputEventJoypadMotion and absf(e.axis_value) > 0.6 and e.axis in [JOY_AXIS_TRIGGER_LEFT, JOY_AXIS_TRIGGER_RIGHT]:
			return "axis:%d:1" % e.axis
	elif e is InputEventKey and e.pressed and not e.echo and e.physical_keycode != KEY_ESCAPE and not e.physical_keycode in range(KEY_0, KEY_9 + 1):
		return int(e.physical_keycode)
	elif e is InputEventMouseButton and e.pressed and not e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		return "mouse:%d" % e.button_index
	return null


## The choices with one more. Whoever had that key gets the old one for it.
static func with(own: Dictionary, action: String, code: Variant) -> Dictionary:
	var kind := "pad" if _is_pad(code) else "key"
	var d := own.duplicate(true)
	_own = d
	var was: Variant = first(action, kind == "pad")
	for a: String in ACTIONS:
		if a != action and same(first(a, kind == "pad"), code):
			if was == null:
				return own                       # it would be left with nothing
			d.get_or_add(a, {})[kind] = was
	d.get_or_add(action, {})[kind] = code
	_own = d
	return d


static func use(own: Dictionary, deadzone := 0.25) -> void:
	_own = own.duplicate(true)
	for a: String in ACTIONS:
		if not InputMap.has_action(a):
			InputMap.add_action(a)
		InputMap.action_set_deadzone(a, deadzone if a in ["left", "right", "up", "down", "look_left", "look_right", "look_up", "look_down"] else 0.25)
		InputMap.action_erase_events(a)
		for k: Variant in of(a):
			InputMap.action_add_event(a, _event(k))


static func rumble(weak: float, strong: float, seconds: float) -> void:
	if on_pad and shiver > 0.0:
		for p in Input.get_connected_joypads():
			Input.start_joy_vibration(p, clampf(weak * shiver, 0.0, 1.0), clampf(strong * shiver, 0.0, 1.0), seconds)


static func ready() -> void:
	for a: String in ACTIONS:
		if InputMap.has_action(a):
			continue
		InputMap.add_action(a, 0.25)
		for k: Variant in of(a):
			InputMap.action_add_event(a, _event(k))
	for i in 10:
		var a := "slot_%d" % i
		if not InputMap.has_action(a):
			InputMap.add_action(a)
			InputMap.action_add_event(a, _event(KEY_1 + i if i < 9 else KEY_0))


static func _event(k: Variant) -> InputEvent:
	if k is int:
		var e := InputEventKey.new()
		e.physical_keycode = k
		return e
	var b := (k as String).split(":")
	if b[0] == "axis":
		var e := InputEventJoypadMotion.new()
		e.axis = int(b[1]) as JoyAxis
		e.axis_value = float(b[2])
		return e
	if b[0] == "mouse":
		var e := InputEventMouseButton.new()
		e.button_index = int(b[1]) as MouseButton
		return e
	var p := InputEventJoypadButton.new()
	p.button_index = int(b[1]) as JoyButton
	return p


## What to print on the little key next to a hint.
static func label(action: String) -> String:
	return name_of(action, on_pad) if first(action, on_pad) != null else name_of(action, false)


static func name_of(action: String, pad: bool) -> String:
	var k: Variant = first(action, pad)
	if k == null:
		return "-"
	if k is int:
		if k == KEY_ESCAPE:
			return "Esc"
		return OS.get_keycode_string(DisplayServer.keyboard_get_keycode_from_physical(k)) if DisplayServer.get_name() != "headless" else OS.get_keycode_string(k)
	var b := (k as String).split(":")
	match b[0]:
		"mouse": return {1: "Click", 2: "Right click", 3: "Wheel click"}.get(int(b[1]), "Mouse %s" % b[1])
		"axis": return {4: "LT", 5: "RT"}.get(int(b[1]), "Stick")
	return PAD_NAMES.get(int(b[1]), "Button %s" % b[1])


static func notice_device(e: InputEvent) -> void:
	if e is InputEventJoypadButton or (e is InputEventJoypadMotion and absf(e.axis_value) > 0.4):
		on_pad = true
	elif e is InputEventKey or e is InputEventMouseButton or (e is InputEventMouseMotion and e.relative.length() > 2.0):
		on_pad = false
