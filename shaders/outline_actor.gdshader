shader_type spatial;
render_mode cull_front, unshaded, shadows_disabled;
// Ink line for people. The import script stores each point's true surface
// direction in TANGENT (it gets skinned with the body), because NORMAL is
// deliberately calmed down for shading and would tear the line apart.

global uniform float daylight;

uniform float width : hint_range(0.0, 8.0) = 1.9;      // pixels at 1080p
uniform vec4 ink : source_color = vec4(0.24, 0.10, 0.16, 1.0);
uniform float keep : hint_range(0.0, 1.0) = 0.42;      // surface colour that stays in the ink
uniform bool use_normal = false;                       // faces keep something else in TANGENT
uniform float dark : hint_range(0.0, 1.0) = 0.34;
instance uniform float in_sun : hint_range(0.0, 1.0), instance_index(0) = 1.0;
instance uniform float presence : hint_range(0.0, 1.0), instance_index(1) = 1.0;
instance uniform vec4 made : instance_index(2) = vec4(0.0, 0.0, 0.0, -1.0);   // where they begin, and how far they have got (w < 0: all there)

// Somebody who is only just coming true, out of light. x: is this point of them here
// yet? y: how brightly the edge of it burns.
vec2 so_far(vec3 p) {
	if (made.w < 0.0) {
		return vec2(1.0, 0.0);
	}
	float rag = sin(p.x * 43.0 + p.y * 21.0) * sin(p.y * 37.0 - p.z * 29.0) * 0.030 + sin(p.x * 121.0 - p.z * 97.0) * 0.008;
	float k = made.w - distance(p, made.xyz) + rag;
	return vec2(step(0.0, k), smoothstep(0.17, 0.0, k));
}

uniform bool is_hair = false;                          // the tips move, and the line goes along
instance uniform vec3 toss : instance_index(9) = vec3(0.0);

void vertex() {
	if (is_hair) {
		VERTEX += toss * UV.y * UV.y;
	}
	float d = max(0.05, -(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z);
	float px = 2.0 / (abs(PROJECTION_MATRIX[1][1]) * 1080.0);
	float thin = mix(1.0, 0.30, smoothstep(5.0, 40.0, d)) * mix(0.62, 1.0, smoothstep(0.4, 2.2, d));
	float pool = mix(1.35, 0.85, COLOR.a);              // ink gathers in the creases
	bool shadow_pass = PROJECTION_MATRIX[3][3] > 0.5;
	if (!shadow_pass) {
		VERTEX += normalize(use_normal ? NORMAL : TANGENT) * px * width * thin * pool * d;
	}
}

void fragment() {
	float left = presence * smoothstep(0.22, 0.62, -VERTEX.z);
	if (left < 0.999 && fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715)))) > left) {
		discard;
	}
	vec2 here = so_far((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz);
	if (here.x < 0.5) {
		discard;
	}
	vec3 c = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2));
	ALBEDO = mix(ink.rgb, c * c * 0.9 + c * 0.1, keep) * dark * 1.6 * mix(0.35, 1.0, daylight) * mix(0.8, 1.0, in_sun) + vec3(2.0, 1.40, 0.55) * here.y * here.y;
}
