shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled, world_vertex_coords;
// Meadow flowers: like grass, but they pick their patch and their weeks.

#include "valley.gdshaderinc"
#include "meadow.gdshaderinc"

uniform float reach = 46.0;
uniform vec4 weeks = vec4(1.6, 2.0, 2.9, 3.2);   // on the year line: from, full, fading, gone
uniform float patch_seed = 0.0;
uniform float patch_size : hint_range(0.0, 1.0) = 0.5;

varying float sky;

void vertex() {
	vec3 root = MODEL_MATRIX[3].xyz;
	vec2 p = root.xz;
	vec4 g = ground_at(p);
	vec4 dug = soil_at(p);
	g = max(g, vec4(0.0, dug.a, 0.0, dug.a));
	float mine = textureLod(valley_noise, p * 0.047 + patch_seed * 0.37, 0.0).r;
	float dice = fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
	float when = season + (dice - 0.5) * 0.3;
	float year = smoothstep(weeks.x, weeks.y, when) * (1.0 - smoothstep(weeks.z, weeks.w, when));
	if (weeks.w > 4.0) {                          // kinds that bloom over New Year's autumn
		year = max(year, smoothstep(weeks.x, weeks.y, when + 4.0) * (1.0 - smoothstep(weeks.z, weeks.w, when + 4.0)));
	}
	mine += dug.a * 0.22;
	float grow = smoothstep(1.0 - patch_size, 1.0 - patch_size + 0.12, mine) * smoothstep(0.25, 0.6, g.a + dice * 0.25) * step(0.5, g.g) * year;
	grow *= 1.0 - smoothstep(0.15, 0.6, max(dug.r, dug.b));
	grow *= smoothstep(reach, reach * 0.8, distance(p, CAMERA_POSITION_WORLD.xz)) * step(dice, 0.86);
	vec3 off = (VERTEX - root) * grow * mix(0.8, 1.25, dice);
	vec2 away = p - player_pos.xz;
	float gust = gust_at(p);
	float ground = height_at(p);
	vec2 lean = wind.xy * wind.z * (0.06 + 0.42 * gust + 0.24 * wind_crest(p, gust, 0.14 + dice * 0.16));
	lean += vec2(sin(TIME * 2.1 + p.x * 3.0), cos(TIME * 1.7 + p.y * 3.0)) * 0.03;
	lean += normalize(away + 0.0001) * (1.0 - smoothstep(0.1, 0.7, length(away))) * step(abs(ground - player_pos.y), 1.6);
	vec2 bow = lean * inversesqrt(0.62 + dot(lean, lean)) * clamp(UV.y, 0.0, 1.0);
	off.xz += bow * off.y;
	off.y *= sqrt(1.0 - dot(bow, bow));
	VERTEX = vec3(p.x, ground - 0.01, p.y) + off;
	sky = cloud_at(p);
}

void fragment() {
	ALBEDO = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2)) * mix(0.72, 1.12, smoothstep(0.0, 0.5, UV.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += scene_light(dot(NORMAL, LIGHT) * 0.6 + 0.4, smoothstep(0.2, 0.8, ATTENUATION) * sky, 1.0, 0.1) * LIGHT_COLOR / PI;
	} else {
		DIFFUSE_LIGHT += lamplight(ATTENUATION) * LIGHT_COLOR / PI;
	}
}
