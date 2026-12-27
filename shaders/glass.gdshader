shader_type spatial;
render_mode blend_mix, cull_back, ambient_light_disabled, specular_disabled, shadows_disabled;
// Window glass for Maya's plant room: a little sky, two slanted highlights.

#include "valley.gdshaderinc"

varying vec3 world_p;
varying vec3 world_n;

void vertex() {
	world_p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	float edge = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 2.0);
	vec3 side = normalize(cross(world_n, vec3(0.0, 1.0, 0.01)));
	float u = dot(world_p, side) + world_p.y * 0.55 + dot(normalize(VIEW).xy, vec2(0.35, 0.2));
	float s = fract(u * 0.62);
	float streak = smoothstep(0.30, 0.31, s) * smoothstep(0.42, 0.41, s) + smoothstep(0.46, 0.47, s) * smoothstep(0.50, 0.49, s);
	vec3 c = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2));
	c = with_snow(c, smoothstep(0.35, 0.85, world_n.y), 0.4);
	ALBEDO = mix(c, vec3(1.0), streak * 0.7);
	EMISSION = lamps * vec3(1.0, 0.72, 0.34) * 0.35;
	ALPHA = clamp(0.20 + edge * 0.45 + streak * 0.32 + snow_amount * smoothstep(0.35, 0.8, world_n.y) * 0.6 + lamps * 0.15, 0.0, 0.92);
	ROUGHNESS = 1.0;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += scene_light(dot(NORMAL, LIGHT) * 0.5 + 0.5, 1.0, 1.0, 0.2) * LIGHT_COLOR / PI;
	}
}
