shader_type spatial;
render_mode ambient_light_disabled, specular_disabled, cull_disabled;
// Running water. UV.x across, UV.y metres downstream, COLOR.r = how steep it is.

#include "valley.gdshaderinc"

uniform vec4 shallow : source_color = vec4(0.47, 0.80, 0.80, 1.0);
uniform vec4 deep : source_color = vec4(0.17, 0.48, 0.58, 1.0);
uniform vec4 sky_tone : source_color = vec4(0.70, 0.86, 0.95, 1.0);
uniform float ice : hint_range(0.0, 1.0) = 0.0;

varying float sky;

void vertex() {
	vec3 at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	sky = cloud_at(at.xz);
}

void fragment() {
	float steep = COLOR.r;
	// Give both currents a constant clock. Multiplying time by the local
	// slope stretches the pattern across bends as the day goes on.
	float t = TIME * 0.80;
	float x = UV.x * 2.0 - 1.0;
	float bend = (texture(valley_noise, vec2(UV.x * 0.2, UV.y * 0.05 - t * 0.04)).r - 0.5) * 0.22;
	float a = texture(valley_noise, vec2((UV.x + bend) * 0.62, UV.y * 0.040 - t * 0.075)).g;
	float b = texture(valley_noise, vec2((UV.x - bend) * 1.10 + 0.4, UV.y * 0.085 - t * 0.17)).r;
	float rush = texture(valley_noise, vec2(UV.x * 0.74 - bend, UV.y * 0.080 - t * 0.27)).g;
	b = mix(b, rush, steep);
	float streak = a * 0.55 + b * 0.45;
	vec3 c = mix(deep.rgb * vec3(0.72, 0.78, 0.96), shallow.rgb, clamp(smoothstep(0.15, 0.95, abs(x)) * 0.75 + (streak - 0.45) * 1.6, 0.0, 1.0));
	float thread = 1.0 - smoothstep(0.0, 0.020 + 0.045 * steep, abs(a - b + 0.03));
	float white = max(thread * 0.75, smoothstep(0.70 - steep * 0.17, 0.76 - steep * 0.13, streak));
	white = max(white, smoothstep(0.80, 0.95, abs(x) + (b - 0.5) * 0.35));
	float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	c = mix(c, vec3(0.94, 0.985, 1.0), white * mix(0.50, 0.86, steep));
	// A strip of ice stays on the banks while the centre still runs.
	float edge = smoothstep(0.95 - snow_amount * 0.36, 1.0, abs(x) + (a - 0.5) * 0.15);
	float frozen = max(ice, snow_amount * edge * (1.0 - steep));
	ALBEDO = mix(c, vec3(0.80, 0.90, 0.98), frozen);
	EMISSION = sky_tone.rgb * pow(1.0 - facing, 3.0) * 0.32 * (1.0 - white) * (1.0 - frozen);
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
