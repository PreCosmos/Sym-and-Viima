shader_type spatial;
render_mode cull_back, ambient_light_disabled, specular_disabled;
// UV = (across the lock, root to tip). Strands are streaks in that space, and the
// highlight is the jagged ring drawn hair always has: it follows the camera up
// and down but breaks up from lock to lock.

#include "actor.gdshaderinc"

uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec4 shine : source_color = vec4(1.0, 0.92, 0.82, 1.0);
uniform float shine_amount : hint_range(0.0, 2.0) = 0.85;
uniform float ring : hint_range(0.0, 1.0) = 0.74;
uniform float strands : hint_range(0.0, 1.0) = 0.13;

instance uniform vec3 toss : instance_index(9) = vec3(0.0);   // which way the tips are thrown right now, in metres (tresses.gd)

varying float ao;
varying vec3 head_n;

void vertex() {
	ao = COLOR.a;
	VERTEX += toss * UV.y * UV.y;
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
	float s1 = texture(noise, vec2(UV.x * 1.9, UV.y * 0.05)).g;
	float s2 = texture(noise, vec2(UV.x * 4.7 + 0.31, UV.y * 0.09)).b;
	float line = smoothstep(0.50, 0.30, s1) * 0.7 + smoothstep(0.46, 0.30, s2) * 0.5;
	c *= 1.0 - strands * line;
	c *= 1.0 + strands * 0.35 * smoothstep(0.62, 0.80, s1);
	ALBEDO = c;
	// ring highlight, measured on the view-space tilt of the surface
	float t = NORMAL.y * 0.5 + 0.5;
	float zig = abs(fract(UV.x * 1.6) - 0.5) * 2.0;
	float jag = (zig - 0.5) * 0.070 + (s1 - 0.5) * 0.10;
	float band = smoothstep(0.050, 0.022, abs(t - ring - jag)) * smoothstep(0.30, 0.75, NORMAL.z);
	band += 0.35 * smoothstep(0.018, 0.006, abs(t - ring + 0.085 - jag * 1.3)) * smoothstep(0.4, 0.8, NORMAL.z);
	head_n = vec3(band, s2, 0.0);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 lit = cel(NORMAL, LIGHT, ao, in_sun);
		DIFFUSE_LIGHT += lit * LIGHT_COLOR / PI;
		float w = dot(NORMAL, LIGHT) * 0.5 + 0.5;
		SPECULAR_LIGHT += shine.rgb * head_n.x * shine_amount * smoothstep(0.35, 0.62, w) * mix(0.25, 1.0, in_sun) * mix(0.4, 1.0, ao) * LIGHT_COLOR / PI * 0.5;
		float facing = 1.0 - max(dot(NORMAL, VIEW), 0.0);
		DIFFUSE_LIGHT += smoothstep(0.60, 0.74, facing) * smoothstep(0.40, 0.66, w) * rim * in_sun * LIGHT_COLOR / PI;
	} else {
		float w = dot(NORMAL, LIGHT) * 0.5 + 0.5;
		DIFFUSE_LIGHT += smoothstep(0.42, 0.56, w) * lamplight(ATTENUATION) * LIGHT_COLOR / PI;
	}
}
