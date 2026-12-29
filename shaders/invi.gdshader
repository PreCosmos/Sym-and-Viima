shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_back, unshaded, shadows_disabled, fog_disabled;
// The unseen. Nearly nothing: air that bends what is behind it, one thin bright
// contour, a breath of colour where the body turns away, and an edge that comes
// apart into the light. `presence` 0 = not there, 1 = as visible as an Invi gets.
//
// Drawn twice. The first pass (veil on) draws nothing but claims the depth, so
// the second only ever shows the nearest surface and an Invi reads as one shape.

uniform sampler2D behind : hint_screen_texture, filter_linear_mipmap, repeat_disable;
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
uniform sampler2D iris_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
#include "expression.gdshaderinc"
#include "fibres.gdshaderinc"
instance uniform float presence : hint_range(0.0, 1.0), instance_index(1) = 1.0;
instance uniform float lit : hint_range(0.0, 1.0), instance_index(7) = 0.0;     // a mirror with the sun in it
instance uniform float air : instance_index(6) = 1.0;          // 1: gives way right in front of the lens, so that one can look past a shoulder
instance uniform float invi_detail : instance_index(14) = 0.0;

varying vec3 local;
varying vec3 world;

void vertex() {
	if (hair > 0.0) {
		VERTEX += comb(UV.y);
	}
	local = VERTEX;
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float loose = 1.0 - smoothstep(fade_to, fade_from, VERTEX.y);
	VERTEX += NORMAL * loose * 0.010 * sin(TIME * 2.1 + VERTEX.y * 14.0 + VERTEX.x * 9.0);
	VERTEX.x += loose * loose * 0.05 * sin(TIME * 0.9 + VERTEX.y * 4.0);
	vec4 v = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	v.xyz *= 1.0 - 0.055 * stroke / max(length(v.xyz), 0.1);       // brows are drawn over the fringe, as they are on paper
	POSITION = PROJECTION_MATRIX * v;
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
		float close = near * invi_detail * mix(1.0, smoothstep(0.75, 2.1, d), air);
		// Frost the whole head softly at conversation distance, including
		// the jaw and neck where the background would cut across her face.
		if (close > 0.001) {
			float level = clamp(log2(VIEWPORT_SIZE.y / (35.0 * d)), 1.0, 5.6);
			vec3 haze = textureLod(behind, SCREEN_UV + off * vec2(1.0, -1.0), level).rgb;
			float strength = is_face ? (0.66 + 0.31 * smoothstep(0.06, 0.68, facing))
					: (hair > 0.0 ? 0.25 : 0.42) * smoothstep(0.60, 1.34, local.y);
			float daylight = dot(haze, vec3(0.3, 0.6, 0.1));
			bright = mix(bright, daylight, close * strength);
			vec3 tint = mix(vec3(0.155, 0.132, 0.30), vec3(0.69, 0.46, 0.51), smoothstep(0.07, 0.42, daylight));
			back = mix(back, haze * 0.49 + tint * 0.29, close * strength);
		}
		float day = smoothstep(0.07, 0.42, bright);
		vec3 light_ = hue * (edge * line * mix(0.55, 1.25, n2) + rim * 0.075 + glint + 0.016) * show;
		if (is_face) {
			vec2 h = (UV - 0.5) * vec2(0.28, 0.34);
			float front = step(UV2.x, -0.015);
			float veil_amount = close * front * smoothstep(0.10, 0.86, facing);
			float s = h.x >= 0.0 ? 1.0 : -1.0;
			vec2 uv = eye_coords(h);
			float cell = s > 0.0 ? eyes.x : eyes.y;
			vec2 lids = lid_coords(uv, cell);
			float ink = drawing(line_sheet, cell, lids).a * inside(lids);
			vec2 muv = lip_coords(h);
			ink = max(ink, drawing(line_sheet, mouth, muv).a * inside(muv) * 1.25);
			// the iris: a ring, some light at the bottom of it, and two sparks
			float open_ = drawing(mask_sheet, cell, lids).r * inside(lids) * front;
			vec2 look = gaze * vec2(s, 1.0);
			vec2 mid = vec2(0.484, 0.485) + look * vec2(0.093, -0.065);
			vec2 q = (uv - mid) / (vec2(0.228, 0.317) * (cell > 3.5 && cell < 4.5 ? 0.88 : 1.0));
			float r = length(q);
			float hoop = smoothstep(0.74, 0.92, r) * smoothstep(1.05, 0.98, r);
			float well = smoothstep(1.02, 0.97, r) * smoothstep(0.30, 0.52, r) * mix(0.06, 0.62, smoothstep(-0.45, 0.85, q.y));
			vec2 g = uv - mid + look * vec2(0.022, -0.016);
			float spark = max(spark_at(g - vec2(-0.100 * s, -0.125), vec2(0.058, 0.070)),
					0.85 * spark_at(g - vec2(0.090 * s, 0.135), vec2(0.030, 0.026)));
			back *= 1.0 - 0.42 * open_ * smoothstep(1.05, 0.95, r) * mix(0.35, 1.0, near) * day;
			ink = max(ink, open_ * clamp(hoop * 0.62 + well + spark, 0.0, 1.0) * (1.0 - 0.82 * close));
			// The same painted sun as in her visible eyes, shining through the glass.
			vec4 iris = texture(iris_tex, (uv - mid) / (vec2(0.485, 0.675) * (cell > 3.5 && cell < 4.5 ? 0.88 : 1.0)) + 0.5);
			float iris_light = close * open_ * iris.a;
			back *= 1.0 - 0.67 * iris_light;
			light_ += open_ * close * vec3(0.18, 0.14, 0.13) * (1.0 - iris.a);
			light_ += (iris.rgb * 0.78 + warm.rgb * (hoop * 0.45 + well * 0.19) + vec3(spark)) * iris_light;
			vec2 cheek = (vec2(abs(h.x), h.y) - vec2(0.055, -0.051)) / vec2(0.031, 0.014);
			light_ += vec3(0.15, 0.055, 0.035) * exp(-dot(cheek, cheek)) * veil_amount;
			light_ += warm.rgb * veil_amount * 0.075 * exp(-dot(h - vec2(0.0, -0.054), h - vec2(0.0, -0.054)) * 26000.0);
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
			float tilted = NORMAL.y + 0.038 * sin(UV.x * 7.0 + UV.y * 1.2);
			float halo = exp(-85.0 * (tilted - 0.50) * (tilted - 0.50)) * smoothstep(0.25, 0.75, facing);
			back *= mix(vec3(1.0), vec3(0.55, 0.52, 0.74), close);
			light_ += (vec3(0.050, 0.031, 0.104) + vec3(0.06, 0.07, 0.13) * rim) * close;
			float gold = smoothstep(0.09, 0.29, COLOR.r - COLOR.b);
			light_ += warm.rgb * gold * (0.50 + 0.35 * facing) * close;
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
