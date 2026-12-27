shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_back, unshaded, shadows_disabled, fog_disabled;
// The unseen. Nearly nothing: air that bends what is behind it, one thin bright
// contour, a breath of colour where the body turns away, and an edge that comes
// apart into the light. `presence` 0 = not there, 1 = as visible as an Invi gets.
//
// Drawn twice. The first pass (veil on) draws nothing but claims the depth, so
// the second only ever shows the nearest surface and an Invi reads as one shape.

uniform sampler2D behind : hint_screen_texture, filter_linear, repeat_disable;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec4 warm : source_color = vec4(1.0, 0.88, 0.62, 1.0);
uniform vec4 cool : source_color = vec4(0.62, 0.88, 1.0, 1.0);
uniform float bend : hint_range(0.0, 0.1) = 0.020;
uniform float line : hint_range(0.0, 3.0) = 1.05;
uniform float fade_from = 0.85;            // metres above the feet where the body starts to dissolve
uniform float fade_to = 0.02;
uniform float water = 1.0;                 // how much of them is water in daylight; the halls of Elun are thinner
uniform float left = 1.0;                  // what is left of the glass while they are coming true
uniform float floors = 0.0;                // 1: whatever lies flat is only a breath of light, however flat one looks along it
uniform float sheen = 0.0;                 // the glass of a mirror: some sky, and two streaks across it
uniform bool veil = false;
uniform bool is_face = false;
uniform float stroke = 0.0;                // the whole mesh is one drawn line: eyebrows
uniform float hair = 0.0;                  // locks: fine strands with light running down them
uniform sampler2D line_sheet : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D mask_sheet : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 eye_at = vec3(0.0470, -0.0185, 0.0410);
uniform vec3 mouth_at = vec3(0.0, -0.0830, 0.0220);
instance uniform float presence : hint_range(0.0, 1.0), instance_index(1) = 1.0;
instance uniform vec2 eyes : instance_index(3) = vec2(0.0);
instance uniform float mouth : instance_index(4) = 8.0;
instance uniform vec2 gaze : instance_index(5) = vec2(0.0);    // where the eyes look, -1..1
instance uniform float lit : hint_range(0.0, 1.0), instance_index(7) = 0.0;     // a mirror with the sun in it
instance uniform float air : instance_index(6) = 1.0;          // 1: gives way right in front of the lens, so that one can look past a shoulder

varying vec3 local;
varying vec3 world;

void vertex() {
	local = VERTEX;
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float loose = 1.0 - smoothstep(fade_to, fade_from, VERTEX.y);
	VERTEX += NORMAL * loose * 0.010 * sin(TIME * 2.1 + VERTEX.y * 14.0 + VERTEX.x * 9.0);
	VERTEX.x += loose * loose * 0.05 * sin(TIME * 0.9 + VERTEX.y * 4.0);
	vec4 v = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	v.xyz *= 1.0 - 0.055 * stroke / max(length(v.xyz), 0.1);       // brows are drawn over the fringe, as they are on paper
	POSITION = PROJECTION_MATRIX * v;
}

vec2 on_sheet(float cell, vec2 uv) {
	return (vec2(mod(cell, 4.0), floor(cell / 4.0 + 0.01)) + clamp(uv, 0.004, 0.996)) * 0.25;
}

float inside(vec2 uv) {
	vec2 a = step(abs(uv - 0.5), vec2(0.496));
	return a.x * a.y;
}

