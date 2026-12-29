class_name Daylight
extends Node3D
## One light, one sky, and the colour of every hour.
##
## show_hour(6.5, 0.0) paints half past six on the first day of autumn.

# Hours here are "sun hours": the sun rises at 6 and sets at 19.5. clock_to_sun()
# bends real clock time so that winter days are short.
# `shade` is the finished colour of white paper in shadow, whatever the light is.
# hour: light, strength, shade, zenith, middle, horizon, cloud lit, cloud shade, hills, fog density
const HOURS := [
	[0.0, "8ea4f5", 0.46, "323d68", "0b1434", "1b2a5c", "35457d", "5b6cab", "26315f", "1d2850", 0.55],
	[4.6, "8ea4f5", 0.46, "343f6c", "0f1a40", "26376e", "4d5c98", "6f7db8", "2c3868", "24305c", 0.62],
	[5.6, "f0a5a0", 0.62, "5c568e", "26427f", "7f7fb8", "f0a794", "ffb8a6", "5f5f9e", "4a5088", 0.80],
	[6.3, "ffd2ac", 0.94, "9488bf", "4a7cc8", "b4bfe4", "ffd0b4", "ffe2c0", "8f8cc4", "7080b4", 0.85],
	[7.6, "ffe3bc", 1.02, "a098cb", "3b82d2", "86c0ea", "e6f0ea", "fff6e6", "a3b0dc", "7d9cc8", 0.62],
	[10.0, "fff3dc", 1.05, "a7a2d4", "2f79d2", "6fb6ee", "c8e8f6", "fffdf6", "a9bde6", "6f97cb", 0.42],
	[13.0, "fff7e8", 1.07, "aaa6d8", "2a72cd", "64b0ec", "bfe4f5", "ffffff", "abc0ea", "6a94cb", 0.38],
	[16.0, "ffeccc", 1.05, "a59bd0", "3179cc", "79b7e6", "d6e9ee", "fffaec", "aab4e0", "7597c6", 0.44],
	[18.0, "ffdcae", 1.01, "a091c8", "4c7ecb", "b4bee6", "ffd6b4", "ffe6cc", "b09ad2", "8390bd", 0.60],
	[19.2, "ffb58a", 0.92, "8a78b8", "5566b4", "cb98c6", "ffb09a", "ffc8b0", "9a78b4", "8a6eaa", 0.78],
	[20.0, "ec9cae", 0.62, "5f5a98", "35478c", "8f78b8", "f79ca4", "e59aa0", "554f88", "4a4680", 0.75],
	[21.0, "90a2f2", 0.44, "343e6b", "152150", "33437f", "66699f", "7480b8", "323c70", "2a3464", 0.62],
	[24.0, "8ea4f5", 0.46, "323d68", "0b1434", "1b2a5c", "35457d", "5b6cab", "26315f", "1d2850", 0.55],
]
## sunrise and sunset by season: autumn, winter, spring, summer.
const DAY_LENGTH := [Vector2(6.4, 19.2), Vector2(7.6, 17.2), Vector2(6.2, 19.4), Vector2(5.4, 20.9)]

var sun: DirectionalLight3D
var world: WorldEnvironment
var sky: ShaderMaterial
var env: Environment
var sun_dir := Vector3.UP
var is_sun := true
var hour := 8.0
var season := 0.0
var overcast := 0.0
var moonlit := 0.0                  # how much of the picture belongs to the moon: see grade.gd
var sunny := 0.0                    # how much sun there is to catch on an edge: see grade.gd
var lamps := 0.0                    # 0 day, 1 every window in the village is lit
var shafts := true
var heavenly := false               # there is nothing but sky: see scripts/story/wonders.gd
var _mirror_env: Environment
var _drift := -0.15                 # leaves the first sunrise clear


## Fewer steps and a shorter reach for computers that would rather not.
func set_shadows(steps: int, reach: float) -> void:
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS if steps == 4 else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = reach
	sun.directional_shadow_split_1 = 0.10 if steps == 4 else 0.24


