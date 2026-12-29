shader_type sky;
// A painted sky: graded air, two banks of cumulus lit by the real sun, brushed
// cirrus, blue mountains behind the valley, and a proper night.

uniform vec4 zenith : source_color = vec4(0.18, 0.45, 0.80, 1.0);
uniform vec4 middle : source_color = vec4(0.45, 0.71, 0.92, 1.0);
uniform vec4 horizon : source_color = vec4(0.77, 0.90, 0.96, 1.0);
uniform vec4 sun_tone : source_color = vec4(1.0, 0.93, 0.78, 1.0);
uniform vec4 cloud_lit : source_color = vec4(1.0);
uniform vec4 cloud_shade : source_color = vec4(0.65, 0.73, 0.89, 1.0);
uniform vec4 hills : source_color = vec4(0.42, 0.55, 0.76, 1.0);
uniform vec3 sun_dir = vec3(0.6, 0.6, -0.4);
uniform vec4 glow : source_color = vec4(1.0, 0.62, 0.28, 0.0);   // a low sun: its colour, and how much of it (alpha)
uniform vec3 moon_dir = vec3(-0.5, 0.5, 0.4);
uniform float moon_phase : hint_range(0.0, 1.0) = 0.5;   // 0 new, 0.5 full
uniform float stars : hint_range(0.0, 1.0) = 0.0;
uniform float cover : hint_range(0.0, 1.0) = 0.45;       // how many clouds
uniform float overcast : hint_range(0.0, 1.0) = 0.0;     // grey lid
uniform float drift = 0.0;
uniform float open : hint_range(0.0, 1.0) = 0.0;         // no hills, no clouds, every star there is
uniform float flash = -1.0;                              // a light that goes from one end of the sky (0) to the other (1)
uniform sampler2D clouds_near : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D clouds_far : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;

const float PI2 = 6.28318530718;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

// Stars on the six sides of a cube. `radius` is in radians; one pixel is about 0.001.
vec3 star_field(vec3 dir, float n, float many, float radius, float bright) {
	vec3 a = abs(dir);
	vec2 q;
	float face;
	if (a.y >= a.x && a.y >= a.z) {
		q = dir.xz / a.y;
		face = 1.0;
	} else if (a.x >= a.z) {
		q = dir.zy / a.x;
		face = dir.x > 0.0 ? 2.0 : 3.0;
	} else {
		q = dir.xy / a.z;
		face = dir.z > 0.0 ? 4.0 : 5.0;
	}
	vec2 g = q * n;
	vec2 cell = floor(g) + face * 53.0;
	float h = hash(cell);
	if (h > many) {
		return vec3(0.0);
	}
	float big = pow(hash(cell + 1.3), 7.0);
	vec2 spot = 0.5 + (vec2(hash(cell + 3.1), hash(cell + 7.7)) - 0.5) * mix(0.72, 0.24, big);    // the big ones need room
	vec2 at = (floor(g) + spot) / n;
	vec3 there = face < 1.5 ? vec3(at.x, sign(dir.y), at.y) : (face < 3.5 ? vec3(sign(dir.x), at.y, at.x) : vec3(at.x, at.y, sign(dir.z)));
	float r = distance(dir, normalize(there));
	float s = radius * mix(0.75, 1.9, big);
	float room = min(min(spot.x, 1.0 - spot.x), min(spot.y, 1.0 - spot.y));
	float light = smoothstep(s, s * 0.2, r) + big * 0.40 * exp(-r * r / (s * s * 10.0)) * smoothstep(room, room * 0.3, length(g - floor(g) - spot));
	float tw = 0.74 + 0.26 * sin(TIME * (1.1 + hash(cell + 5.5) * 2.6) + h * 90.0);
	vec3 hue = mix(vec3(0.70, 0.83, 1.0), vec3(1.0, 0.85, 0.68), smoothstep(0.35, 1.0, hash(cell + 9.0)));
	return hue * light * mix(0.42, 1.7, big) * tw * bright;
}

