shader_type spatial;
render_mode cull_front, unshaded, shadows_disabled;
// Ink line: the same mesh again, inside out and slightly fatter.
// Width is in pixels at 1080p, thinning with distance so far things stay clean.

global uniform float daylight;

uniform float width : hint_range(0.0, 8.0) = 2.2;
uniform vec4 ink : source_color = vec4(0.17, 0.10, 0.20, 1.0);
uniform float keep : hint_range(0.0, 1.0) = 0.28;     // how much surface colour stays in the ink
uniform bool smooth_uv2 = true;                       // static meshes carry smoothed normals in UV2
uniform float dissolve : hint_range(0.0, 1.0) = 0.0;

vec3 unfold(vec2 e) {
	e = e * 2.0 - 1.0;
	vec3 n = vec3(e, 1.0 - abs(e.x) - abs(e.y));
	float t = max(-n.z, 0.0);
	n.x += n.x >= 0.0 ? -t : t;
	n.y += n.y >= 0.0 ? -t : t;
	return normalize(n);
}

void vertex() {
	vec3 n = smooth_uv2 ? unfold(UV2) : NORMAL;
	float d = max(0.05, -(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z);
	float px = 2.0 / (abs(PROJECTION_MATRIX[1][1]) * 1080.0);   // Y is flipped in Vulkan
	float thin = mix(1.0, 0.25, smoothstep(12.0, 60.0, d));
	float scale = length(MODEL_MATRIX[0].xyz);
	bool shadow_pass = PROJECTION_MATRIX[3][3] > 0.5;           // sun shadows are orthographic
	if (!shadow_pass) {
		VERTEX += n * px * width * thin * d / max(scale, 0.001);
	}
}

void fragment() {
	if (dissolve > 0.02) {
		discard;
	}
	ALBEDO = mix(ink.rgb, pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2)) * 0.45, keep) * mix(0.35, 1.0, daylight);
}
