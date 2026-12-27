shader_type spatial;
render_mode ambient_light_disabled, specular_disabled, cull_disabled;
// Running water. UV.x across, UV.y metres downstream, COLOR.r = how steep it is.

#include "valley.gdshaderinc"

uniform vec4 shallow : source_color = vec4(0.47, 0.80, 0.80, 1.0);
uniform vec4 deep : source_color = vec4(0.17, 0.48, 0.58, 1.0);
uniform vec4 sky_tone : source_color = vec4(0.70, 0.86, 0.95, 1.0);
uniform float ice : hint_range(0.0, 1.0) = 0.0;

varying float sky;
varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	sky = cloud_at(at.xz);
}

void fragment() {
	float steep = COLOR.r;
	float t = TIME * mix(0.55, 1.5, steep) * (1.0 - ice * 0.8);
	float x = UV.x * 2.0 - 1.0;
	// Long threads down the current, and shorter ones that overtake them.
	float bend = (texture(valley_noise, vec2(UV.x * 0.2, UV.y * 0.05 - t * 0.04)).b - 0.5) * 0.16;
	float a = texture(valley_noise, vec2((UV.x + bend) * 0.62, UV.y * 0.040 - t * 0.075)).g;
	float b = texture(valley_noise, vec2((UV.x - bend) * 1.10 + 0.4, UV.y * 0.085 - t * 0.17)).r;
	float streak = a * 0.55 + b * 0.45;
	vec3 c = mix(deep.rgb, shallow.rgb, clamp(smoothstep(0.15, 0.95, abs(x)) * 0.75 + (streak - 0.45) * 1.6, 0.0, 1.0));
	float thread = 1.0 - smoothstep(0.0, 0.020 + 0.045 * steep, abs(a - b + 0.03));
	float white = max(thread * 0.75, smoothstep(0.70 - steep * 0.17, 0.76 - steep * 0.13, streak));
	white = max(white, smoothstep(0.80, 0.95, abs(x) + (b - 0.5) * 0.35));
	float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	c = mix(c, vec3(0.94, 0.985, 1.0), white * mix(0.50, 0.86, steep));
	ALBEDO = mix(c, vec3(0.80, 0.90, 0.98), ice * 0.75);
	EMISSION = sky_tone.rgb * pow(1.0 - facing, 3.0) * 0.45 * (1.0 - white);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += scene_light(dot(NORMAL, LIGHT) * 0.5 + 0.5, smoothstep(0.2, 0.8, ATTENUATION) * sky, 1.0, 0.08) * LIGHT_COLOR / PI;
	} else {
		DIFFUSE_LIGHT += lamplight(ATTENUATION) * LIGHT_COLOR / PI;
	}
}
