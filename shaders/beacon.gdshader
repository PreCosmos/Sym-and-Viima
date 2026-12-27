shader_type spatial;
render_mode blend_add, cull_disabled, unshaded, shadows_disabled, depth_draw_never, fog_disabled;
// A soft pillar of light over the place where the day would like to go on.

uniform vec4 tone : source_color = vec4(1.0, 0.82, 0.48, 1.0);
instance uniform float strength : hint_range(0.0, 1.0) = 0.0;

void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	vec3 to = CAMERA_POSITION_WORLD - at;
	vec3 side = normalize(vec3(to.z, 0.0, -to.x));
	VERTEX = side * VERTEX.x + vec3(0.0, VERTEX.y, 0.0);
}

void fragment() {
	float x = abs(UV.x * 2.0 - 1.0);
	float n = 0.75 + 0.25 * sin(UV.y * 21.0 - TIME * 1.3) * sin(UV.y * 8.0 + TIME * 0.7);
	float a = pow(1.0 - x, 2.4) * (1.0 - UV.y * 0.0) * smoothstep(0.0, 0.75, UV.y) * n;
	ALBEDO = tone.rgb * a * strength;
}
