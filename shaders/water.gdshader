shader_type spatial;
render_mode ambient_light_disabled, specular_disabled;
// The Lake of Leth. The water is opaque and works out what lies under it from the
// height map, so the Invi (who bend whatever is behind them) can stand in front
// of it. `mirror` is the valley seen upside down, see scripts/world/lake.gd.
//
// `answer` is Vima: xz = where her light falls, z = radius, w = how strongly.

#include "valley.gdshaderinc"

uniform sampler2D mirror : source_color, filter_linear, repeat_disable, hint_default_black;
uniform float mirror_on : hint_range(0.0, 1.0) = 0.0;
uniform vec4 sky_tone : source_color = vec4(0.70, 0.86, 0.95, 1.0);
uniform vec4 shallow : source_color = vec4(0.46, 0.86, 0.80, 1.0);
uniform vec4 deep : source_color = vec4(0.09, 0.42, 0.53, 1.0);
uniform vec4 sand : source_color = vec4(0.93, 0.84, 0.64, 1.0);
uniform vec4 weed : source_color = vec4(0.36, 0.52, 0.42, 1.0);
uniform vec3 sun_dir = vec3(0.6, 0.6, -0.4);
uniform vec4 sun_tone : source_color = vec4(1.0, 0.92, 0.75, 1.0);
uniform float glitter : hint_range(0.0, 4.0) = 1.0;
uniform vec4 road : source_color = vec4(1.0, 0.72, 0.36, 0.0);   // the way a low sun (or the moon) lays over the lake
uniform float ripple : hint_range(0.0, 2.0) = 1.0;
uniform float rain : hint_range(0.0, 1.0) = 0.0;
uniform float ice : hint_range(0.0, 1.0) = 0.0;
uniform vec4 answer = vec4(0.0, 0.0, 4.0, 0.0);
uniform vec4 answer_tone : source_color = vec4(1.0, 0.80, 0.38, 1.0);
uniform float broken = 0.0;                // her light has gone to pieces: 0 not at all, 1 all gone
uniform float dancing = 0.0;               // and once the ripples break it into a thousand pieces, and they stay
uniform float whole = 0.0;                 // and once it is a perfect circle, and does not shake at all
uniform float endless : hint_range(0.0, 1.0) = 0.0;   // no shore and no bed: only the sky, twice
uniform vec4 rings[8];                     // xy = centre, z = seconds since, w = strength

varying vec3 at;
varying float sky;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

// Crossed wave trains. Each normal comes from both slopes of the same
// height field, so the reflection can turn as well as slide up and down.
vec2 wave_slope(vec2 uv) {
	float h = texture(valley_noise, uv).r;
	return vec2(h) - vec2(texture(valley_noise, uv + vec2(0.006, 0.0)).r,
			texture(valley_noise, uv + vec2(0.0, 0.006)).r);
}

vec2 waves(vec2 p, float t) {
	vec2 w = wind.xy;
	vec2 a = wave_slope(p * 0.050 - w * t * 0.012);
	vec2 b = wave_slope(p * 0.115 + w.yx * t * 0.016 + 0.37);
	return a * 4.8 + b * 3.6;
}

vec2 ring_push(vec2 p, vec2 c, float age, float force) {
	vec2 d = p - c;
	float r = length(d) + 0.0001;
	float front = age * 1.15;
	float offset = (r - front) / (0.14 + age * 0.10);
	float w = exp(-offset * offset - age * 0.85) * force;
	return d / r * sin((r - front) * 16.0) * w;
}

vec2 drops(vec2 p) {
	vec2 sum = vec2(0.0);
	for (int i = 0; i < 3; i++) {
		vec2 q = p * (1.5 + float(i) * 0.7) + float(i) * 7.3;
		vec2 cell = floor(q);
		float h = fract(sin(dot(cell, vec2(127.1, 311.7))) * 43758.5453);
		float age = fract(TIME * (0.8 + h * 0.5) + h * 9.0);
		vec2 c = cell + 0.3 + 0.4 * vec2(h, fract(h * 17.0));
		vec2 d = q - c;
		float r = length(d) + 0.0001;
		sum += d / r * smoothstep(0.10, 0.0, abs(r - age * 0.42)) * (1.0 - age);
	}
	return sum;
}

