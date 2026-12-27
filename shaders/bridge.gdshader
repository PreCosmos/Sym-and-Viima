shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;
// A bridge of light between two people: threads that always turn their flat side to
// whoever is looking, with light running along them both ways.
//
// NORMAL = which way the thread runs, UV.x = 0..1 along it, UV.y = its two edges,
// UV2 = (which thread, 0..1; how thick, metres).

uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform float drawn : hint_range(0.0, 1.0) = 0.0;       // grows from the middle to both ends
uniform float strength = 1.0;
uniform float calm = 0.0;                               // 1: a ray, which does not sway
uniform vec4 warm : source_color = vec4(1.0, 0.72, 0.30, 1.0);
uniform vec4 pale : source_color = vec4(1.0, 0.95, 0.78, 1.0);

varying float thread;

void vertex() {
	thread = UV2.x;
	float loose = sin(UV.x * 3.14159265) * (1.0 - calm);
	VERTEX.y += sin(TIME * (0.7 + thread * 0.5) + thread * 17.0 + UV.x * 5.0) * 0.022 * loose;
	VERTEX.x += cos(TIME * (0.6 + thread * 0.4) + thread * 29.0 + UV.x * 4.0) * 0.016 * loose;
	vec3 run = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec4 v = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	vec3 side = normalize(cross(run, normalize(-v.xyz)));
	v.xyz += side * (UV.y - 0.5) * UV2.y;
	POSITION = PROJECTION_MATRIX * v;
}

void fragment() {
	float across = abs(UV.y - 0.5) * 2.0;
	float core = exp(-across * across * 26.0);
	float halo = pow(1.0 - across, 3.0);
	float way = fract(thread * 7.0) > 0.5 ? 1.0 : -1.0;
	float flow = texture(noise, vec2(UV.x * 1.3 - TIME * 0.16 * way, thread * 3.7)).r;
	float spark = smoothstep(0.62, 0.74, texture(noise, vec2(UV.x * 5.0 - TIME * 0.55 * way, thread * 9.1 + 0.3)).r);
	float reach = smoothstep(drawn + 0.02, drawn - 0.05, abs(UV.x - 0.5) * 2.0);
	float ends = mix(smoothstep(0.0, 0.24, UV.x) * smoothstep(1.0, 0.76, UV.x), 1.0, calm);   // it comes out of nothing, in front of their eyes
	core *= 1.0 - calm * 0.75;
	spark *= 1.0 - calm;
	vec3 c = warm.rgb * halo * (0.10 + 0.42 * flow) + pale.rgb * core * (0.30 + 0.9 * smoothstep(0.35, 0.7, flow) + spark * 1.6);
	ALBEDO = c * strength * reach * mix(0.06, 1.0, ends);
	ALPHA = 1.0;
}
