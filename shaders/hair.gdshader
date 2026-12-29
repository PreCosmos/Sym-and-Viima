shader_type spatial;
render_mode cull_back, ambient_light_disabled, specular_disabled;
// The locks under the individual hairs. UV = (across the lock, root to tip).

#include "actor.gdshaderinc"
#include "fibres.gdshaderinc"

uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec4 shine : source_color = vec4(1.0, 0.92, 0.82, 1.0);
uniform float shine_amount : hint_range(0.0, 2.0) = 0.85;
uniform float strands : hint_range(0.0, 1.0) = 0.13;

varying float ao;
varying vec3 direction;
varying float tilt;

void vertex() {
	ao = COLOR.a;
	VERTEX += comb(UV.y);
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
	ALBEDO = c * (1.0 - 0.28 * wetness);
	// TANGENT holds the outline normal. Recover the direction of increasing
	// V from the deformed surface, correcting for mirrored UV islands.
	vec2 x = dFdx(UV);
	vec2 y = dFdy(UV);
	vec3 t = (dFdy(VERTEX) * x.x - dFdx(VERTEX) * y.x) * sign(x.x * y.y - x.y * y.x);
	direction = t / max(length(t), 1e-10);
	tilt = 0.05 + 0.06 * s2;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	float w = dot(NORMAL, LIGHT) * 0.5 + 0.5;
	float k = smoothstep(0.23, 0.76, w) * mix(0.22, 1.0, ao) * min(1.0, dot(direction, direction));
	float incident = LIGHT_IS_DIRECTIONAL ? mix(0.18, 1.0, in_sun) : lamplight(ATTENUATION);
	vec3 sheen = hair_sheen(direction, NORMAL, LIGHT, VIEW, ALBEDO, shine.rgb, tilt, 1.32);
	SPECULAR_LIGHT += sheen * (0.18 + 0.55 * shine_amount) * k * incident * LIGHT_COLOR / PI;
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 lit = cel(NORMAL, LIGHT, ao, in_sun);
		DIFFUSE_LIGHT += lit * LIGHT_COLOR / PI;
		float facing = 1.0 - max(dot(NORMAL, VIEW), 0.0);
		DIFFUSE_LIGHT += smoothstep(0.60, 0.74, facing) * smoothstep(0.40, 0.66, w) * rim * in_sun * LIGHT_COLOR / PI;
	} else {
		DIFFUSE_LIGHT += smoothstep(0.42, 0.56, w) * incident * LIGHT_COLOR / PI;
	}
}
