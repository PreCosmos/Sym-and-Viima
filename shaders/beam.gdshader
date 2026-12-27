shader_type spatial;
render_mode blend_add, cull_back, unshaded, shadows_disabled, depth_draw_never, fog_disabled;
// Light one can see crossing a dark room: a bright thread in a soft sleeve of dust.
// Goes on a cylinder along Y.

uniform vec4 tone : source_color = vec4(1.0, 0.80, 0.44, 1.0);
uniform float power = 1.0;

void fragment() {
	vec3 along = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	vec3 to = normalize(VIEW - along * dot(VIEW, along));
	float f = clamp(dot(normalize(NORMAL), to), 0.0, 1.0);
	float thread = smoothstep(0.93, 0.995, f);
	float sleeve = pow(f, 5.0);
	float dust = 0.80 + 0.20 * sin(UV.y * 60.0 - TIME * 1.7) * sin(UV.y * 23.0 + TIME * 0.9);
	ALBEDO = tone.rgb * (sleeve * 0.42 * dust + thread * 1.3) * power;
}
