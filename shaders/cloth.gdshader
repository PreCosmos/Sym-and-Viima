shader_type spatial;
render_mode cull_back, ambient_light_disabled, specular_disabled;
// Skin, cloth, leather and metal. The rest position travels in UV + UV2.x, so
// weave is mapped from three sides with no seams and does not swim when the
// body moves.

#include "actor.gdshaderinc"

uniform sampler2D weave : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform float weave_scale = 14.0;
uniform float weave_amount : hint_range(0.0, 1.0) = 0.0;
uniform float gloss : hint_range(0.0, 1.0) = 0.0;
uniform float gloss_size : hint_range(0.5, 0.999) = 0.93;
uniform float dissolve : hint_range(0.0, 1.0) = 0.0;
uniform float forward = 0.0;             // metres: seen from the front it shows through whatever is that close before it

uniform sampler2D painting : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float painted : hint_range(0.0, 1.0) = 0.0;     // concept art laid over a person (art/blender/dressing.py); CUSTOM0.x < 0: no brush got there
varying vec2 art_at;

varying vec3 rest;
varying float ao;

void vertex() {
	rest = vec3(UV, UV2.x);
	art_at = CUSTOM0.xy;
	ao = mix(COLOR.a, 1.0, 0.35 * painted * step(0.0, CUSTOM0.x));
	if (forward > 0.0) {
		vec3 at = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
		float front = smoothstep(0.25, 0.6, dot(normalize(MODELVIEW_NORMAL_MATRIX * NORMAL), -normalize(at)));
		vec4 here = PROJECTION_MATRIX * vec4(at, 1.0);
		vec4 near = PROJECTION_MATRIX * vec4(at * max(0.1, 1.0 - forward * front / length(at)), 1.0);
		here.z = near.z / near.w * here.w;
		POSITION = here;
	} else {
		POSITION = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	}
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
	c = mix(c, texture(painting, art_at).rgb * tint.rgb, painted * step(0.0, art_at.x));
	if (weave_amount > 0.0) {
		vec3 rn = cross(dFdx(rest), dFdy(rest));
		rn = abs(rn) / max(length(rn), 1e-12);
		rn = pow(rn, vec3(4.0));
		rn /= max(rn.x + rn.y + rn.z, 1e-5);
		float w = texture(weave, rest.yz * weave_scale).r * rn.x + texture(weave, rest.xz * weave_scale).r * rn.y
				+ texture(weave, rest.xy * weave_scale).r * rn.z;
		c *= 1.0 + (w - 0.5) * 2.0 * weave_amount;
	}
	ALBEDO = c;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	vec3 l = LIGHT;
	if (LIGHT_IS_DIRECTIONAL) {
		if (flatten_light > 0.0) {
			vec3 up = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
			l = normalize(l - up * dot(l, up) * flatten_light);
		}
		DIFFUSE_LIGHT += cel(NORMAL, l, ao, in_sun) * LIGHT_COLOR / PI;
		float facing = 1.0 - max(dot(NORMAL, VIEW), 0.0);
		float r = smoothstep(0.58, 0.70, facing) * smoothstep(0.42, 0.65, dot(NORMAL, l) * 0.5 + 0.5);
		DIFFUSE_LIGHT += r * rim * mix(0.25, 1.0, in_sun) * ao * LIGHT_COLOR / PI;
		// A soft nap at the edge of fabric, strongest on wool.
		float fibre = smoothstep(0.25, 0.92, facing) * weave_amount * ao;
		SPECULAR_LIGHT += fibre * (0.25 + 0.6 * in_sun) * mix(ALBEDO, vec3(1.0), 0.48) * LIGHT_COLOR / PI;
		if (gloss > 0.0) {
			float h = dot(NORMAL, normalize(l + VIEW));
			float sparkle = smoothstep(gloss_size, gloss_size + 0.018, h) * 0.44 + smoothstep(0.966, 0.987, h) * 0.72;
			SPECULAR_LIGHT += sparkle * gloss * in_sun * mix(vec3(1.0), ALBEDO, gloss * 0.35) * LIGHT_COLOR / PI;
		}
	} else {
		float w = dot(NORMAL, l) * 0.5 + 0.5;
		DIFFUSE_LIGHT += smoothstep(0.42, 0.56, w) * lamplight(ATTENUATION) * LIGHT_COLOR / PI;
	}
}