func _ready() -> void:
	sun = DirectionalLight3D.new()
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_max_distance = 105.0
	sun.directional_shadow_split_1 = 0.10
	sun.directional_shadow_split_2 = 0.26
	sun.directional_shadow_split_3 = 0.55
	sun.directional_shadow_blend_splits = true
	sun.directional_shadow_fade_start = 0.85
	sun.shadow_bias = 0.05
	sun.shadow_normal_bias = 1.4
	sun.shadow_blur = 0.8
	sun.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	add_child(sun)
	env = Environment.new()
	sky = load("res://materials/sky.tres")
	var s := Sky.new()
	s.sky_material = sky
	s.radiance_size = Sky.RADIANCE_SIZE_32
	s.process_mode = Sky.PROCESS_MODE_QUALITY
	env.background_mode = Environment.BG_SKY
	env.sky = s
	env.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_depth_begin = 11.0
	env.fog_depth_end = 215.0
	env.fog_depth_curve = 0.87
	env.fog_sky_affect = 0.0
	env.fog_aerial_perspective = 0.0
	env.fog_sun_scatter = 0.12
	_mirror_env = env.duplicate()
	env.glow_enabled = true
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	env.glow_intensity = 0.64
	env.glow_strength = 1.05
	env.glow_bloom = 0.028
	env.glow_hdr_threshold = 0.94
	env.glow_hdr_scale = 1.6
	for i in 7:
		env.set_glow_level(i, [0.0, 0.4, 0.8, 1.0, 0.7, 0.4, 0.0][i])
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.04
	env.adjustment_saturation = 1.055
	if shafts:
		env.volumetric_fog_enabled = true
		env.volumetric_fog_density = 0.0
		env.volumetric_fog_anisotropy = 0.72
		env.volumetric_fog_length = 90.0
		env.volumetric_fog_detail_spread = 1.6
		env.volumetric_fog_ambient_inject = 0.0
		env.volumetric_fog_sky_affect = 0.0
		env.volumetric_fog_gi_inject = 0.0
	world = WorldEnvironment.new()
	world.environment = env
	add_child(world)


func mirror_environment() -> Environment:
	return _mirror_env


## season_at 0..4 (whole number = season, fraction = how far into it).
static func clock_to_sun(clock: float, season_at: float) -> float:
	var a := posmod(int(floorf(season_at)), 4)
	var f := season_at - floorf(season_at)
	# Each season's own length sits in its middle.
	var other := posmod(a + (1 if f > 0.5 else -1), 4)
	var day: Vector2 = DAY_LENGTH[a].lerp(DAY_LENGTH[other], absf(f - 0.5))
	if clock < day.x:
		return remap(clock, 0.0, day.x, 0.0, 6.0)
	if clock > day.y:
		return remap(clock, day.y, 24.0, 19.5, 24.0)
	return remap(clock, day.x, day.y, 6.0, 19.5)


## True while there is enough sun for a mirror.
func sun_is_up() -> bool:
	return is_sun and sun_dir.y > 0.02 and overcast < 0.6