// Twenty-two pieces of light, tumbling away from where it broke.
float pieces(vec2 p, vec2 wobble) {
	float sum = 0.0;
	for (int i = 0; i < 22; i++) {
		float f = float(i);
		float h = fract(sin(f * 12.9898 + 4.1) * 43758.5453);
		float g = fract(sin(f * 78.233 + 1.7) * 24634.6345);
		float a = 6.2832 * (f + h * 0.8) / 22.0;
		vec2 d = p - answer.xy - vec2(cos(a), sin(a)) * mix(1.6, 10.5, g) * (1.0 - pow(1.0 - broken, 3.0)) + wobble;
		float s = a * 2.0 + broken * mix(-5.0, 5.0, h);
		d = vec2(d.x * cos(s) - d.y * sin(s), d.x * sin(s) + d.y * cos(s)) / mix(0.7, 1.5, h);
		float sliver = max(abs(d.x) * 1.5 + d.y * 0.7, -d.y * 1.1);
		float blink = 0.35 + 0.65 * step(0.0, sin(TIME * mix(7.0, 15.0, g) + f * 2.4));
		sum += smoothstep(0.54, 0.34, sliver) * blink * (1.0 - smoothstep(0.40 + 0.35 * h, 0.72 + 0.28 * h, broken));
	}
	return min(sum, 1.4);
}

// A thousand small ones, which dance where they are.
float thousand(vec2 p, vec2 wobble) {
	float sum = 0.0;
	for (int l = 0; l < 2; l++) {
		vec2 q = (p + wobble) / (l == 0 ? 0.23 : 0.135) + float(l) * 7.31;
		vec2 cell = floor(q);
		float h = fract(sin(dot(cell, vec2(127.1, 311.7))) * 43758.5453);
		float g = fract(h * 91.7);
		vec2 d = fract(q) - 0.5 - 0.22 * vec2(sin(TIME * (1.3 + h) + h * 40.0), cos(TIME * (1.0 + g) + g * 40.0));
		float a = h * 6.2832 + TIME * (g - 0.5) * 2.6;
		d = vec2(d.x * cos(a) - d.y * sin(a), d.x * sin(a) + d.y * cos(a));
		float shard = max(abs(d.x) * 2.3 + d.y * 0.9, -d.y * 1.2);
		sum += smoothstep(0.30, 0.20, shard) * smoothstep(-0.1, 0.7, sin(TIME * mix(2.5, 7.0, g) + h * 30.0)) * step(0.22, g);
	}
	return min(sum, 1.2) * smoothstep(answer.z * 2.1, answer.z * 0.3, length(p - answer.xy));
}

