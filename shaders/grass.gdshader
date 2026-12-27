shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled, world_vertex_coords;
// Grass finds its own ground: one small pattern of tufts is shared by every tile,
// and each tuft reads the height map to know where it stands and whether it may
// grow there at all. UV.y runs up the blade, UV.x is a dice roll per blade.

#include "valley.gdshaderinc"

uniform float reach = 26.0;       // beyond this it has shrunk away
uniform float starts = 0.0;       // nearer than this a denser kind takes over
uniform float tall = 1.0;

varying vec2 foot;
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
	grow *= smoothstep(reach, reach * 0.72, d) * smoothstep(starts * 0.86, starts, d + 0.001);
	grow *= 1.0 - smoothstep(0.15, 0.6, max(dug.r, dug.b));
	float year = mix(1.0, 0.45, smoothstep(0.55, 1.1, season) * (1.0 - smoothstep(1.85, 2.4, season)));
	float s = grow * tall * mix(0.62, 1.36, small) * mix(year, 1.0, 0.25) * (1.0 - 0.55 * snow_amount) * (1.0 + 0.55 * dug.a);
	vec3 off = (VERTEX - root) * s;
	float h = UV.y;
	float gust = gust_at(p);
	vec2 lean = wind.xy * wind.z * (0.10 + 0.62 * smoothstep(0.35, 0.80, gust));
	lean += vec2(sin(TIME * 2.3 + p.x * 3.0 + UV.x * 6.0), cos(TIME * 1.9 + p.y * 3.0 + UV.x * 5.0)) * 0.045 * (0.4 + wind.z);
	vec2 away = p - player_pos.xz;
	float near = smoothstep(0.75, 0.10, length(away)) * step(abs(root.y + height_at(p) - player_pos.y), 1.6);
	lean += normalize(away + 0.0001) * near * 1.5;
	float bend = h * h * s * 0.34;
	off.xz += lean * bend * 1.6;
	off.y *= 1.0 - 0.30 * dot(lean, lean) * h;
	off.y *= 1.0 - 0.55 * near;
	VERTEX = vec3(p.x, height_at(p) - 0.02, p.y) + off;
	land_n = slope_at(p);
	NORMAL = land_n;
	foot = p;
	tip = h;
	shine = smoothstep(0.52, 0.86, gust) * wind.z;
	sky = cloud_at(p);
	tone = grass_tone(p, big, small) * mix(1.0, 0.72, g.b * 0.7) * mix(0.90, 1.08, UV.x);
	tone = mix(tone, vec3(0.86, 0.92, 1.0), smoothstep(0.30, 0.95, snow_amount) * smoothstep(0.2, 0.9, h));
}

void fragment() {
	vec3 c = mix(tone * 0.74, tone * vec3(1.20, 1.16, 1.02), smoothstep(0.05, 1.0, tip));
	c += tone * shine * smoothstep(0.35, 1.0, tip) * 0.42;
	ALBEDO = c;
	NORMAL = normalize((VIEW_MATRIX * vec4(land_n, 0.0)).xyz);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		float sun = smoothstep(0.20, 0.80, ATTENUATION) * sky;
		float thru = smoothstep(0.55, 1.0, dot(-LIGHT, VIEW)) * smoothstep(0.3, 1.0, tip) * sun;
		DIFFUSE_LIGHT += (scene_light(dot(NORMAL, LIGHT), sun, mix(0.55, 1.0, tip), 0.10) + vec3(0.55, 0.50, 0.18) * thru) * LIGHT_COLOR / PI;
	} else {
		DIFFUSE_LIGHT += lamplight(ATTENUATION) * 0.8 * LIGHT_COLOR / PI;
	}
}
