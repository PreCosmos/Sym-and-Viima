shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled, shadows_disabled;
// Things that drift through the air: leaves, petals, snowflakes. Solid cards that
// tumble. kind: 0 leaf, 1 petal, 2 flake.

#include "valley.gdshaderinc"

uniform int kind = 0;
uniform vec4 tone_a : source_color = vec4(0.88, 0.42, 0.18, 1.0);
uniform vec4 tone_b : source_color = vec4(0.95, 0.72, 0.25, 1.0);

varying vec3 tone;
varying float left;

void vertex() {
	float luck = fract(INSTANCE_CUSTOM.x * 1.731 + float(INSTANCE_ID) * 0.6180339);
	float t = TIME * (1.6 + luck * 1.9) + luck * 40.0;
	// Let passing bits of colour slip away before they can cover a face.
	VERTEX *= smoothstep(0.30, 1.2, distance(CAMERA_POSITION_WORLD, MODEL_MATRIX[3].xyz));
	if (kind < 2) {
		float flutter = sin(t * 2.35 + luck * 5.0) * wind.z;
		float a = sin(t) * 1.1 + flutter * 0.37;
		float b = t * 0.7 + luck * 6.0;
		mat3 rx = mat3(vec3(1.0, 0.0, 0.0), vec3(0.0, cos(a), sin(a)), vec3(0.0, -sin(a), cos(a)));
		mat3 ry = mat3(vec3(cos(b), 0.0, -sin(b)), vec3(0.0, 1.0, 0.0), vec3(sin(b), 0.0, cos(b)));
		VERTEX = ry * rx * vec3(VERTEX.x, VERTEX.x * (UV.y - 0.5) * (0.48 + 0.40 * flutter), VERTEX.y);
		NORMAL = ry * rx * vec3(0.0, 1.0, 0.0);
	} else {
		float s = length(MODEL_MATRIX[0].xyz);
		MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * s, INV_VIEW_MATRIX[1] * s, INV_VIEW_MATRIX[2] * s, MODEL_MATRIX[3]);
	}
	tone = mix(tone_a.rgb, tone_b.rgb, luck);
	left = COLOR.a;
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float inside;
	vec3 c = tone;
	if (kind == 0) {
		float x = p.x + 0.10 * p.y * p.y;
		float width = 0.63 * sqrt(max(0.0, 1.0 - p.y * p.y)) * (1.0 - 0.35 * p.y);
		inside = width * (0.94 + 0.06 * sin(16.0 * p.y)) - abs(x);
		c *= mix(vec3(0.78, 0.66, 0.84), vec3(1.19, 1.14, 0.90), smoothstep(-0.08, 0.05, x));
		c *= 0.76 + 0.24 * smoothstep(0.012, 0.052, abs(x));
	} else if (kind == 1) {
		inside = 0.86 - length(p * vec2(1.25, 1.0)) - 0.25 * smoothstep(0.25, 0.0, abs(p.x)) * step(0.0, -p.y) * -p.y;
		c *= mix(vec3(1.0), vec3(0.97, 0.61, 0.75), smoothstep(-0.2, 0.8, p.y + p.x * 0.45));
	} else {
		inside = 0.80 - length(p);
	}
	if (inside < 0.0 || left < 0.05) {
		discard;
	}
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	ALBEDO = c;
	ROUGHNESS = 1.0;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		float w = kind == 2 ? 1.0 : abs(dot(NORMAL, LIGHT)) * 0.6 + 0.4;
		DIFFUSE_LIGHT += scene_light(w, smoothstep(0.2, 0.7, ATTENUATION), 1.0, 0.1) * LIGHT_COLOR / PI;
	} else {
		DIFFUSE_LIGHT += lamplight(ATTENUATION) * LIGHT_COLOR / PI;
	}
}