vec4 bank(sampler2D strip, vec3 dir, float az, float el, float top, float shift, float gate, vec3 right, vec3 upward) {
	vec2 uv = vec2(az + shift, 1.0 - el / top);
	if (uv.y < 0.002 || uv.y > 0.998) {
		return vec4(0.0);
	}
	vec4 s = textureLod(strip, uv, 0.0);
	vec2 e = s.rg * 2.0 - 1.0;
	vec3 n = normalize(right * e.x + upward * e.y - dir * sqrt(max(0.0, 1.0 - dot(e, e))));
	float w = dot(n, sun_dir) * 0.5 + 0.5;
	float brush = textureLod(noise, uv * vec2(14.0, 3.0), 0.0).g - 0.5;
	// B records height within this particular heap of cloud. Soft reflected
	// sky underneath, then two sharper planes where the billows catch the sun.
	float tower = smoothstep(0.02, 0.80, s.b + brush * 0.12);
	float lit = smoothstep(0.42, 0.51, w + brush * 0.13) * 0.62 + smoothstep(0.66, 0.78, w + brush * 0.10) * 0.38;
	lit *= mix(0.62, 1.0, tower);
	lit *= mix(0.34, 1.0, smoothstep(-0.46, 0.16, n.y + brush * 0.34));
	vec3 shade = cloud_shade.rgb * mix(vec3(0.72, 0.76, 0.88), vec3(1.05, 1.08, 1.15), tower);
	shade *= mix(0.86, 1.13, smoothstep(0.25, 0.85, n.y * 0.5 + 0.5 + brush * 0.12));
	vec3 c = mix(shade, cloud_lit.rgb, lit);
	float ahead = max(dot(dir, sun_dir), 0.0);
	float thin = 1.0 - smoothstep(0.50, 0.98, s.a);
	float silver = smoothstep(0.18, 0.66, thin + brush * 0.32) * smoothstep(0.32, 0.72, w);
	c = mix(c, cloud_lit.rgb * vec3(1.16, 1.09, 1.00), silver * 0.65);
	c += sun_tone.rgb * thin * thin * pow(ahead, 5.0) * 0.40;
	c = mix(c, glow.rgb * mix(0.62, 1.25, thin), glow.a * pow(ahead, 6.0) * mix(0.34, 0.92, thin));
	gate += glow.a * smoothstep(0.90, 0.985, ahead) * 0.42;       // clouds make room for a low sun
	float a = smoothstep(0.47 + gate, 0.53 + gate, s.a);
	return vec4(c, a);
}

