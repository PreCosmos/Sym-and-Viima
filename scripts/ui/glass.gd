class_name Glass
extends CanvasLayer
## A pane of glass in front of the whole game: brightness, colours for eyes that see fewer of them,
## and the number of pictures a second. Also notices when somebody looks at another window.

const SHADER := "shader_type canvas_item;
render_mode unshaded;
uniform sampler2D picture : hint_screen_texture, repeat_disable, filter_nearest;
uniform float brightness = 1.0;
uniform float contrast = 1.0;
uniform float gamma = 1.0;
uniform float colour = 1.0;
uniform int eyes = 0;
uniform float much = 1.0;

// What an eye without one of the three kinds of cones sees, and what it misses given back in colours that it does see.
vec3 for_eyes(vec3 c) {
	mat3 to = mat3(vec3(17.8824, 3.45565, 0.0299566), vec3(43.5161, 27.1554, 0.184309), vec3(4.11935, 3.86714, 1.46709));
	mat3 back = mat3(vec3(0.0809444479, -0.0102485335, -0.000365296938), vec3(-0.130504409, 0.0540193266, -0.00412161469), vec3(0.116721066, -0.113614708, 0.693511405));
	vec3 l = to * c;
	if (eyes == 1) { l.x = 2.02344 * l.y - 2.52581 * l.z; }
	if (eyes == 2) { l.y = 0.494207 * l.x + 1.24827 * l.z; }
	if (eyes == 3) { l.z = -0.395913 * l.x + 0.801109 * l.y; }
	vec3 lost = c - back * l;
	vec3 give = eyes == 3 ? vec3(lost.r + 0.7 * lost.b, lost.g + 0.7 * lost.b, 0.0) : vec3(0.0, 0.7 * lost.r + lost.g, 0.7 * lost.r + lost.b);
	return clamp(c + give * much, 0.0, 1.0);
}

void fragment() {
	vec3 c = textureLod(picture, SCREEN_UV, 0.0).rgb;
	if (eyes > 0) { c = for_eyes(c); }
	c = mix(vec3(dot(c, vec3(0.2126, 0.7152, 0.0722))), c, colour);
	c = (c - 0.5) * contrast + 0.5;
	c = pow(max(c * brightness, vec3(0.0)), vec3(1.0 / gamma));
	COLOR = vec4(c, 1.0);
}
"

var _pane: ColorRect
var _mat: ShaderMaterial
var _fps: Label
var _wait := 0.0
var _hush := true
var _limit := 0


func _init() -> void:
	layer = 100
	process_mode = Node.PROCESS_MODE_ALWAYS
	_pane = ColorRect.new()
	_pane.set_anchors_preset(Control.PRESET_FULL_RECT)
	_pane.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_mat = ShaderMaterial.new()
	_mat.shader = Shader.new()
	_mat.shader.code = SHADER
	_pane.material = _mat
	add_child(_pane)
	_fps = Look.bright("", 20)
	_fps.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_fps.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_fps.offset_right = -14
	_fps.offset_top = 6
	add_child(_fps)


func show_all(s: Dictionary) -> void:
	for k: String in ["brightness", "contrast", "gamma", "colour"]:
		_mat.set_shader_parameter(k, s[k])
	_mat.set_shader_parameter("eyes", ["none", "red", "green", "blue"].find(s.eyes))
	_mat.set_shader_parameter("much", s.eyes_much)
	_pane.visible = s.eyes != "none" or [s.brightness, s.contrast, s.gamma, s.colour] != [1.0, 1.0, 1.0, 1.0]
	_fps.visible = s.fps
	_hush = s.hush
	_limit = s.limit


func _process(delta: float) -> void:
	_wait -= delta
	if _fps.visible and _wait <= 0.0:
		_wait = 0.25
		var n := Engine.get_frames_per_second()
		_fps.text = "%d   %.1f ms" % [n, 1000.0 / maxf(n, 1.0)]


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and not "--test" in OS.get_cmdline_user_args():
		if _hush:
			AudioServer.set_bus_mute(0, true)
	elif what == NOTIFICATION_APPLICATION_FOCUS_IN and _hush:
		AudioServer.set_bus_mute(0, Settings.now.all < 0.01)
