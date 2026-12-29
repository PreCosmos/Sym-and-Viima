shader_type spatial;
render_mode cull_back, ambient_light_disabled, specular_disabled;
// A whole face in one surface: skin, painted eyes that can look around, a painted
// mouth, and the shadow of the fringe, which slides as the light moves.
//
// UV is a flat map of the face from the front, UV2.x is depth (metres, + = back),
// TANGENT is the head's own right-hand axis. eyes and mouth pick a drawing from
// the sheet made by art/make_faces.py:
//   0 open   1 half   2 closed  3 happy   4 wide   5 soft   6 stern  7 tears
//   8 smile  9 talk  10 open   11 oh     12 flat  13 sad   14 grin  15 pout

#include "actor.gdshaderinc"
#include "expression.gdshaderinc"

uniform sampler2D line_sheet : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D mask_sheet : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D iris_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D shade_map : filter_linear_mipmap_anisotropic, repeat_disable, hint_default_white;
uniform vec2 iris_size = vec2(0.485, 0.675);
uniform vec2 iris_mid = vec2(0.484, 0.485);
instance uniform float blush : hint_range(0.0, 1.0), instance_index(8) = 0.0;

varying float wet;       // eyes stay bright in shade
varying vec3 right;

void fragment() {
	if (faded(FRAGCOORD.xy, -VERTEX.z)) {
		discard;
	}
	vec2 here = so_far((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz);
	if (here.x < 0.5) {
		discard;
	}
	EMISSION = BURN * here.y * here.y;
	vec3 c = ink_free(COLOR.rgb) * tint.rgb;
	vec2 h = (UV - 0.5) * vec2(0.28, 0.34);
	float front = step(UV2.x, -0.015);
	float s = h.x >= 0.0 ? 1.0 : -1.0;
	wet = 0.0;
	vec2 marks = (h + vec2(0.0, 0.050)) / vec2(0.18, -0.18) + 0.5;
	float freckles = drawing(mask_sheet, 8.0, marks).b * inside(marks) * front;
	c *= mix(vec3(1.0), vec3(0.69, 0.42, 0.38), freckles);

	if (blush > 0.001) {                         // warm cheeks, a little over the nose, and the strokes one draws for it
		vec2 k = vec2(h.x * s, h.y) - vec2(eye_at.x + 0.010, eye_at.y - 0.036);
		float cheek = exp(-dot(k / vec2(0.034, 0.017), k / vec2(0.034, 0.017)));
		vec2 bridge = vec2(h.x / 0.060, (h.y - eye_at.y + 0.030) / 0.012);
		float nose = 0.55 * exp(-dot(bridge, bridge));
		c = mix(c, c * vec3(1.02, 0.52, 0.47), clamp(cheek + nose, 0.0, 1.0) * front * blush * 0.80);
		float line = abs(fract((k.x * 0.88 + k.y * 0.50) / 0.0088) - 0.5);
		float stroke = smoothstep(0.17, 0.11, line) * smoothstep(1.0, 0.86, length(k / vec2(0.021, 0.0085)));
		c = mix(c, vec3(0.70, 0.15, 0.12), stroke * front * blush * 0.55);
	}

	vec2 uv = eye_coords(h);
	float cell = s > 0.0 ? eyes.x : eyes.y;
	vec2 lids = lid_coords(uv, cell);
	float on = inside(lids) * front;
	vec4 m = drawing(mask_sheet, cell, lids) * on;
	vec4 ink = drawing(line_sheet, cell, lids);
	ink.a *= on;
	vec3 white = mix(vec3(0.97, 0.955, 0.935), vec3(0.57, 0.59, 0.77), m.g);
	float small = cell > 3.5 && cell < 4.5 ? 0.88 : 1.0;
	vec2 look = gaze * vec2(s, 1.0);
	vec2 mid = iris_mid + look * vec2(0.093, -0.065);
	vec2 iuv = (uv - mid) / (iris_size * small) + 0.5;
	vec4 iris = texture(iris_tex, clamp(iuv, 0.0, 1.0)) * inside(iuv);
	vec2 q = uv - mid + look * vec2(0.027, -0.018);
	float big = spark_at(q - vec2(-0.103 * s, -0.116), vec2(0.048, 0.059));
	float low = spark_at(q - vec2(0.097 * s, 0.144), vec2(0.030, 0.022));
	float dot_ = spark_at(q - vec2(-0.042 * s, -0.151), vec2(0.013, 0.016));
	// A cel shadow under the lash and an arc of refracted light inside the dark rim.
	float shade = smoothstep(0.36, 0.59, m.g);
	float arc = (1.0 - smoothstep(0.022, 0.057, abs(length(iuv - 0.5) - 0.337))) * smoothstep(0.54, 0.78, iuv.y);
	vec3 jewel = iris.rgb * (0.90 - 0.38 * shade) + arc * (0.12 + 0.26 * iris.rgb);
	vec3 e = mix(white, jewel, iris.a);
	e = mix(e, vec3(1.08, 1.06, 1.02), max(big, max(low * 0.83, dot_ * 0.92)) * iris.a);
	c = mix(c, e, m.r);
	c = mix(c, ink.rgb, ink.a);
	wet = max(m.r, ink.a);

	vec2 muv = lip_coords(h);
	vec4 lip = drawing(line_sheet, mouth, muv);
	c = mix(c, lip.rgb, lip.a * inside(muv) * front);

	// A little red reflected from the cheek under the tip of the nose.
	vec2 nose = vec2(h.x / 0.009, (h.y + 0.058) / 0.0032);
	float tip = 1.0 - smoothstep(0.10, 1.18, length(nose));
	c *= mix(vec3(1.0), vec3(0.77, 0.49, 0.46), tip * front);
	ALBEDO = c;
	right = TANGENT;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 hair = texture(shade_map, vec2(UV.x, 1.0 - UV.y)).rgb;
		float side = clamp(dot(LIGHT, normalize(right)) / 0.62, -1.0, 1.0);
		float fringe = mix(hair.g, side > 0.0 ? hair.r : hair.b, abs(side));
		fringe = mix(1.0, smoothstep(0.38, 0.62, fringe), step(UV2.x, 0.02));
		float w = dot(NORMAL, LIGHT) * 0.5 + 0.5;
		float lit = smoothstep(turn - softness, turn + softness, w) * in_sun;
		float near = smoothstep(turn - edge_width * 1.5, turn + softness, w) * in_sun;
		// Shadows on the forehead and the cheek are two different colours.
		// Keep the shadow under the fringe lighter, especially over the eyes.
		vec3 shade = shade_tint.rgb * vec3(1.07, 0.94, 0.94);
		vec3 warm = mix(shade, edge_tint.rgb, 0.16);
		vec3 key = mix(vec3(0.92, 0.87, 0.91), vec3(1.0), smoothstep(0.33, 0.85, w));
		vec3 k = mix(mix(shade, warm, near), key, lit);
		k = mix(k, mix(shade, vec3(1.0), 0.24), (1.0 - fringe) * lit);
		k = mix(k, mix(shade, vec3(1.0), 0.56 + 0.44 * lit * fringe), wet);
		// Warm triangular accent on the far side of the nose. It follows the
		// head, flips with the light and stays off the profile and eyes.
		vec2 h = (UV - 0.5) * vec2(0.28, 0.34);
		float height = (h.y + 0.059) / 0.014;
		float nose = abs((h.x + side * 0.004) / 0.007) + abs(height - 0.35) * 1.25;
		nose = (1.0 - smoothstep(0.57, 0.84, nose)) * step(UV2.x, -0.10) * abs(side) * in_sun;
		k *= mix(vec3(1.0), vec3(0.90, 0.72, 0.73), nose * (1.0 - wet));
		DIFFUSE_LIGHT += k * LIGHT_COLOR / PI;
		float facing = 1.0 - max(dot(NORMAL, VIEW), 0.0);
		DIFFUSE_LIGHT += smoothstep(0.56, 0.79, facing) * smoothstep(0.38, 0.62, w) * rim * in_sun * (1.0 - wet) * LIGHT_COLOR / PI;
	} else {
		DIFFUSE_LIGHT += smoothstep(0.42, 0.56, dot(NORMAL, LIGHT) * 0.5 + 0.5) * lamplight(ATTENUATION) * LIGHT_COLOR / PI;
	}
}