void fragment() {
	vec2 p = at.xz;
	float t = TIME;
	float far = distance(CAMERA_POSITION_WORLD, at);
	float calm = mix(1.0, 0.30, smoothstep(8.0, 90.0, far));
	vec2 n = waves(p, t) * ripple * (0.55 + 0.75 * wind.z) * calm * mix(1.0, 0.30, endless);
	if (rain > 0.0) {
		n += drops(p) * rain * 0.35 * calm;
	}
	for (int i = 0; i < 8; i++) {
		if (rings[i].w > 0.0 && rings[i].z < 6.0) {
			n += ring_push(p, rings[i].xy, rings[i].z, rings[i].w) * 0.5;
		}
	}
	vec3 view = normalize(CAMERA_POSITION_WORLD - at);
	vec3 nw = normalize(vec3(n.x * 0.55, 1.0, n.y * 0.55));

	// what lies beneath
	float d0 = mix(max(-height_at(p), 0.0), 6.0, endless);
	vec3 down = refract(-view, nw, 0.75);
	vec2 q = p + down.xz / max(-down.y, 0.3) * min(d0, 1.6) * 0.8;
	float d = mix(max(-height_at(q), 0.0), 6.0, endless);
	float grain = texture(valley_noise, q * 0.55).g;
	float patch_ = texture(valley_noise, q * 0.11 + 0.3).r;
	vec3 bed = sand.rgb * mix(0.62, 0.80, grain);
	bed = mix(bed, weed.rgb * mix(0.55, 1.15, patch_), smoothstep(0.30, 1.6, d + (patch_ - 0.5) * 1.4));
	float k1 = texture(valley_noise, q * 0.32 + t * vec2(0.012, 0.008)).r;
	float k2 = texture(valley_noise, q * 0.36 + 0.4 - t * vec2(0.010, 0.013)).r;
	float caustic = 1.0 - smoothstep(0.012, 0.057, abs(k1 - k2));
	bed *= 1.0 + caustic * 0.95 * (1.0 - smoothstep(0.15, 2.6, d)) * sun_tone.a;
	float murk = 1.0 - exp(-d * 0.62);
	vec3 body = mix(bed, shallow.rgb * mix(0.75, 1.0, patch_), clamp(murk * 1.35, 0.0, 1.0) * 0.80);
	body = mix(body, deep.rgb * vec3(0.80, 0.85, 1.14), smoothstep(0.35, 0.98, murk));
	// A light turquoise shelf just before the bottom falls away.
	float shelf = smoothstep(0.06, 0.50, d) * (1.0 - smoothstep(0.80, 2.25, d));
	body = mix(body, shallow.rgb * vec3(0.68, 1.04, 1.12), shelf * (0.36 + 0.32 * caustic));

	// the world upside down
	float facing = clamp(dot(view, nw), 0.0, 1.0);
	float fres = mix(0.05, 1.0, pow(1.0 - facing, 3.4));
	vec2 m = vec2(SCREEN_UV.x, 1.0 - SCREEN_UV.y) + n * vec2(0.030, 0.085) * mix(1.0, 0.40, smoothstep(5.0, 60.0, far));
	vec3 up = mix(sky_tone.rgb, texture(mirror, clamp(m, 0.002, 0.998)).rgb, mirror_on);
	// Leave room for the blue of the lake even opposite a wall of green.
	up = mix(up, sky_tone.rgb * vec3(0.52, 0.84, 0.98), (0.08 + 0.16 * facing) * (1.0 - endless) * sun_tone.a);
	fres = mix(clamp(fres * 0.96 + 0.04, 0.0, 0.92), 0.96, endless);

	// sunlight breaking on the ripples
	vec3 half_ = normalize(view + sun_dir);
	vec3 fine = normalize(vec3(n.x * 2.4 + (texture(valley_noise, p * 0.9 + t * 0.045).r - 0.5) * 0.8, 1.0, n.y * 2.4 + (texture(valley_noise, p * 0.8 - t * 0.05).r - 0.5) * 0.8));
	float spec = max(dot(fine, half_), 0.0);
	float blur = clamp(fwidth(spec) * 0.28, 0.0013, 0.033);
	float spark = smoothstep(0.9976 - blur, 0.9976 + blur, spec) * min(1.0, 0.0048 / blur);
	spark += smoothstep(0.971, 1.0, spec) * 0.20;
	spark *= smoothstep(-0.04, 0.05, sun_dir.y);

	// the road that a low sun lays over the water, straight to whoever is looking
	float way = 0.0;
	if (road.a > 0.0) {
		vec2 ahead = normalize(at.xz - CAMERA_POSITION_WORLD.xz);
		vec2 to_sun = normalize(sun_dir.xz);
		float aside = ahead.x * to_sun.y - ahead.y * to_sun.x + n.x * 0.55;
		float along = smoothstep(0.0, 0.5, dot(ahead, to_sun));
		float core = exp(-aside * aside / 0.0080);
		float skirt = exp(-aside * aside / 0.0500);
		float fleck = texture(valley_noise, p * vec2(0.62, 0.62) + n * 0.9 + t * vec2(0.012, -0.009)).r * 0.65
				+ texture(valley_noise, p * 1.55 - n * 0.7 - t * vec2(0.020, 0.013)).r * 0.35;
		float cut = mix(0.60, 0.40, core);
		way = (smoothstep(cut, cut + 0.045, fleck) * skirt * 1.25 + core * 0.30 * smoothstep(3.0, 30.0, far)) * along * road.a;
	}

	// foam where water meets land
	float lap = 0.09 + 0.045 * sin(t * 0.9 + patch_ * 14.0) + (grain - 0.5) * 0.10;
	float foam = (1.0 - smoothstep(lap - 0.01, lap + 0.02, d0)) * 0.42;
	foam += (1.0 - smoothstep(0.005, 0.023, abs(d0 - lap))) * 0.52;
	float fringe = abs(d0 - lap - 0.10 - 0.03 * sin(t * 0.7));
	foam = max(foam, (1.0 - smoothstep(0.0, 0.024, fringe)) * 0.68 * smoothstep(0.36, 0.62, grain));

	// her answer
	vec2 away = p - answer.xy;
	float wob = texture(valley_noise, away * 0.10 + t * 0.05).r - 0.5;
	float reach = length(away) + wob * answer.z * 0.55;
	float net = smoothstep(0.075, 0.0, abs(texture(valley_noise, p * 0.23 + t * vec2(0.030, 0.018)).r - texture(valley_noise, p * 0.27 + 0.3 - t * vec2(0.024, 0.030)).r));
	float pool = smoothstep(answer.z, answer.z * 0.20, reach);
	float gold = answer.w * (pool * 0.55 + net * smoothstep(answer.z * 1.5, answer.z * 0.3, reach) * 1.25);
	float bits = smoothstep(0.66, 0.72, texture(valley_noise, p * 0.75 + n * 0.5 + t * 0.02).r) * smoothstep(answer.z * 2.4, answer.z * 0.4, reach) * answer.w;

	if (broken > 0.0) {
		gold += pieces(p, n * 0.55) * 0.95;
	}
	if (dancing > 0.0) {
		gold = mix(gold, answer.w * (pool * 0.30 + thousand(p, n * 0.10) * 1.5), dancing);
	}
	if (whole > 0.0) {
		float r = length(away);
		float soft_edge = max(fwidth(r) * 1.2, 0.015);
		float disc = 1.0 - smoothstep(answer.z - soft_edge, answer.z + soft_edge, r);
		float hoop = smoothstep(0.13, 0.02, abs(r - answer.z + 0.09));
		gold = mix(gold, answer.w * (disc * (0.50 + 0.10 * net) + hoop * 0.45 + (1.0 - disc) * exp(-(r - answer.z) * 2.6) * 0.16), whole);
		bits *= 1.0 - whole;
	}

	// winter closes the lake from its edges
	float crust = smoothstep(0.0, 0.06, ice) * smoothstep(0.02, 0.06, ice * 2.6 - d0 * 0.75 + (patch_ - 0.5) * 0.6);
	float crack = smoothstep(0.018, 0.0, abs(texture(valley_noise, p * 0.09).g - 0.5)) + smoothstep(0.012, 0.0, abs(texture(valley_noise, p * 0.17 + 0.2).r - 0.52));
	vec3 icy = mix(vec3(0.62, 0.79, 0.90), vec3(0.90, 0.96, 1.0), grain * 0.6 + patch_ * 0.4) + crack * 0.10;
	icy = mix(icy, vec3(0.93, 0.96, 1.0), smoothstep(0.45, 0.60, patch_ + snow_amount * 0.20) * snow_amount);
	float rim_ = smoothstep(0.5, 0.0, abs(crust - 0.5)) * step(0.001, ice);

	vec3 lit = mix(body * (1.0 - fres), icy * 0.90, crust);
	lit = mix(lit, vec3(0.94, 0.98, 1.0), clamp(foam + rim_ * 0.6, 0.0, 1.0));
	ALBEDO = lit;
	EMISSION = up * fres * mix(1.0, 0.22, crust) * (1.0 - foam) + sun_tone.rgb * spark * glitter * (1.0 - crust * 0.8) * (1.0 - endless)
			+ answer_tone.rgb * (gold * 1.5 + bits * 1.6) + road.rgb * way * 1.35 * (1.0 - crust * 0.75) * (1.0 - foam) * (1.0 - endless);
	sky = cloud_at(p);
	NORMAL = normalize((VIEW_MATRIX * vec4(mix(nw, vec3(0.0, 1.0, 0.0), 0.6), 0.0)).xyz);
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
