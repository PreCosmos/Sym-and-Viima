// Shared by all scenery: the lay of the land, the year, wind, and one light model.
//
// There is exactly one directional light (sun or moon). Nothing uses ambient
// light; the shaded side is the lit colour times `shade_tint`, which the day
// cycle paints violet at noon, blue at night and rose at dawn.

global uniform float season;              // 0 autumn, 1 winter, 2 spring, 3 summer, continuous
global uniform float snow_amount;
global uniform float wetness;
global uniform vec4 wind;                 // direction x, direction z, strength, speed
global uniform vec4 shade_tint : source_color;
global uniform vec4 player_pos;
global uniform float cloud_shadow;        // 0 clear sky .. 1 overcast
global uniform float lamps;               // 0 day .. 1 every lamp is lit
global uniform sampler2D valley_height : filter_linear, repeat_disable;
global uniform sampler2D valley_ground : filter_linear_mipmap, repeat_disable;
global uniform sampler2D valley_soil : filter_linear, repeat_disable;       // what Sym did: tilled, wet, cleared, meadow
global uniform sampler2D valley_noise : filter_linear_mipmap, repeat_enable;
global uniform sampler2D year_grass : source_color, filter_linear, repeat_enable;

const vec2 LAND_FROM = vec2(-122.0, -88.0);
const vec2 LAND_SIZE = vec2(240.0, 176.0);
const vec2 LAND_GRID = vec2(481.0, 353.0);

float height_at(vec2 p) {
	return textureLod(valley_height, ((p - LAND_FROM) * 2.0 + 0.5) / LAND_GRID, 0.0).r;
}

vec4 ground_at(vec2 p) {                  // path, grass, woodland, flowers
	return textureLod(valley_ground, (p - LAND_FROM) / LAND_SIZE, 0.0);
}

vec4 soil_at(vec2 p) {
	return textureLod(valley_soil, (p - LAND_FROM) / LAND_SIZE, 0.0);
}

vec3 slope_at(vec2 p) {
	float e = 0.45;
	return normalize(vec3(height_at(p - vec2(e, 0.0)) - height_at(p + vec2(e, 0.0)), 2.0 * e, height_at(p - vec2(0.0, e)) - height_at(p + vec2(0.0, e))));
}

float noise_at(vec2 p) {
	return texture(valley_noise, p).r;
}

// Grass colour for this place and time of year. The ground uses it too, which is
// why blades melt into the hill instead of standing on it.
vec3 grass_tone(vec2 p, float big, float small) {
	vec3 c = texture(year_grass, vec2((season + (big - 0.5) * 0.30) * 0.25, 0.5)).rgb;
	c *= mix(0.84, 1.14, big);
	return mix(c, c * vec3(1.22, 1.06, 0.62), smoothstep(0.50, 0.85, small) * 0.42);
}

// Slow shadows of clouds crossing the valley. 1 = sun.
float cloud_at(vec2 p) {
	vec2 q = p * 0.0052 + wind.xy * TIME * 0.0021;
	float n = textureLod(valley_noise, q, 0.0).r * 0.72 + textureLod(valley_noise, q * 2.7 + 0.31, 0.0).r * 0.28;
	return mix(1.0, smoothstep(0.38, 0.52, n + 0.16 - cloud_shadow * 0.34), smoothstep(0.02, 0.35, cloud_shadow));
}

float gust_at(vec2 p) {
	vec2 q = p * 0.014 - wind.xy * TIME * (0.022 + 0.030 * wind.z);
	return textureLod(valley_noise, q, 0.0).r * 0.65 + textureLod(valley_noise, q * 2.3 + 0.17, 0.0).r * 0.35;
}

// ndl: normal . light. sun: shadow map times clouds. ao: 0 crease .. 1 open.
vec3 scene_light(float ndl, float sun, float ao, float soft) {
	float w = ndl * 0.5 + 0.5;
	float lit = smoothstep(0.50 - soft, 0.50 + soft, w * mix(0.80, 1.0, ao)) * sun;
	float full = mix(0.88, 1.0, smoothstep(0.62, 0.90, w));
	vec3 shade = shade_tint.rgb * mix(0.62, 1.0, ao) * mix(0.86, 1.0, w);
	// Where paint is wet: the seam between light and shade is warmer and richer than either,
	// and so is the rim of every shadow that something throws.
	float hue = max(shade_tint.b - shade_tint.r, 0.0);               // by night both sides are blue, and so is the seam
	float seam = 4.0 * lit * (1.0 - lit);
	vec3 warm = mix(shade, vec3(1.0, 0.66, 0.46), 0.62);
	// Creases go deeper and warmer instead of just darker.
	shade *= mix(vec3(1.06, 0.92, 0.95), vec3(1.0), smoothstep(0.1, 0.9, ao));
	vec3 c = mix(shade, vec3(full), lit);
	return mix(c, max(c, warm), seam * 0.55 * smoothstep(0.02, 0.10, hue)) * mix(0.90, 1.0, ao);
}

// How much is left of a leaf right in front of the lens, or between the lens and
// Sym: 1 is all of it, 0 nothing. All positions are relative to the camera.
float out_of_the_way(vec3 p, vec3 sym) {
	float keep = smoothstep(1.0, 3.6, length(p));
	if (player_pos.y > -900.0) {
		float t = dot(p, sym) / max(dot(sym, sym), 0.01);
		float off = length(p - sym * t);
		keep = min(keep, 1.0 - (1.0 - smoothstep(0.55, 1.5, off)) * step(0.0, t) * (1.0 - smoothstep(0.86, 0.96, t)));
	}
	return keep;
}

vec3 with_snow(vec3 c, float up, float grain) {
	float s = smoothstep(0.0, 0.16, snow_amount * 1.35 - (1.0 - up) * 1.62 - grain * 0.33);
	return mix(c, vec3(0.86, 0.92, 1.0), s);
}

// Right beside a lantern things are bright, but they do not burn out.
float lamplight(float a) {
	return a < 1.0 ? a : 1.0 + 0.45 * (1.0 - exp(1.0 - a));
}
