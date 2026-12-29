shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled;
// Hair out of single strands: narrow ribbons, each with a will of its own.
// UV = (which strand, and which edge of it; root to tip). UV2.x = half its width in
// millimetres (negative for centred guides), UV2.y = across the parent lock.
// TANGENT = the way the strand runs, and it bends
// with the head. The shine is the one real hair has: it lies across the strands and
// slides along them when somebody turns.

#include "actor.gdshaderinc"
#include "fibres.gdshaderinc"

uniform vec4 shine : source_color = vec4(1.0, 0.95, 0.90, 1.0);
uniform float shine_amount : hint_range(0.0, 2.0) = 0.62;
uniform float glow : hint_range(0.0, 1.0) = 0.35;       // light that comes through from behind
uniform float breeze : hint_range(0.0, 0.02) = 0.0022;

uniform float copy = 0.0;               // every layer is the same hairs again, each moved a little: see tresses.gd
uniform float slim = 1.0;               // the more layers, the thinner each hair
uniform float spread = 0.0032;
instance uniform vec3 thinning : instance_index(13) = vec3(0.0);

varying float ao;
varying float own;
varying vec3 along;
varying vec3 surface;
varying float wispy;

float dice(float x) {
	return fract(sin(x * 127.1) * 43758.5453);
}

void vertex() {
	ao = COLOR.a;
	float id = floor(UV.x);
	own = dice(id);
	float edge = fract(UV.x) < 0.5 ? -1.0 : 1.0;
	vec3 t = normalize(TANGENT);
	vec3 n = normalize(NORMAL);
	vec3 across = normalize(cross(n, t));
	bool beard = UV.y < -0.5;
	float u = beard ? UV.y + 2.0 : UV.y;
	float free = u * u;
	float width = abs(UV2.x) * 0.001;
	if (UV2.x > 0.0) {
		VERTEX -= across * width * edge;
	}
	float wide = width * mix(slim, copy < thinning.z ? thinning.x : 0.0, thinning.y);
	float seed = dice(id * 1.377 + copy * 5.71);
	// Most children follow a shared guide. A small population lifts away
	// from it in arcs and is blown further than the rest.
	wispy = smoothstep(0.94, 1.0, seed) * (1.0 - wetness);
	float fly = wispy * sin(2.75 * u) * smoothstep(0.0, 0.38, u);
	VERTEX += n * ((beard ? 0.0025 : 0.008) * fly);
	if (copy > 0.5) {
		float a = dice(id * 0.731 + copy * 17.13);
		float c = dice(id * 0.219 + copy * 41.9);
		own = dice(id * 0.533 + copy * 9.37);
		float wave = sin(u * (2.5 + 5.0 * c) + a * 40.0) * 0.35 * smoothstep(0.0, 0.3, u);
		float spread_now = spread * mix(1.0, 0.44, wetness) * mix(0.5, 1.35, u) * (beard ? 0.57 : 1.0);
		VERTEX += across * ((a - 0.5) * 2.0 + wave) * spread_now;
		VERTEX += n * (seed - 0.44) * spread_now * 0.55;
		float ends = mix(0.63, 1.11, c);
		wide *= 1.0 - smoothstep(ends - 0.26, ends, u);
	}
	float wind_speed = length(hair_wind);
	float ripple = sin(TIME * (2.8 + 0.45 * own) + id * 0.89 - u * 6.0);
	float loose = (0.25 + 0.5 * own + 1.65 * wispy) * (1.0 - 0.52 * wetness) * (beard ? 0.15 : 1.0);
	VERTEX += comb(UV.y) + (hair_wind * (0.8 + 0.55 * ripple) + across * ripple * (0.12 + wind_speed)) * breeze * loose * free;
	UV.y = u;
	// Turn each ribbon about the strand so that it retains a fine silhouette
	// at glancing angles. Its lighting normal stays with the lock.
	vec3 at = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 toward = -normalize(at) * mat3(MODELVIEW_MATRIX);
	vec3 span = cross(toward, t);
	span /= max(length(span), 0.001);
	float d = max(0.05, -at.z);
	float half_px = d / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
	float fill = smoothstep(0.0, 0.000083, wide);
	float radius = max(wide * (1.0 - 0.42 * wispy), half_px * mix(0.88, 0.56, free) * fill);
	VERTEX += span * radius * edge;
	along = normalize(mat3(MODELVIEW_MATRIX) * t);
	surface = normalize(MODELVIEW_NORMAL_MATRIX * n);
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
	NORMAL = normalize(surface);
	float lock = 1.0 - smoothstep(0.61, 1.08, abs(UV2.y));
	float root = mix(0.74, 1.0, smoothstep(0.0, 0.32, UV.y));
	ALBEDO = ink_free(COLOR.rgb) * tint.rgb * mix(0.80, 1.16, own) * mix(0.72, 1.08, lock) * root * (1.0 - 0.28 * wetness);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	float w = dot(NORMAL, LIGHT) * 0.5 + 0.5;
	vec3 t = normalize(along);
	float side = sqrt(max(0.0, 1.0 - pow(abs(dot(t, LIGHT)), 2.0)));
	float occ = mix(0.22, 1.0, ao);
	vec3 sheen = hair_sheen(t, NORMAL, LIGHT, VIEW, ALBEDO, shine.rgb, 0.045 + 0.068 * own, 0.82 + 0.46 * own);
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 scattered = mix(shade_tint.rgb, vec3(1.0), smoothstep(0.16, 0.83, w) * in_sun) * (0.52 + 0.48 * side);
		DIFFUSE_LIGHT += mix(cel(NORMAL, LIGHT, ao, in_sun), scattered * occ, 0.58) * LIGHT_COLOR / PI;
		float day = smoothstep(0.22, 0.67, w) * mix(0.18, 1.0, in_sun) * occ;
		float crown = mix(1.0, 0.48, smoothstep(0.36, 0.85, UV.y));
		SPECULAR_LIGHT += sheen * shine_amount * day * crown * LIGHT_COLOR / PI;
		// Transmitted sunlight shows the pigment in a wisp, strongest at
		// the silhouette and in hairs that have lifted clear of the lock.
		float through = pow(max(0.0, dot(VIEW, -LIGHT)), 5.0);
		float edge = smoothstep(0.36, 0.97, 1.0 - abs(dot(NORMAL, VIEW)));
		vec3 amber = sqrt(ALBEDO) * vec3(1.0, 0.78, 0.64);
		SPECULAR_LIGHT += amber * (0.17 + through) * (edge + wispy) * glow * in_sun * occ * LIGHT_COLOR / PI;
	} else {
		float local = lamplight(ATTENUATION) * smoothstep(0.18, 0.83, w) * occ;
		DIFFUSE_LIGHT += local * (0.48 + 0.52 * side) * LIGHT_COLOR / PI;
		SPECULAR_LIGHT += sheen * shine_amount * local * LIGHT_COLOR / PI;
	}
}
