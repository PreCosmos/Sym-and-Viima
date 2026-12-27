shader_type spatial;
render_mode cull_back, unshaded, shadows_disabled, depth_draw_opaque;
// A piece that has not been put down yet: a fine mesh of light, warm if it can
// stand here and red if it can not.

uniform vec4 tone : source_color = vec4(1.0, 0.82, 0.45, 1.0);

void fragment() {
	vec2 cell = floor(FRAGCOORD.xy * 0.5);
	float edge = 1.0 - abs(dot(normalize(NORMAL), normalize(VIEW)));
	if (mod(cell.x + cell.y, 2.0) > 0.5 && edge < 0.62) {
		discard;
	}
	vec3 c = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2));
	ALBEDO = mix(c, tone.rgb, 0.55 + 0.35 * edge);
}
