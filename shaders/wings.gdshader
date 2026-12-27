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
	float t = TIME * beat * (0.85 + luck * 0.3) + luck * 20.0;
	float flap = sin(t) * mix(1.0, smoothstep(-0.2, 0.5, sin(TIME * 0.9 + luck * 9.0)), glide);
	float a = flap * swing + 0.25;
	float side = sign(VERTEX.x);
	float d = abs(VERTEX.x);
	VERTEX.x = side * d * cos(a * COLOR.r);
	VERTEX.y += d * sin(a * COLOR.r);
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
