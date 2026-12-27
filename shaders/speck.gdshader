shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;
// A small light in the air. It always faces whoever is looking.

uniform sampler2D dot_ : filter_linear_mipmap, repeat_disable;

void vertex() {
	float s = length(MODEL_MATRIX[0].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * s, INV_VIEW_MATRIX[1] * s, INV_VIEW_MATRIX[2] * s, MODEL_MATRIX[3]);
}

void fragment() {
	float r = length(UV - 0.5) * 2.0;
	float core = smoothstep(0.30, 0.0, r);
	float halo = pow(max(1.0 - r, 0.0), 2.6);
	ALBEDO = COLOR.rgb * (halo * 0.75 + core * 1.9);
	ALPHA = COLOR.a;
}
