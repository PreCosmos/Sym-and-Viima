shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled, shadows_disabled;
// Butterflies near the ground and swallows high up: two flat wings that beat.
// COLOR of the mesh: r = how far from the body, b = 1 on the body.

#include "valley.gdshaderinc"

uniform vec4 tone_a : source_color = vec4(1.0, 0.95, 0.80, 1.0);
uniform vec4 tone_b : source_color = vec4(0.45, 0.65, 0.95, 1.0);
uniform float beat = 11.0;
uniform float swing = 1.05;
uniform float glide : hint_range(0.0, 1.0) = 0.0;       // swallows rest their wings

varying vec3 tone;

void vertex() {
	float luck = fract(float(INSTANCE_ID) * 0.6180339 + 0.13);
	float t = TIME * beat * mix(1.38, 2.45, glide) * (0.85 + luck * 0.3) + luck * 20.0;
	float cycle = sin(TIME * (1.52 + luck * 0.58) + luck * 9.0);
	float effort = mix(0.85 + 0.15 * cycle, smoothstep(-0.24, 0.45, cycle), glide);
	// Swallows fold at the wrist on the return stroke, then stretch out
	// into a glide. The butterflies close both wings almost upright.
	float phase = t - 0.18 * cos(t);
	float elbow = mix(0.43, 0.12, glide) + sin(phase) * swing * effort;
	float tip = mix(0.46, 0.06, glide) + sin(phase - mix(0.16, 0.70, glide)) * swing * effort;
	float outer = smoothstep(0.48, 1.0, COLOR.r) * 0.61;
	float side = sign(VERTEX.x);
	float d = abs(VERTEX.x);
	vec2 span = mix(vec2(cos(elbow), sin(elbow)), vec2(cos(tip), sin(tip)), outer);
	VERTEX.x += (span.x - 1.0) * side * d * (1.0 - COLOR.b);
	VERTEX.y += d * span.y * (1.0 - COLOR.b);
	VERTEX.y -= mix(0.007, 0.025, glide) * sin(phase - 0.48) * effort;
	tone = mix(tone_a.rgb, tone_b.rgb, step(0.5, luck));
	tone = mix(tone, vec3(0.05, 0.03, 0.05), COLOR.b);
	tone *= mix(1.0, 0.45, smoothstep(0.72, 0.95, COLOR.g));
}

void fragment() {
	ALBEDO = tone;
	ROUGHNESS = 1.0;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += scene_light(0.8, 1.0, 1.0, 0.1) * LIGHT_COLOR / PI;
	}
}
