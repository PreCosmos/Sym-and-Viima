shader_type spatial;
render_mode ambient_light_disabled, specular_disabled, cull_disabled;
// Still water in small things: a spring, a basin, a tub. The colours come with the
// model; what moves is the light in it.

#include "valley.gdshaderinc"

uniform vec4 sky_tone : source_color = vec4(0.76, 0.90, 0.97, 1.0);
uniform float ice : hint_range(0.0, 1.0) = 0.0;

varying float sky;
varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	sky = cloud_at(at.xz);
}

void fragment() {
	float t = TIME * 0.022;
	vec2 p = at.xz * 0.30;
	float a = texture(valley_noise, p + vec2(t, t * 0.6)).r;
	float b = texture(valley_noise, p * 1.35 - vec2(t * 0.7, -t) + 0.37).g;
	float net = 1.0 - smoothstep(0.0, 0.055, abs(a - b));         // the net of light on the ground of clear water
	float swell = (a + b) * 0.5;
	float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	vec3 c = COLOR.rgb * (0.86 + 0.34 * swell);
	c = mix(c, vec3(0.90, 0.985, 0.98), net * 0.38);
	ALBEDO = mix(c, vec3(0.86, 0.94, 0.99), ice * 0.7);
	EMISSION = sky_tone.rgb * pow(1.0 - facing, 3.0) * 0.40;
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
