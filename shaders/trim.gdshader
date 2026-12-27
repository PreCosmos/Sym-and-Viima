shader_type spatial;
render_mode cull_back, ambient_light_disabled, specular_disabled;
// Embroidered bands. UV = (repeats along, across). The picture's alpha is thread.

#include "actor.gdshaderinc"

uniform sampler2D motif : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 thread : source_color = vec4(1.0, 0.8, 0.4, 1.0);
uniform float gloss : hint_range(0.0, 1.0) = 0.35;

varying float ao;
varying float stitched;

void vertex() {
	ao = COLOR.a;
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
	float t = texture(motif, vec2(UV.x, 1.0 - UV.y)).a;
	stitched = t;
	ALBEDO = mix(ink_free(COLOR.rgb), thread.rgb, t) * tint.rgb;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += cel(NORMAL, LIGHT, ao, in_sun) * LIGHT_COLOR / PI;
		float h = dot(NORMAL, normalize(LIGHT + VIEW));
		SPECULAR_LIGHT += stitched * smoothstep(0.86, 0.93, h) * gloss * in_sun * LIGHT_COLOR / PI * 0.4;
	} else {
		DIFFUSE_LIGHT += smoothstep(0.42, 0.56, dot(NORMAL, LIGHT) * 0.5 + 0.5) * lamplight(ATTENUATION) * LIGHT_COLOR / PI;
	}
}
