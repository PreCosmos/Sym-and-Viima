shader_type spatial;
render_mode ambient_light_disabled, specular_disabled;
// The land. Flat tiles are lifted by the height map; colour comes from the ground
// map, broken up with noise so that no edge is ever straight.

#include "valley.gdshaderinc"
#include "meadow.gdshaderinc"

uniform vec4 path_a : source_color = vec4(0.90, 0.81, 0.66, 1.0);
uniform vec4 path_b : source_color = vec4(0.76, 0.62, 0.50, 1.0);
uniform vec4 sand : source_color = vec4(0.93, 0.84, 0.64, 1.0);
uniform vec4 rock_a : source_color = vec4(0.80, 0.76, 0.75, 1.0);
uniform vec4 rock_b : source_color = vec4(0.63, 0.58, 0.65, 1.0);
uniform sampler2D skin : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;     // painted stone (art/make_skins.py)
uniform float skinned : hint_range(0.0, 1.0) = 0.0;
uniform vec4 litter : source_color = vec4(0.62, 0.42, 0.25, 1.0);

varying vec3 at;
varying float sky;
varying float brush;      // shadows on the ground have edges that somebody painted
varying float ao;
varying float puddle;

// Chips of slate in the ruts, with one broken edge catching the light. The
// shape is small enough to stay inside its cell even on the diagonal.
vec3 gravel(vec3 dust, vec2 q, float density, float aa) {
	vec2 cell = floor(q);
	vec3 h = fract(vec3(cell.xyx) * vec3(0.1031, 0.11369, 0.13787));
	h += dot(h, h.yxz + 19.19);
	h = fract((h.xxy + h.yxx) * h.zyx);
	vec2 d = fract(q) - 0.5 - (h.xy - 0.5) * 0.37;
	d.y += d.x * (h.x - 0.5) * 0.72;
	float size = mix(0.065, 0.23, h.y);
	float edge = max(abs(d.x) + 0.72 * abs(d.y), abs(d.y + 0.12 * d.x) * 1.92);
	float chip = 1.0 - smoothstep(size - aa, size + aa, edge);
	float ink = 1.0 - smoothstep(size - aa, size + aa, edge - 0.025);
	vec3 stone = dust * mix(vec3(0.52, 0.49, 0.60), vec3(1.17, 1.09, 1.03), h.x);
	stone *= mix(0.76, 1.22, smoothstep(-0.02, 0.02, d.y));
	vec3 mark = mix(dust * (1.0 - 0.40 * ink), stone, chip);
	return mix(dust, mark, smoothstep(h.z, h.z + 0.13, density));
}

// Leaves in autumn, petals in spring: one little oval per cell, some cells empty.
vec4 fallen(vec2 p, float size, float many) {
	vec2 q = p / size;
	vec2 c = floor(q);
	float h1 = fract(sin(dot(c, vec2(127.1, 311.7))) * 43758.5453);
	float h2 = fract(h1 * 57.31 + 0.13);
	float h3 = fract(h2 * 91.7 + 0.37);
	vec2 d = fract(q) - 0.5 - (vec2(h2, h3) - 0.5) * 0.45;
	float a = h3 * 6.283;
	d = vec2(d.x * cos(a) + d.y * sin(a), d.y * cos(a) - d.x * sin(a));
	d.y *= 1.7 + 6.0 * abs(d.x);                 // pointed at both ends
	return vec4(h1, h2, h3, smoothstep(0.23, 0.17, length(d)) * step(1.0 - many, h2));
}

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	w.y = height_at(w.xz);
	VERTEX.y = w.y - MODEL_MATRIX[3].y;
	NORMAL = slope_at(w.xz);
	at = w;
}