void fragment() {
	float n1 = texture(noise, world.xy * 0.35 + vec2(TIME * 0.015, -TIME * 0.045)).r;
	float n2 = texture(noise, world.zy * 0.80 + vec2(-TIME * 0.02, -TIME * 0.07)).g;
	float mist = n1 * 0.6 + n2 * 0.4;
	float whole = smoothstep(fade_to, fade_from, local.y + (mist - 0.5) * 0.75);
	if (whole < 0.03) {
		discard;
	}
	if (veil) {
		ALBEDO = vec3(0.0);
		ALPHA = 0.0;
	} else {
		float facing = clamp(abs(dot(normalize(NORMAL), normalize(VIEW))), 0.0, 1.0);
		float edge = smoothstep(0.52, 0.98, 1.0 - facing);
		edge *= edge;
		if (is_face) {                                                    // a bright line under the chin looks like a grin
			edge *= 1.0 - 0.80 * smoothstep(0.10, 0.55, -NORMAL.y);
		}
		float rim = smoothstep(0.20, 0.95, 1.0 - facing);
		if (floors > 0.0) {
			float flat_ = floors * smoothstep(0.90, 0.99, dot(NORMAL, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz));
			edge *= 1.0 - 0.93 * flat_;
			rim *= 1.0 - 0.70 * flat_;
		}
		vec2 off = NORMAL.xy * bend * (0.30 + rim) * whole + (vec2(n1, n2) - 0.5) * 0.006;
		vec3 back = textureLod(behind, SCREEN_UV + off * vec2(1.0, -1.0), 0.0).rgb;
		vec3 hue = mix(cool.rgb, warm.rgb, smoothstep(0.30, 0.70, n1 + (local.y - 0.9) * 0.30));
		float bright = dot(back, vec3(0.3, 0.6, 0.1));
		float show = mix(0.55, 1.0, smoothstep(0.75, 0.15, bright));      // softer against a bright sky
		float glint = smoothstep(0.60, 0.80, mist) * rim * 0.22;
		float d = length(VERTEX);
		float near = 1.0 - smoothstep(1.1, 3.2, d);                       // the closer one comes, the more there is to see
		float day = smoothstep(0.07, 0.42, bright);
		vec3 light_ = hue * (edge * line * mix(0.55, 1.25, n2) + rim * 0.075 + glint + 0.016) * show;
		if (is_face) {
			vec2 h = (UV - 0.5) * vec2(0.28, 0.34);
			float front = step(UV2.x, -0.015);
			float s = h.x >= 0.0 ? 1.0 : -1.0;
			vec2 uv = (vec2(h.x * s, h.y) - eye_at.xy) / eye_at.z * vec2(0.5, -0.5) + 0.5;
			float cell = s > 0.0 ? eyes.x : eyes.y;
			vec2 at = on_sheet(cell, uv);
			float ink = texture(line_sheet, at).a * inside(uv);
			vec2 muv = (h - mouth_at.xy) / mouth_at.z * vec2(0.5, -0.5) + 0.5;
			ink = max(ink, texture(line_sheet, on_sheet(mouth, muv)).a * inside(muv) * 1.25);
			// the iris: a ring, some light at the bottom of it, and two sparks
			float open_ = texture(mask_sheet, at).r * inside(uv) * front;
			vec2 look = gaze * vec2(s, 1.0);
			vec2 mid = vec2(0.5, 0.485) + look * vec2(0.060, -0.045);
			vec2 q = (uv - mid) / (vec2(0.26, 0.32) * (cell > 3.5 && cell < 4.5 ? 0.86 : 1.0));
			float r = length(q);
			float hoop = smoothstep(0.74, 0.92, r) * smoothstep(1.05, 0.98, r);
			float well = smoothstep(1.02, 0.97, r) * smoothstep(0.30, 0.52, r) * mix(0.06, 0.62, smoothstep(-0.45, 0.85, q.y));
			vec2 g = uv - mid + look * vec2(0.022, -0.016);
			float spark = max(smoothstep(1.07, 0.93, length((g - vec2(-0.100 * s, -0.125)) / vec2(0.058, 0.070))),
					0.85 * smoothstep(1.10, 0.85, length((g - vec2(0.090 * s, 0.135)) / vec2(0.030, 0.026))));
			back *= 1.0 - 0.42 * open_ * smoothstep(1.05, 0.95, r) * mix(0.35, 1.0, near) * day;
			ink = max(ink, open_ * clamp(hoop * 0.62 + well + spark, 0.0, 1.0));
			light_ += hue * ink * front * mix(0.42, 0.86, near) * mix(show, 1.0, near * 0.6);
		}
		light_ += hue * stroke * mix(0.22, 0.44, near) * mix(show, 1.0, near * 0.6);
		if (hair > 0.0) {                                                 // UV = (across the lock, root to tip)
			float u = UV.x * 3.6 + 0.35 * sin(UV.y * 5.0 + UV.x);
			float wide = max(fwidth(u), 0.0001);
			float luck = fract(sin(floor(u + 0.5) * 12.9898) * 43758.5453);
			float strand = 1.0 - smoothstep(0.0, max(0.060, wide * 1.6), abs(fract(u + 0.5) - 0.5));
			strand *= 1.0 - smoothstep(0.16, 0.42, wide);                 // from far away there is only the outline
			float run = smoothstep(0.38, 0.72, texture(noise, vec2(luck * 7.3, UV.y * 0.42 - TIME * 0.035)).r);
			float some = step(0.34, luck) * mix(0.35, 1.0, luck);
			float zig = abs(fract(UV.x * 1.6) - 0.5) * 2.0;
			float halo = smoothstep(0.060, 0.012, abs(NORMAL.y - 0.52 - (zig - 0.5) * 0.12)) * smoothstep(0.25, 0.75, facing);
			light_ += hue * hair * (strand * some * mix(0.22, 1.0, run) * mix(0.55, 0.85, near) + halo * mix(0.16, 0.26, near)) * mix(show, 1.0, near * 0.6);
		}
		if (sheen > 0.0) {                                                // UV = the disc
			vec2 at = UV - 0.5;
			float up = clamp(0.5 - at.y + (n1 - 0.5) * 0.5, 0.0, 1.0);
			float s = fract(at.x * 0.95 + at.y * 0.55 + NORMAL.x * 0.7 + 0.42);
			float streak = smoothstep(0.30, 0.34, s) * smoothstep(0.52, 0.48, s) + 0.7 * smoothstep(0.58, 0.60, s) * smoothstep(0.66, 0.64, s);
			light_ += sheen * (mix(cool.rgb, warm.rgb, up) * (0.05 + 0.20 * up * up) + vec3(1.0, 0.97, 0.90) * streak * 0.17) * mix(show, 1.0, near * 0.6);
		}
		light_ += warm.rgb * lit * (0.9 * sheen + 0.5 * edge);
		vec3 glass = mix(vec3(0.965), vec3(0.55, 0.73, 0.84), day);       // in daylight she is water, not lamplight
		glass = mix(vec3(0.965), glass, water);
		float depth = mix(rim, 0.30 + 0.70 * rim, day * mix(0.45, 0.85, near) * water);
		ALBEDO = back * mix(vec3(1.0), glass, depth * whole) + light_ * whole;
		ALBEDO = mix(back, ALBEDO, mix(1.0, smoothstep(0.75, 2.1, d), air));
		ALPHA = min(whole * 1.5, 0.98) * presence * left;      // at 0.99 Godot would treat it as solid and cut a hole
	}
}
