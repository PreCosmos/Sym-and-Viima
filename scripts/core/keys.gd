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
const PAD_NAMES := {JOY_BUTTON_A: "A", JOY_BUTTON_B: "B", JOY_BUTTON_X: "X", JOY_BUTTON_Y: "Y", JOY_BUTTON_BACK: "View", JOY_BUTTON_START: "Menu", JOY_BUTTON_LEFT_SHOULDER: "LB",
	JOY_BUTTON_RIGHT_SHOULDER: "RB", JOY_BUTTON_DPAD_UP: "Pad up", JOY_BUTTON_DPAD_DOWN: "Pad down", JOY_BUTTON_DPAD_RIGHT: "Pad right", JOY_BUTTON_LEFT_STICK: "L3"}

static var on_pad := false


static func ready() -> void:
	for a: String in ACTIONS:
		if InputMap.has_action(a):
			continue
		InputMap.add_action(a, 0.25)
		for k: Variant in ACTIONS[a]:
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
	for k: Variant in ACTIONS.get(action, []):
		if on_pad and k is String and (k as String).begins_with("pad:"):
			return PAD_NAMES.get(int((k as String).get_slice(":", 1)), "?")
		if not on_pad and k is int and k == KEY_ESCAPE:
			return "Esc"
		if not on_pad and k is int:
			return OS.get_keycode_string(DisplayServer.keyboard_get_keycode_from_physical(k)) if DisplayServer.get_name() != "headless" else OS.get_keycode_string(k)
		if not on_pad and k is String and (k as String).begins_with("mouse:"):
			return "Click"
	return "?"


static func notice_device(e: InputEvent) -> void:
	if e is InputEventJoypadButton or (e is InputEventJoypadMotion and absf(e.axis_value) > 0.4):
		on_pad = true
	elif e is InputEventKey or e is InputEventMouseButton or (e is InputEventMouseMotion and e.relative.length() > 2.0):
		on_pad = false
