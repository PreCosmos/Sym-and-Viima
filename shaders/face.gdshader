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

uniform sampler2D line_sheet : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D mask_sheet : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D iris_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D shade_map : filter_linear_mipmap_anisotropic, repeat_disable, hint_default_white;
uniform vec3 eye_at = vec3(0.0470, -0.0185, 0.0410);    // x, z, half size
uniform vec3 mouth_at = vec3(0.0, -0.0830, 0.0220);
uniform vec2 iris_size = vec2(0.60, 0.735);
uniform vec2 iris_mid = vec2(0.5, 0.480);
instance uniform vec2 eyes : instance_index(3) = vec2(0.0);                 // the person's left eye, right eye
instance uniform float mouth : instance_index(4) = 8.0;
instance uniform vec2 gaze : instance_index(5) = vec2(0.0);                 // -1..1, + = to their left / up
instance uniform float blush : hint_range(0.0, 1.0), instance_index(8) = 0.0;

varying float wet;       // eyes stay bright in shade
varying vec3 right;

vec2 on_sheet(float cell, vec2 uv) {
	return (vec2(mod(cell, 4.0), floor(cell / 4.0 + 0.01)) + clamp(uv, 0.004, 0.996)) * 0.25;
}

float inside(vec2 uv) {
	vec2 a = step(abs(uv - 0.5), vec2(0.496));
	return a.x * a.y;
}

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

	if (blush > 0.001) {                         // warm cheeks, a little over the nose, and the strokes one draws for it
		vec2 k = vec2(h.x * s, h.y) - vec2(eye_at.x + 0.010, eye_at.y - 0.036);
		float cheek = exp(-dot(k / vec2(0.034, 0.017), k / vec2(0.034, 0.017)));
		float nose = 0.55 * exp(-pow((h.y - eye_at.y + 0.030) / 0.012, 2.0) - pow(h.x / 0.060, 2.0));
		c = mix(c, c * vec3(1.02, 0.52, 0.47), clamp(cheek + nose, 0.0, 1.0) * front * blush * 0.80);
		float line = abs(fract((k.x * 0.88 + k.y * 0.50) / 0.0088) - 0.5);
		float stroke = smoothstep(0.17, 0.11, line) * smoothstep(1.0, 0.86, length(k / vec2(0.021, 0.0085)));
		c = mix(c, vec3(0.70, 0.15, 0.12), stroke * front * blush * 0.55);
	}

	vec2 uv = (vec2(h.x * s, h.y) - eye_at.xy) / eye_at.z * vec2(0.5, -0.5) + 0.5;
	float on = inside(uv) * front;
	float cell = s > 0.0 ? eyes.x : eyes.y;
	vec2 at = on_sheet(cell, uv);
	vec4 m = texture(mask_sheet, at) * on;
	vec4 ink = texture(line_sheet, at);
	ink.a *= on;
	vec3 white = mix(vec3(1.0, 0.985, 0.96), vec3(0.62, 0.66, 0.84), m.g * 0.80);
	float small = cell > 3.5 && cell < 4.5 ? 0.88 : 1.0;
	vec2 look = gaze * vec2(s, 1.0);
	vec2 mid = iris_mid + look * vec2(0.060, -0.045);
	vec2 iuv = (uv - mid) / (iris_size * small) + 0.5;
	vec4 iris = texture(iris_tex, clamp(iuv, 0.0, 1.0)) * inside(iuv);
	vec3 e = mix(white, iris.rgb * (1.0 - 0.45 * m.g), iris.a);
	vec2 q = uv - mid + look * vec2(0.022, -0.016);
	float big = smoothstep(1.06, 0.94, length((q - vec2(-0.110 * s, -0.140)) / vec2(0.078, 0.090)));
	float low = smoothstep(1.10, 0.88, length((q - vec2(0.110 * s, 0.150)) / vec2(0.042, 0.036)));
	float dot_ = smoothstep(1.15, 0.85, length((q - vec2(0.125 * s, -0.085)) / vec2(0.020, 0.022)));
	float pool = iris.a * smoothstep(0.02, 0.26, q.y) * smoothstep(0.30, 0.05, abs(q.x));     // light gathers at the bottom of an eye
	e += iris.rgb * pool * 0.45;
	e = mix(e, vec3(1.0), max(big, max(low * 0.90, dot_ * 0.75)));
	c = mix(c, e, m.r);
	c = mix(c, ink.rgb, ink.a);
	wet = max(m.r, ink.a);

	vec2 muv = (h - mouth_at.xy) / mouth_at.z * vec2(0.5, -0.5) + 0.5;
	vec4 lip = texture(line_sheet, on_sheet(mouth, muv));
	c = mix(c, lip.rgb, lip.a * inside(muv) * front);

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
		fringe = mix(1.0, smoothstep(0.42, 0.58, fringe), step(UV2.x, 0.02));
		float w = dot(NORMAL, LIGHT) * 0.5 + 0.5;
		float lit = smoothstep(turn - softness, turn + softness, w) * fringe * in_sun;
		float near = smoothstep(turn - edge_width - softness, turn - softness, w) * fringe * in_sun;
		vec3 shade = shade_tint.rgb * vec3(1.06, 0.98, 0.96);
		vec3 k = mix(mix(shade, mix(shade, edge_tint.rgb, 0.45), near), vec3(1.0), lit);
		k = mix(k, mix(shade, vec3(1.0), 0.45 + 0.55 * lit), wet);
		DIFFUSE_LIGHT += k * LIGHT_COLOR / PI;
		float facing = 1.0 - max(dot(NORMAL, VIEW), 0.0);
		DIFFUSE_LIGHT += smoothstep(0.66, 0.76, facing) * smoothstep(0.45, 0.62, w) * rim * in_sun * (1.0 - wet) * LIGHT_COLOR / PI;
	} else {
		DIFFUSE_LIGHT += smoothstep(0.42, 0.56, dot(NORMAL, LIGHT) * 0.5 + 0.5) * lamplight(ATTENUATION) * LIGHT_COLOR / PI;
	}
}
