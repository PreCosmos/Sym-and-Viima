shader_type spatial;
render_mode cull_back, unshaded;
// An Invi mirror. It shows the light and the colours of the place, softly, the
// wrong way round, and never who is looking.

uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D around : hint_screen_texture, filter_linear_mipmap, repeat_disable;
uniform vec4 deep : source_color = vec4(0.42, 0.60, 0.86, 1.0);
uniform vec4 pale : source_color = vec4(1.0, 0.95, 0.80, 1.0);
global uniform float daylight;
instance uniform float awake : hint_range(0.0, 1.0) = 0.0;     // 1 = full of sun

void fragment() {
	vec2 r = NORMAL.xy + VIEW.xy * 0.6;
	float n = texture(noise, r * 0.35 + SCREEN_UV * 0.25 + vec2(TIME * 0.006, 0.0)).r;
	vec2 uv = vec2(1.0 - SCREEN_UV.x, SCREEN_UV.y * 0.72 + 0.06) + (n - 0.5) * 0.05;
	vec3 seen = textureLod(around, clamp(uv, vec2(0.02), vec2(0.98)), 3.6).rgb;
	vec2 at = vec2(UV.x - 0.5, 0.5 - UV.y);                       // from the middle of the glass, y up
	float up = clamp(at.y * 0.95 + 0.5 + (n - 0.5) * 0.5, 0.0, 1.0);
	vec3 light = mix(deep.rgb, pale.rgb, smoothstep(0.25, 0.85, up)) * mix(0.30, 1.0, daylight);
	vec3 c = mix(seen, light, 0.30 + 0.35 * smoothstep(0.35, 1.0, up));
	float s = fract((r.x + r.y * 0.6) * 1.6 + 0.2) - (at.x - at.y * 0.55) * 0.16;
	c += vec3(1.0, 0.97, 0.90) * (smoothstep(0.52, 0.60, s) * smoothstep(0.76, 0.68, s) * 0.22 + smoothstep(0.80, 0.82, s) * smoothstep(0.87, 0.85, s) * 0.16) * mix(0.35, 1.0, daylight);
	c *= mix(0.72, 1.0, smoothstep(0.50, 0.36, length(at)));      // the frame throws a little shadow on it
	ALBEDO = mix(c, vec3(1.0, 0.93, 0.72) * 2.4, awake);
}