func show_hour(clock: float, season_at: float, lid := 0.0) -> void:
	hour = clock
	season = season_at
	overcast = lid
	var h := clock_to_sun(clock, season_at)
	var i := 0
	while i < HOURS.size() - 2 and HOURS[i + 1][0] <= h:
		i += 1
	var a: Array = HOURS[i]
	var b: Array = HOURS[i + 1]
	var t := clampf((h - a[0]) / (b[0] - a[0]), 0.0, 1.0)
	t = t * t * (3.0 - 2.0 * t)
	var c := func(k: int) -> Color: return Color(a[k] as String).lerp(Color(b[k] as String), t)

	# The sun walks from north-east over the south to the west; the moon follows it.
	var day := (h - 6.0) / 13.5
	var winter := _winter(season_at)
	var tilt := lerpf(deg_to_rad(28.0), deg_to_rad(56.0), winter)
	sun_dir = _arc(day, tilt)
	var night := h - 20.0 if h > 12.0 else h + 4.0
	var moon := _arc(clampf(night / 10.0, 0.0, 1.0) * 0.84 + 0.08, deg_to_rad(32.0))
	is_sun = h > 5.75 and h < 19.75
	var from := sun_dir
	if is_sun:
		from.y = maxf(from.y, 0.075)            # the last light still finds the valley
	else:
		from = moon
		if h > 19.0 and h < 20.6:               # afterglow
			from = _arc(0.985, tilt).lerp(moon, smoothstep(20.1, 20.6, h))
		elif h > 5.0 and h < 6.0:
			from = moon.lerp(_arc(0.02, tilt), smoothstep(5.1, 5.7, h))
	from = from.normalized()
	sun.look_at_from_position(Vector3.ZERO, -from, Vector3.UP if absf(from.y) < 0.99 else Vector3.RIGHT)

	var light: Color = c.call(1)
	var shade: Color = c.call(3)
	var energy := lerpf(a[2], b[2], t)
	var grey := Color("8fa0bd")
	light = light.lerp(Color(light.v * 0.92, light.v * 0.95, light.v).lerp(light, 0.4), lid)
	light = light.lerp(Color("dfeaff"), winter * 0.25)
	shade = shade.lerp(Color(0.80, 0.83, 0.92) * maxf(shade.v, 0.5), lid * 0.55)
	sun.light_color = light
	sun.light_energy = energy * lerpf(1.0, 0.72, lid)
	sun.shadow_opacity = lerpf(1.0, 0.35, lid)
	var lit := smoothstep(5.2, 6.6, h) * (1.0 - smoothstep(19.2, 20.6, h))
	# Shaders multiply by the light, so take the light out of the shadow first.
	var l := light.srgb_to_linear() * sun.light_energy
	var dark := shade.srgb_to_linear()
	dark = Color(minf(dark.r / maxf(l.r, 0.02), 0.92), minf(dark.g / maxf(l.g, 0.02), 0.92), minf(dark.b / maxf(l.b, 0.02), 0.95))
	RenderingServer.global_shader_parameter_set("shade_tint", dark.linear_to_srgb())
	RenderingServer.global_shader_parameter_set("daylight", lit)
	sunny = lit * (1.0 - lid * 0.85) if not heavenly else 0.0
	lamps = clampf(1.0 - smoothstep(5.6, 6.9, h) * (1.0 - smoothstep(18.4, 20.0, h)) + smoothstep(0.75, 1.0, lid) * 0.5, 0.0, 1.0)
	RenderingServer.global_shader_parameter_set("lamps", lamps)
	RenderingServer.global_shader_parameter_set("season", fposmod(season_at, 4.0))
	RenderingServer.global_shader_parameter_set("cloud_shadow", lerpf(0.30, 1.0, lid) if lit > 0.3 else 0.0)

	var hill := energy * lerpf(1.0, 0.8, lid)
	# A deeper blue on clear days, a longer band of apricot in the evenings.
	# The lake and brook take their reflected colour from the finished sky.
	var clear := smoothstep(0.06, 0.62, sun_dir.y) * lit
	var sky_wash := Color.WHITE.lerp(Color("b2e2f9"), clear * (1.0 - winter * 0.48))
	var reflected := Color.BLACK
	var names := {"zenith": 4, "middle": 5, "horizon": 6, "cloud_lit": 7, "cloud_shade": 8, "hills": 9}
	for id: String in names:
		var k: Color = c.call(names[id])
		if id in ["zenith", "middle"]:
			k *= sky_wash if id == "zenith" else Color.WHITE.lerp(sky_wash, 0.55)
			k = k.lerp(grey * clampf(hill, 0.3, 1.0), lid * 0.7)
			if id == "middle":
				reflected = k
		elif id == "horizon":
			k = k.lerp(Color("ffb07d"), (1.0 - clear) * lit * 0.22)
			k = k.lerp(Color("c3cfdd") * clampf(hill, 0.3, 1.0), lid * 0.6)
			reflected = reflected.lerp(k, 0.42)
		elif lid > 0.0:
			k = k.lerp(Color("aab6cc") * clampf(hill, 0.25, 1.0), lid * 0.6)
		sky.set_shader_parameter(id, k)
		if id == "horizon":
			env.fog_light_color = k.lerp(c.call(9), 0.54)
			env.fog_light_energy = 0.90
	sky.set_shader_parameter("sun_tone", light)
	sky.set_shader_parameter("sun_dir", sun_dir)
	sky.set_shader_parameter("moon_dir", moon)
	var phase := fposmod(season_at * 0.5 + 0.30, 1.0)
	sky.set_shader_parameter("moon_phase", phase)
	# A low sun: gold round about it, rays, room between the clouds, and a road over the lake.
	var low := smoothstep(-0.14, 0.0, sun_dir.y) * (1.0 - smoothstep(0.27, 0.52, sun_dir.y)) * (1.0 - lid)
	var glow := Color("ff8650").lerp(Color("ffb653"), smoothstep(0.02, 0.30, sun_dir.y))
	sky.set_shader_parameter("glow", Color(glow, low))
	var dark_sky := 1.0 - smoothstep(4.6, 5.8, h) * (1.0 - smoothstep(19.9, 21.2, h))
	sky.set_shader_parameter("stars", dark_sky)
	sky.set_shader_parameter("overcast", lid)
	sky.set_shader_parameter("cover", lerpf(0.55, 0.13, dark_sky))       # the clouds lie down at night
	moonlit = 0.35 if heavenly else dark_sky
	var thick := lerpf(a[10], b[10], t)
	env.fog_density = clampf(thick + lid * 0.25, 0.0, 1.0)
	# Mist lies on the water in the morning.
	var mist := smoothstep(4.6, 6.0, h) * (1.0 - smoothstep(7.2, 9.0, h))
	env.fog_height = 1.1
	env.fog_height_density = mist * 0.10
	if env.volumetric_fog_enabled:
		var beams := maxf(smoothstep(5.6, 6.4, h) * (1.0 - smoothstep(8.0, 10.5, h)), smoothstep(16.0, 18.0, h) * (1.0 - smoothstep(19.4, 20.0, h)))
		env.volumetric_fog_density = lerpf(0.0016, 0.0085, beams) * (1.0 - lid * 0.8)
		env.volumetric_fog_albedo = Color(1, 1, 1)
		sun.light_volumetric_fog_energy = lerpf(1.1, 0.72, low)
	for k: String in ["fog_light_color", "fog_light_energy", "fog_density", "fog_height", "fog_height_density"]:
		_mirror_env.set(k, env.get(k))

	var water: ShaderMaterial = load("res://materials/water.tres")
	water.set_shader_parameter("sky_tone", reflected)
	water.set_shader_parameter("sun_dir", sun_dir if is_sun else moon)
	water.set_shader_parameter("sun_tone", Color(light, lit * (1.0 - lid)))
	water.set_shader_parameter("glitter", (1.2 if is_sun else 0.5) * (1.0 - lid * 0.9))
	if is_sun:
		water.set_shader_parameter("road", Color(glow.lerp(Color("ffd98c"), 0.45), low * smoothstep(0.0, 0.10, sun_dir.y)))
	else:
		var full := 0.5 - 0.5 * cos(phase * TAU)
		water.set_shader_parameter("road", Color(Color("9db8ff"), 0.55 * full * (1.0 - lid) * smoothstep(20.6, 21.6, h if h > 12.0 else 24.0) * (1.0 - smoothstep(4.4, 5.2, h if h < 12.0 else 0.0))))
	(load("res://materials/stream.tres") as ShaderMaterial).set_shader_parameter("sky_tone", reflected)
	sky.set_shader_parameter("open", 1.0 if heavenly else 0.0)
	env.fog_depth_begin = 60.0 if heavenly else 11.0
	if heavenly:                             # the light comes from everywhere it can
		sun.look_at_from_position(Vector3.ZERO, Vector3(0.35, -0.62, -0.70))
		sun.light_color = Color("dfe6ff")
		sun.light_energy = 0.86
		sun.shadow_opacity = 0.0
		RenderingServer.global_shader_parameter_set("shade_tint", Color("9a93cf"))
		env.fog_light_color = Color(0.070, 0.106, 0.311).linear_to_srgb()
		env.fog_density = 1.0
		env.fog_height_density = 0.0
		env.volumetric_fog_density = 0.0
		_mirror_env.fog_density = 0.0


