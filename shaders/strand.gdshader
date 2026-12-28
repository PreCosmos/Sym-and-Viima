shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled;
// Hair out of single strands: narrow ribbons, each with a will of its own.
// UV = (which strand, and which edge of it; root to tip). UV2.x = half its width in
// millimetres. TANGENT = the way the strand runs (tools/toon_import.gd), and it bends
// with the head. The shine is the one real hair has: it lies across the strands and
// slides along them when somebody turns.

#include "actor.gdshaderinc"

uniform vec4 shine : source_color = vec4(1.0, 0.95, 0.90, 1.0);
uniform float shine_amount : hint_range(0.0, 2.0) = 0.55;
uniform float glow : hint_range(0.0, 1.0) = 0.35;       // light that comes through from behind
uniform float breeze : hint_range(0.0, 0.02) = 0.0035;

uniform float copy = 0.0;               // every layer is the same hairs again, each moved a little: see tresses.gd
uniform float slim = 1.0;               // the more layers, the thinner each hair
uniform float spread = 0.0042;

instance uniform vec3 toss : instance_index(9) = vec3(0.0);

varying float ao;
varying float own;
varying vec3 along;

float dice(float x) {
	return fract(sin(x * 127.1) * 43758.5453);
}

void vertex() {
	ao = COLOR.a;
	float id = floor(UV.x);
	own = dice(id);
	float edge = fract(UV.x) < 0.5 ? -1.0 : 1.0;
	vec3 t = normalize(TANGENT);
	vec3 across = normalize(cross(NORMAL, t));
	float free = UV.y * UV.y;
	float wide = UV2.x * 0.001 * slim;
	if (copy > 0.5) {
		float a = dice(id * 0.731 + copy * 17.13);
		float b = dice(id * 1.377 + copy * 5.71);
		float c = dice(id * 0.219 + copy * 41.9);
		own = dice(id * 0.533 + copy * 9.37);
		float wave = sin(UV.y * (2.5 + 5.0 * c) + a * 40.0) * 0.35 * smoothstep(0.0, 0.3, UV.y);
		VERTEX += across * ((a - 0.5) * 2.0 + wave) * spread * mix(0.75, 1.9, UV.y);         // towards the tips neighbours mingle
		VERTEX += normalize(NORMAL) * (b * 1.15 - 0.45) * spread * 0.42;
		float ends = mix(0.62, 1.08, c);                     // and none is as long as the next
		wide *= 1.0 - smoothstep(ends - 0.30, ends, UV.y);
	}
	VERTEX += across * edge * (wide - UV2.x * 0.001);
	VERTEX += toss * free * (0.8 + 0.4 * own);
	float now = TIME * (0.9 + own * 0.8);
	VERTEX += (across * sin(now + own * 40.0 + UV.y * 3.0) + NORMAL * sin(now * 0.7 + own * 90.0)) * breeze * free * (0.5 + own);
	// Never narrower than a pixel, or it would glitter in the distance.
	float d = max(0.05, -(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z);
	float half_px = d / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
	VERTEX += across * edge * max(0.0, half_px * 1.05 - wide) * (1.0 - 0.6 * free) * step(0.00002, wide);
	along = normalize((MODELVIEW_MATRIX * vec4(t, 0.0)).xyz);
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
	if (!FRONT_FACING) {                 // the ribbon has no back: hair looks the same from everywhere
		NORMAL = -NORMAL;
	}
	ALBEDO = ink_free(COLOR.rgb) * tint.rgb * mix(0.80, 1.14, own);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

float across_light(vec3 t, vec3 h, float power) {
	float c = dot(t, h);
	return pow(sqrt(max(0.0, 1.0 - c * c)), power);
}

void light() {
	float w = dot(NORMAL, LIGHT) * 0.5 + 0.5;
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += cel(NORMAL, LIGHT, ao, in_sun) * LIGHT_COLOR / PI;
		vec3 h = normalize(LIGHT + VIEW);
		vec3 t = normalize(along + NORMAL * (own - 0.5) * 0.16);
		float first = across_light(normalize(t + NORMAL * 0.10), h, 190.0);
		float second = across_light(normalize(t - NORMAL * 0.12), h, 46.0) * (0.4 + 0.6 * own);
		float day = smoothstep(0.38, 0.66, w) * mix(0.25, 1.0, in_sun) * mix(0.35, 1.0, ao);
		// One band over the crown. Further down every curl of every lock would catch a dot of its own.
		float crown = 1.0 - smoothstep(0.22, 0.62, UV.y);
		SPECULAR_LIGHT += (shine.rgb * first * crown + ALBEDO * second * 0.9 * mix(0.35, 1.0, crown)) * shine_amount * day * LIGHT_COLOR / PI;
		float through = pow(max(0.0, dot(VIEW, -LIGHT)), 4.0) + 0.5 * smoothstep(0.55, 0.95, 1.0 - abs(dot(NORMAL, VIEW)));
		DIFFUSE_LIGHT += through * glow * in_sun * LIGHT_COLOR / PI;
	} else {
		DIFFUSE_LIGHT += smoothstep(0.36, 0.62, w) * lamplight(ATTENUATION) * LIGHT_COLOR / PI;
	}
}