void fragment() {
	vec2 p = at.xz;
	vec3 n = slope_at(p);
	float big = noise_at(p * 0.021);
	float small = noise_at(p * 0.11 + 0.3);
	float fine = texture(valley_noise, p * 0.55).g;
	float grit = texture(valley_noise, p * 1.3).b;
	vec4 g = ground_at(p + (vec2(small, fine) - 0.5) * 0.5);

	vec3 grass = meadow_tone(p, big, small) * mix(0.76, 1.00, fine);
	float autumn = smoothstep(0.35, 0.9, season) * (1.0 - smoothstep(1.7, 2.1, season));
	vec3 floor_ = mix(grass * vec3(0.72, 0.74, 0.70), litter.rgb * mix(0.65, 1.15, fine), mix(0.30, 0.78, autumn) * smoothstep(0.35, 0.65, small + 0.15));
	vec3 c = mix(grass, floor_, g.b * 0.85);

	// worn path: pale in the middle, darker lip, pebbles
	float worn = g.r + (fine - 0.5) * 0.30;
	float on_path = smoothstep(0.42, 0.52, worn);
	float track = worn + (small - 0.5) * 0.35;
	vec3 dust = mix(path_b.rgb, path_a.rgb, smoothstep(0.38, 1.02, track) * 0.8 + (fine - 0.5) * 0.28);
	float aa = max(length(fwidth(p)), 0.0001);
	if (on_path > 0.0 && aa < 0.055) {
		float scattered = (0.32 + 0.55 * (1.0 - smoothstep(0.5, 0.95, worn))) * smoothstep(0.30, 0.61, small);
		scattered *= 1.0 - smoothstep(0.018, 0.055, aa);
		dust = gravel(dust, p * 3.15, scattered, aa * 1.8);
		dust = gravel(dust, mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)) * p * 6.7, scattered, aa * 3.9);
	}
	float pebble = smoothstep(0.80, 0.86, grit) * smoothstep(0.55, 0.7, fine);
	dust = mix(dust, vec3(0.80, 0.72, 0.62), pebble * 0.8);
	c = mix(c, dust, on_path);
	c *= 1.0 - 0.20 * smoothstep(0.11, 0.0, abs(worn - 0.45)) * step(0.02, g.r);

	// tilled earth: furrows run north to south, water turns them dark
	vec4 dug = soil_at(p);
	float till = smoothstep(0.40, 0.56, dug.r + (fine - 0.5) * 0.30);
	float ridge = 0.5 + 0.5 * cos(p.x * 18.8496 + (small - 0.5) * 1.4);
	if (till + dug.b > 0.01) {
		vec3 bare = mix(litter.rgb * 0.82, path_b.rgb * 0.86, 0.35 + 0.4 * fine);
		c = mix(c, bare, smoothstep(0.35, 0.6, dug.b + (fine - 0.5) * 0.4) * 0.55);
		vec3 earth = mix(vec3(0.33, 0.21, 0.16), vec3(0.52, 0.36, 0.255), smoothstep(0.25, 0.70, ridge + (fine - 0.5) * 0.5));
		earth *= mix(0.86, 1.10, step(0.60, grit));
		earth *= mix(vec3(1.0), vec3(0.56, 0.52, 0.58), smoothstep(0.35, 0.65, dug.g + (small - 0.5) * 0.3));
		c *= 1.0 - 0.38 * smoothstep(0.24, 0.42, dug.r + (fine - 0.5) * 0.30) * (1.0 - till);
		c = mix(c, earth, till);
	}

	// steep ground shows its bones: broken ledges near, plain painted planes far away
	float bone = 0.74 - n.y + (small - 0.5) * 0.14 + (fine - 0.5) * 0.12;
	float steep = smoothstep(-0.012, 0.012, bone);
	if (steep > 0.0) {
		float along = dot(p, normalize(vec2(-n.z, n.x) + 0.0001));
		float flake = texture(valley_noise, vec2(along, at.y) * 0.16).r;       // measured on the cliff's own face
		float tier = at.y * 1.15 + (noise_at(p * 0.045) - 0.5) * 2.4 + (flake - 0.5) * 0.9;
		float ledge = fract(tier);
		float row = floor(tier);
		float where = along * 0.42 + row * 0.37 + (flake - 0.5) * 0.5;
		float split = fract(where);
		float tone = fract(sin(row * 12.9 + floor(where) * 78.2) * 43758.5);
		float near_rock = smoothstep(46.0, 18.0, distance(CAMERA_POSITION_WORLD, at));
		vec3 stone = mix(rock_b.rgb, rock_a.rgb, 0.35 + 0.55 * tone);
		stone = mix(stone, rock_a.rgb * 1.10, smoothstep(0.80, 0.86, ledge) * 0.85);                     // lit lip
		float crack = max(smoothstep(0.075, 0.02, ledge), smoothstep(0.035, 0.008, min(split, 1.0 - split)) * 0.8);
		stone = mix(stone, rock_b.rgb * 0.62, crack * near_rock);
		stone *= mix(0.93, 1.05, smoothstep(0.48, 0.52, texture(valley_noise, vec2(along, at.y) * 0.5).g));
		if (skinned > 0.0) {
			vec2 side = pow(abs(n.xz), vec2(4.0)) + 0.0001;
			side /= side.x + side.y;
			vec3 face = texture(skin, vec2(p.y, -at.y) * 0.17).rgb * side.x + texture(skin, vec2(p.x, -at.y) * 0.17).rgb * side.y;
			stone *= mix(vec3(1.0), face * 2.0, skinned);
		}
		vec3 turf = mix(c * 0.62, stone, smoothstep(0.012, 0.055, bone));                                 // a dark root line where grass ends
		c = mix(c, turf, steep);
	}

	// shore and lake bed
	float beach = smoothstep(0.62, 0.30, at.y + (small - 0.5) * 0.35) * (1.0 - g.b);
	vec3 shore = sand.rgb * mix(0.90, 1.06, fine) * mix(1.0, 0.86, pebble);
	shore *= mix(0.68, 1.0, smoothstep(0.03, 0.14, at.y + (fine - 0.5) * 0.04));       // wet edge
	shore = mix(shore, vec3(0.36, 0.52, 0.42) * mix(0.8, 1.15, small), smoothstep(-0.35, -2.2, at.y));
	c = mix(c, shore, beach * (1.0 - on_path * smoothstep(0.0, 0.3, at.y)));
	if (at.y < 0.0) {
		vec2 q = p * 0.32;
		float k1 = texture(valley_noise, q + TIME * vec2(0.012, 0.008)).r;
		float k2 = texture(valley_noise, q * 1.13 + 0.4 - TIME * vec2(0.010, 0.013)).r;
		float web = smoothstep(0.055, 0.0, abs(k1 - k2));
		c *= 1.0 + web * 0.55 * smoothstep(-2.6, -0.1, at.y);
	}
	float dry = step(mix(0.02, -0.16, smoothstep(0.45, 0.85, snow_amount)), at.y);      // snow goes down to the ice
	float shed = smoothstep(0.02, 0.55, season) * (1.0 - smoothstep(1.02, 1.25, season));
	float bloom = smoothstep(2.10, 2.22, season) * (1.0 - smoothstep(2.55, 2.75, season));
	if (shed + bloom > 0.01 && steep < 0.5) {
		float lots = clamp((big * 0.7 + g.b * 0.5 + small * 0.3 - 0.35) * 1.5, 0.04, 0.85) * mix(0.35, 1.0, shed) * max(shed, 0.12 * bloom) + 0.05 * shed;
		vec4 l1 = fallen(p, 0.17, lots * 0.75);
		vec4 l2 = fallen(p * mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)) + 3.7, 0.13, lots * 0.6);
		vec4 l = l1.w > l2.w ? l1 : l2;
		vec3 hue = l.x < 0.34 ? vec3(0.93, 0.62, 0.12) : (l.x < 0.62 ? vec3(0.80, 0.24, 0.06) : (l.x < 0.82 ? vec3(0.60, 0.10, 0.06) : vec3(0.50, 0.30, 0.10)));
		hue = mix(hue, vec3(1.0, 0.86, 0.88), step(shed, bloom));
		float near_ = smoothstep(30.0, 12.0, distance(CAMERA_POSITION_WORLD, at));
		c = mix(c, hue * mix(0.75, 1.1, l.z), l.w * dry * near_);
		c = mix(c, vec3(0.72, 0.36, 0.10) * mix(0.8, 1.1, fine), lots * shed * 0.42 * (1.0 - near_) * dry);
	}
	c = mix(c, with_snow(c, n.y * (1.0 - 0.30 * on_path) * (1.0 - g.b * 0.18), 1.0 - small), dry);
	c *= mix(1.0, 0.70, wetness * (1.0 - snow_amount) * dry * mix(0.6, 1.0, on_path));

	// Shallow puddles gather in level stretches of road. Keep crops and their
	// watered furrows readable, even during a storm.
	puddle = 0.0;
	if (wetness > 0.0) {
		float hollow = small + (fine - 0.5) * 0.24 + wetness * 0.32;
		float level = smoothstep(0.988, 0.999, n.y) * on_path * (1.0 - till) * (1.0 - snow_amount) * wetness;
		puddle = level * smoothstep(0.86, 0.93, hollow);
		c *= 1.0 - 0.28 * level * smoothstep(0.79, 0.88, hollow);
		c = mix(c, vec3(0.30, 0.36, 0.46), puddle * 0.66);
	}
	brush = fine - 0.5;
	// Washes of a warmer and a cooler colour, and dry strokes over them.
	float wash = noise_at(p * 0.031 + 0.4);
	float stroke = texture(valley_noise, vec2(p.x + p.y * 0.4, p.y * 1.6 - p.x * 0.7) * vec2(0.17, 0.46) + (wash - 0.5) * 1.3).g;
	c *= mix(vec3(0.90, 0.93, 1.05), vec3(1.04, 1.01, 0.96), smoothstep(0.36, 0.64, wash));
	c *= 1.0 + (smoothstep(0.55, 0.60, stroke) - smoothstep(0.42, 0.37, stroke)) * 0.038;
	ao = mix(1.0, 0.62, g.b * smoothstep(0.7, 0.3, small)) * mix(0.90, 1.0, fine);
	sky = cloud_at(p);
	ALBEDO = c;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(n + vec3(small - 0.5, 0.0, fine - 0.5) * 0.10 + vec3(sin(p.x * 18.8496 + (small - 0.5) * 1.4) * 0.55 * till, 0.0, 0.0)), 0.0)).xyz);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	float ndl = dot(NORMAL, LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		float sun = smoothstep(0.20, 0.80, ATTENUATION + brush * 0.55 * step(0.02, ATTENUATION)) * sky;
		vec3 lit = scene_light(ndl, sun, ao, 0.10);
		float glancing = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
		lit += vec3(0.46, 0.72, 1.05) * puddle * (0.12 + glancing * glancing);
		DIFFUSE_LIGHT += lit * LIGHT_COLOR / PI;
	} else {
		float sheen = smoothstep(0.80, 0.98, dot(reflect(-LIGHT, NORMAL), VIEW));
		DIFFUSE_LIGHT += (smoothstep(-0.2, 0.5, ndl) + puddle * sheen * 2.3) * lamplight(ATTENUATION) * LIGHT_COLOR / PI;
	}
}