## Far below: no sky, no sun, only what one carries.
func go_under() -> void:
	moonlit = 0.0
	sunny = 0.0
	sun.light_energy = 0.10
	sun.light_color = Color("7d8fe0")
	sun.look_at_from_position(Vector3.ZERO, Vector3(-0.2, -1.0, -0.3))
	sun.shadow_opacity = 0.0
	RenderingServer.global_shader_parameter_set("shade_tint", Color("7a78b8"))
	RenderingServer.global_shader_parameter_set("cloud_shadow", 0.0)
	RenderingServer.global_shader_parameter_set("snow_amount", 0.0)
	RenderingServer.global_shader_parameter_set("wetness", 0.0)
	env.fog_light_color = Color("0c0f24")
	env.fog_density = 0.9
	env.fog_height_density = 0.0
	env.volumetric_fog_density = 0.0


static func _winter(at: float) -> float:
	return clampf(1.0 - absf(fposmod(at + 0.5, 4.0) - 2.0) / 1.0, 0.0, 1.0)


## A point on the sky's wheel: 0 = rising in the north-east, 1 = setting in the west.
static func _arc(t: float, tilt: float) -> Vector3:
	var rise := Vector3(cos(deg_to_rad(30.0)), 0, -sin(deg_to_rad(30.0)))
	var set_ := Vector3(-cos(deg_to_rad(12.0)), 0, -sin(deg_to_rad(12.0)))
	var a := t * PI
	var flat := rise * maxf(0.0, cos(a)) + set_ * maxf(0.0, -cos(a))
	return (flat + sin(a) * (Vector3.UP * cos(tilt) + Vector3.BACK * sin(tilt))).normalized()


func _process(delta: float) -> void:
	_drift += delta * 0.00022
	sky.set_shader_parameter("drift", _drift)
