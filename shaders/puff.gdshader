shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled, shadows_disabled;
// A billow of smoke on a flat card. COLOR.a is how much of it is left: it never
// fades, it comes apart. Solid, so that the Invi can bend it.

#include "valley.gdshaderinc"

uniform vec4 tone : source_color = vec4(0.9, 0.88, 0.92, 1.0);
uniform float ragged : hint_range(0.0, 1.0) = 0.35;

varying float left;
varying float luck;

void vertex() {
	float a = INSTANCE_CUSTOM.x;
	float s = length(MODEL_MATRIX[0].xyz);
	mat4 w = mat4(normalize(INV_VIEW_MATRIX[0]) * s, normalize(INV_VIEW_MATRIX[1]) * s, normalize(INV_VIEW_MATRIX[2]) * s, MODEL_MATRIX[3]);
	MODELVIEW_MATRIX = VIEW_MATRIX * w;
	left = COLOR.a;
	luck = a;
}

// A handful of balls stuck together: each has its own light side.
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float grain = texture(valley_noise, p * 0.23 + luck * 0.37).r - 0.5;
	p *= 1.0 + grain * ragged * 0.55;
	float worn = (1.0 - left) * (0.55 + grain * 1.6);                     // it comes apart from the outside
	float top = -1.0;
	vec3 n = vec3(0.0, 0.0, 1.0);
	for (int i = 0; i < 6; i++) {
		float k = float(i);
		float a = luck + k * 1.257 + sin(luck * 3.0 + k * 2.1) * 0.35;
		vec2 at = i == 5 ? vec2(0.0) : vec2(cos(a), sin(a)) * (0.40 + 0.13 * sin(luck * 5.0 + k * 1.7));
		float size = (i == 5 ? 0.60 : 0.40 + 0.10 * sin(luck * 7.0 + k * 2.9)) - worn * 0.95;
		vec2 d = p - at;
		float z = size * size - dot(d, d);
		if (size > 0.02 && z > 0.0) {
			z = sqrt(z);
			if (z > top) {
				top = z;
				n = vec3(d.x, -d.y, z) / size;
			}
		}
	}
	if (top < 0.0) {
		discard;
	}
	NORMAL = normalize(mix(n, vec3(p.x, -p.y, 0.5), 0.28) + vec3(grain * 0.35, grain * 0.2, 0.0));
	ALBEDO = tone.rgb * mix(0.93, 1.03, smoothstep(0.0, 0.55, top));
	ROUGHNESS = 1.0;
}

void light() {
	float ndl = dot(NORMAL, LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += scene_light(ndl + 0.15, 1.0, 1.0, 0.06) * LIGHT_COLOR / PI;
	} else {
		DIFFUSE_LIGHT += smoothstep(-0.4, 0.6, ndl) * lamplight(ATTENUATION) * LIGHT_COLOR / PI;
	}
}