void sky() {
	vec3 dir = normalize(EYEDIR);
	float up = dir.y;
	float el = asin(clamp(up, -1.0, 1.0));
	float az = atan(dir.x, dir.z) / PI2 + 0.5;
	vec3 right = normalize(vec3(dir.z, 0.0, -dir.x) + vec3(0.00001));
	vec3 upward = cross(dir, right);
	if (upward.y < 0.0) {
		upward = -upward;
	}

	float y = clamp(up, 0.0, 1.0);
	vec3 c = mix(horizon.rgb, middle.rgb, smoothstep(0.0, 0.32, y));
	c = mix(c, zenith.rgb, smoothstep(0.14, 0.74, y));
	float ahead = max(dot(dir, sun_dir), 0.0);
	float low = 1.0 - smoothstep(0.05, 0.55, sun_dir.y);
	c = mix(c, sun_tone.rgb, pow(ahead, 5.0) * 0.40 * low * (1.0 - y) * (1.0 - overcast));
	c += sun_tone.rgb * (pow(ahead, 40.0) * 0.28 + pow(ahead, 380.0) * 0.45) * (1.0 - overcast);
	if (glow.a > 0.0) {
		c = mix(c, glow.rgb, pow(ahead, 3.5) * pow(1.0 - y, 2.2) * glow.a * 0.82);
		vec3 sr = normalize(cross(vec3(0.0, 1.0, 0.0), sun_dir));
		vec2 sp = vec2(dot(dir, sr), dot(dir, cross(sun_dir, sr)));
		float turn = atan(sp.y, sp.x) / PI2;
		float ray = textureLod(noise, vec2(turn * 3.0, 0.21 + TIME * 0.0011), 0.0).r * 0.6 + textureLod(noise, vec2(turn * 7.0, 0.67 - TIME * 0.0016), 0.0).r * 0.4;
		c += glow.rgb * smoothstep(0.46, 0.68, ray) * pow(ahead, 11.0) * (1.0 - pow(ahead, 900.0)) * glow.a * 0.34;
	}

	if (open > 0.0) {                                                         // nothing but sky, and a thread of light where it meets itself
		c = mix(c, mix(vec3(0.036, 0.050, 0.175), vec3(0.007, 0.012, 0.055), smoothstep(0.0, 0.60, y)), open);
		c += vec3(0.034, 0.056, 0.136) * exp(-abs(up) * 46.0) * open;
	}
	if (stars > 0.0) {
		vec3 pole = normalize(vec3(0.62, 0.42, 0.66));                       // the river of light lies across this axis
		vec3 e1 = normalize(cross(pole, vec3(0.0, 1.0, 0.0)));
		vec3 e2 = cross(pole, e1);
		float across = dot(dir, pole);
		float along = atan(dot(dir, e2), dot(dir, e1)) / PI2;
		float cloudy = textureLod(noise, vec2(along * 3.0, across * 0.78), 0.0).r;       // whole numbers: it has to close
		float fine = textureLod(noise, vec2(along * 9.0, across * 2.0) + 0.37, 0.0).g;
		float wide = across + (cloudy - 0.5) * 0.30;
		float river = exp(-wide * wide * 26.0);
		float heart = exp(-wide * wide * 110.0) * smoothstep(0.30, 0.75, cloudy * 0.6 + fine * 0.4);
		float lanes = smoothstep(0.60, 0.42, textureLod(noise, vec2(along * 6.0 + across * 0.7, across * 2.3) + vec2(0.13, 0.61), 0.0).r + abs(wide) * 0.8);
		vec3 glowing = mix(vec3(0.13, 0.17, 0.46), vec3(0.23, 0.42, 0.62), smoothstep(0.35, 0.70, fine)) * river * (0.35 + 0.65 * cloudy);
		glowing += mix(vec3(0.62, 0.42, 0.70), vec3(0.98, 0.78, 0.66), smoothstep(0.40, 0.72, cloudy)) * heart * 0.42;
		glowing *= 1.0 - 0.72 * lanes * river;
		vec3 night = glowing * 0.66;
		night += star_field(dir, 21.0, 0.34, 0.00190, 1.0);
		night += star_field(dir, 58.0, 0.30 + 0.25 * river, 0.00120, 0.62);
		night += star_field(dir, 130.0, 0.10 + 0.62 * river * (1.0 - 0.7 * lanes), 0.00082, 0.40);
		// every now and then one of them falls
		float beat = floor(TIME / 13.0);
		float t = (fract(TIME / 13.0) * 13.0 - 1.0) / 0.85;
		if (t > 0.0 && t < 1.0) {
			float turn = hash(vec2(beat, 1.7)) * PI2;
			vec3 from = normalize(vec3(sin(turn), 0.45 + 0.55 * hash(vec2(beat, 4.1)), cos(turn)));
			vec3 way = normalize(cross(from, normalize(vec3(hash(vec2(beat, 8.3)) - 0.5, 0.35, hash(vec2(beat, 2.9)) - 0.5))));
			vec3 side = cross(from, way);
			float s = dot(dir, way) - t * 0.42;
			float tail = smoothstep(-0.16, 0.0, s) * step(s, 0.0015);
			float w = abs(dot(dir, side));
			night += vec3(0.85, 0.93, 1.0) * tail * tail * smoothstep(0.0016 * tail + 0.0004, 0.0, w) * step(0.6, dot(dir, from)) * sin(t * 3.14159) * 1.6;
		}
		c += night * stars * smoothstep(mix(0.02, -0.03, open), mix(0.28, 0.03, open), up) * (1.0 - overcast) * (1.0 + 0.55 * open);
	}

	// moon
	float md = dot(dir, moon_dir);
	if (md > 0.99 && stars > 0.0) {
		vec3 mr = normalize(cross(vec3(0.0, 1.0, 0.0), moon_dir));
		vec3 mu = cross(moon_dir, mr);
		vec2 m = vec2(dot(dir, mr), dot(dir, mu)) / 0.052;
		float r = length(m);
		float disc = smoothstep(1.0, 0.97, r);
		float bulge = sqrt(max(0.0, 1.0 - r * r));
		float ang = moon_phase * PI2;
		float day = smoothstep(-0.05, 0.10, dot(vec3(m, bulge), vec3(sin(ang), 0.0, -cos(ang))));
		float seas = textureLod(noise, m * 0.10 + 0.35, 0.0).r;
		vec3 face = mix(vec3(0.80, 0.84, 0.95), vec3(1.0, 0.98, 0.92), smoothstep(0.42, 0.56, seas));
		c = mix(c, mix(c * 1.1, face, day), disc * smoothstep(0.0, 0.4, stars));
	}
	float full = 0.5 - 0.5 * cos(moon_phase * PI2);
	c += vec3(0.42, 0.52, 0.85) * (pow(max(md, 0.0), 120.0) * 0.40 + pow(max(md, 0.0), 14.0) * 0.12) * stars * full;

	// sun disc
	float width = mix(0.99935, 0.99860, glow.a);
	float disc = smoothstep(width, width + 0.0002, dot(dir, sun_dir));
	c = mix(c, mix(vec3(1.0, 0.985, 0.93) * 2.6, vec3(2.1, 1.62, 0.86), glow.a), disc * (1.0 - overcast));

	// brushed cirrus
	if (up > 0.02) {
		vec2 q = dir.xz / (up + 0.18);
		float w1 = textureLod(noise, q * vec2(0.055, 0.16) + drift * 1.4, 0.0).r;
		vec2 stroke = vec2(q.x, q.y + q.x * 0.13 + w1 * 0.27);
		vec2 texture_ = textureLod(noise, stroke * vec2(0.13, 0.42) + drift * 1.4 + 0.3, 0.0).rg;
		float wisps = w1 * 0.56 + texture_.r * 0.23 + texture_.g * 0.27;
		float wisp = smoothstep(0.53, 0.85, wisps) * smoothstep(0.04, 0.35, up) * mix(0.18, 0.45, cover);
		c = mix(c, mix(cloud_lit.rgb, cloud_shade.rgb, 0.18), wisp * (1.0 - overcast) * (1.0 - 0.72 * stars) * (1.0 - open));
	}

	float gate = mix(0.30, 0.0, smoothstep(0.0, 0.45, cover));
	vec4 far = bank(clouds_far, dir, az, el - 0.055, 0.305, drift * 0.6, gate, right, upward);
	c = mix(c, mix(far.rgb, horizon.rgb, 0.42), far.a * mix(0.92, 0.45, stars) * (1.0 - open));
	vec4 near = bank(clouds_near, dir, az, el - 0.03, 0.98, drift, gate, right, upward);
	float haze = smoothstep(0.42, 0.02, el);
	c = mix(c, mix(near.rgb, horizon.rgb, haze * 0.38) * mix(1.0, 0.62, stars), near.a * mix(1.0, 0.46, stars) * (1.0 - open));

	if (overcast > 0.0) {
		vec2 q = dir.xz / (max(up, 0.0) + 0.22);
		float o = textureLod(noise, q * 0.10 + drift * 3.0, 0.0).r * 0.6 + textureLod(noise, q * 0.27 + drift * 4.0, 0.0).g * 0.4;
		vec3 lid = mix(cloud_shade.rgb * 0.92, mix(cloud_shade.rgb, cloud_lit.rgb, 0.45), smoothstep(0.35, 0.65, o));
		c = mix(c, mix(lid, horizon.rgb, smoothstep(0.35, 0.0, y) * 0.6), overcast);
	}

	// Three ridges. Long planes of exposed stone, broken streaks of snow near
	// the high peaks, and a wash of air between each ridge and the next.
	for (int i = 0; i < 3; i++) {
		float k = float(i);
		float s = 1.0 + k;
		float ridge = 1.0 - abs(textureLod(noise, vec2(az * s, 0.13 + k * 0.29), 0.0).r * 2.0 - 1.0);
		float crag = 1.0 - abs(textureLod(noise, vec2(az * s * 3.0, 0.53 + k * 0.21), 0.0).r * 2.0 - 1.0);
		float top = (0.30 - k * 0.055) * ridge * ridge * (0.72 + 0.28 * crag) + 0.012 * textureLod(noise, vec2(az * s * 9.0, 0.77), 0.0).r + 0.030;
		if (el < top && open < 1.0) {
			float on = smoothstep(0.0, 0.0035, top - el) * (1.0 - open);
			float side = dot(right, sun_dir);
			vec2 slope = vec2(az * s * 5.0 + el * 0.72, el * 0.48 + k * 0.31);
			float vein = textureLod(noise, slope, 0.0).r;
			float flake = textureLod(noise, slope * 2.0 + 0.13, 0.0).g;
			float rock = vein + (flake - 0.5) * 0.33;
			float face = smoothstep(-0.07, 0.06, (rock - 0.5) * side + 0.12 * sun_dir.y);
			vec3 tone = mix(horizon.rgb, hills.rgb, 0.48 + k * 0.20);
			tone *= mix(vec3(0.82, 0.90, 1.00), vec3(1.08, 1.03, 1.00), face * (1.0 - overcast));
			float frost = smoothstep(0.23, 0.255, el + (rock - 0.5) * 0.13);
			vec3 snow = mix(cloud_shade.rgb, cloud_lit.rgb, 0.20 + 0.68 * face);
			tone = mix(tone, snow, frost * 0.86);
			tone = mix(tone, horizon.rgb, smoothstep(0.0, 0.19, top - el) * 0.55);
			tone = mix(tone, glow.rgb, pow(ahead, 7.0) * glow.a * mix(0.62, 0.40, k * 0.5));
			c = mix(c, tone, on);
		}
	}
	if (up < 0.0) {
		c = mix(c, mix(mix(horizon.rgb, hills.rgb, 0.35), vec3(0.070, 0.106, 0.311), open), smoothstep(0.0, -0.05, up));
	}
	if (flash > -0.9) {
		float s = 0.5 - dir.x * 0.5;
		float front = exp(-17.64 * (s - flash) * (s - flash));
		float after = smoothstep(flash, flash - 0.65, s) * (1.0 - smoothstep(0.6, 1.5, flash));
		c += vec3(1.0, 0.84, 0.50) * (front * 0.92 + after * 0.34) * mix(1.0, 0.55, y);
	}
	COLOR = c;
}
