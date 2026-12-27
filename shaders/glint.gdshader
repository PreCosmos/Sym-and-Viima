shader_type spatial;
render_mode blend_add, cull_disabled, unshaded, shadows_disabled, depth_draw_never;
// A four-pointed glint that shows now and then where something can be picked up.

uniform vec4 tone : source_color = vec4(1.0, 0.93, 0.70, 1.0);

varying float show;

void vertex() {
	float luck = fract(sin(dot(MODEL_MATRIX[3].xz, vec2(12.98, 78.23))) * 43758.5);
	float t = fract(TIME * 0.28 + luck);
	show = smoothstep(0.0, 0.10, t) * (1.0 - smoothstep(0.10, 0.26, t));
	float s = (0.5 + show) * smoothstep(1.2, 3.0, distance(CAMERA_POSITION_WORLD, MODEL_MATRIX[3].xyz));
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * s, INV_VIEW_MATRIX[1] * s, INV_VIEW_MATRIX[2] * s, MODEL_MATRIX[3]);
}

void fragment() {
	vec2 p = abs(UV * 2.0 - 1.0);
	float star = max(0.0, 1.0 - (sqrt(p.x) + sqrt(p.y)) * 1.02);
	float core = smoothstep(0.35, 0.0, length(p));
	ALBEDO = tone.rgb * (star * 5.0 + core * 1.2) * show;
}
