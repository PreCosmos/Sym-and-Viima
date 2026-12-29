shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled, world_vertex_coords;
// Grass finds its own ground: one small pattern of tufts is shared by every tile,
// and each tuft reads the height map to know where it stands and whether it may
// grow there at all. UV.y runs up the blade, UV.x is a dice roll per blade.

#include "valley.gdshaderinc"
#include "meadow.gdshaderinc"

uniform float reach = 26.0;       // beyond this it has shrunk away
uniform float starts = 0.0;       // nearer than this a denser kind takes over
uniform float tall = 1.0;

varying float tip;
varying float shine;
varying float sky;
varying vec3 tone;
varying vec3 land_n;

void vertex() {
	vec3 root = MODEL_MATRIX[3].xyz;
	vec2 p = root.xz;
	vec4 g = ground_at(p);
	vec4 dug = soil_at(p);
	g.g = max(g.g, dug.a);
	float big = textureLod(valley_noise, p * 0.021, 0.0).r;
	float small = textureLod(valley_noise, p * 0.11 + 0.3, 0.0).r;
	float d = distance(p, CAMERA_POSITION_WORLD.xz);
	float grow = smoothstep(0.20 + UV.x * 0.45, 0.45 + UV.x * 0.45, g.g);
	grow *= 1.0 - smoothstep(reach * 0.72, reach, d);
	if (starts > 0.0) {
		grow *= smoothstep(starts * 0.86, starts, d);
	}
	grow *= 1.0 - smoothstep(0.15, 0.6, max(dug.r, dug.b));
	float year = mix(1.0, 0.45, smoothstep(0.55, 1.1, season) * (1.0 - smoothstep(1.85, 2.4, season)));
	float s = grow * tall * mix(0.62, 1.36, small) * mix(year, 1.0, 0.25) * (1.0 - 0.55 * snow_amount) * (1.0 + 0.55 * dug.a);
	vec3 off = (VERTEX - root) * s;
	float h = UV.y;
	float gust = gust_at(p);
	float crest = wind_crest(p, gust, 0.0);
	vec2 lean = wind.xy * wind.z * (0.10 + 0.50 * smoothstep(0.35, 0.80, gust) + 0.34 * crest);
	lean += vec2(sin(TIME * 2.3 + p.x * 3.0 + UV.x * 6.0), cos(TIME * 1.9 + p.y * 3.0 + UV.x * 5.0)) * 0.045 * (0.4 + wind.z);
	vec2 away = p - player_pos.xz;
	float near = smoothstep(0.75, 0.10, length(away)) * step(abs(root.y + height_at(p) - player_pos.y), 1.6);
	lean += normalize(away + 0.0001) * near * 1.5;
	// Bend around the root. A foot or a storm can lay a blade flat, never
	// stretch it past its own length or push it through the hill.
	vec2 bow = lean * inversesqrt(0.62 + dot(lean, lean)) * h;
	off.xz += bow * off.y;
	off.y *= sqrt(1.0 - dot(bow, bow));
	off.y *= 1.0 - 0.55 * near;
	VERTEX = vec3(p.x, height_at(p) - 0.02, p.y) + off;
	land_n = slope_at(p);
	NORMAL = land_n;
	tip = h;
	shine = (0.35 * smoothstep(0.52, 0.86, gust) + 0.90 * crest) * wind.z;
	sky = cloud_at(p);
	tone = meadow_tone(p, big, small) * mix(1.0, 0.72, g.b * 0.7) * mix(0.84, 1.10, UV.x);
	tone *= 1.0 - 0.20 * wetness * (1.0 - snow_amount);
	tone = mix(tone, vec3(0.86, 0.92, 1.0), smoothstep(0.30, 0.95, snow_amount) * smoothstep(0.2, 0.9, h));
}

void fragment() {
	vec3 c = tone * mix(vec3(0.52, 0.64, 0.85), vec3(1.28, 1.17, 0.99), smoothstep(0.04, 0.90, tip));
	c += tone * shine * smoothstep(0.32, 0.87, tip) * vec3(0.82, 0.55, 0.38);
	ALBEDO = c;
	NORMAL = normalize((VIEW_MATRIX * vec4(land_n, 0.0)).xyz);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		float sun = smoothstep(0.20, 0.80, ATTENUATION) * sky;
		float thru = smoothstep(0.35, 1.0, dot(-LIGHT, VIEW)) * smoothstep(0.35, 0.95, tip) * sun;
		vec3 lit = scene_light(dot(NORMAL, LIGHT), sun, mix(0.55, 1.0, tip), 0.10);
		DIFFUSE_LIGHT += (lit + vec3(0.83, 0.54, 0.20) * thru) * LIGHT_COLOR / PI;
	} else {
		DIFFUSE_LIGHT += lamplight(ATTENUATION) * 0.8 * LIGHT_COLOR / PI;
	}
}
