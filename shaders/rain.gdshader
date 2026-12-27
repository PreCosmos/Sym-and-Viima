shader_type spatial;
render_mode blend_mix, cull_disabled, unshaded, shadows_disabled, depth_draw_never;
// One streak of rain. The card turns around its own fall to face the camera.

uniform vec4 tone : source_color = vec4(0.82, 0.90, 1.0, 0.34);

void vertex() {
	vec3 down = normalize(MODEL_MATRIX[1].xyz);
	vec3 at = MODEL_MATRIX[3].xyz;
	vec3 side = normalize(cross(down, CAMERA_POSITION_WORLD - at));
	vec3 world = at + side * VERTEX.x + down * VERTEX.y;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(world, 1.0)).xyz;
}

void fragment() {
	float a = (1.0 - abs(UV.x * 2.0 - 1.0)) * smoothstep(0.0, 0.25, UV.y) * smoothstep(1.0, 0.6, UV.y);
	ALBEDO = tone.rgb;
	ALPHA = a * tone.a * smoothstep(0.6, 2.0, -VERTEX.z);
}
