shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled;
// Leaf cards. The crown's normals are spherical, so a hundred little cards shade
// like one soft shape. `ramp` holds the whole year from left (first day of
// autumn) to right (last day of summer); its alpha is how many leaves are left.
// Vertex colour is data here: r = brightness, g = sway, b = this card's dice roll.
// Every plant runs a little early or late, so the forest turns unevenly.

#include "valley.gdshaderinc"

uniform sampler2D leaf_tex : filter_linear_mipmap_anisotropic, repeat_disable, hint_default_white;
uniform sampler2D ramp : source_color, filter_linear, repeat_enable;
uniform float sway : hint_range(0.0, 1.0) = 0.16;
uniform float spread : hint_range(0.0, 1.5) = 0.45;      // how far apart neighbours are in the year
uniform float drawing : hint_range(0.0, 1.0) = 0.55;     // how much single leaves show
uniform float through : hint_range(0.0, 1.0) = 0.55;     // light shining through
uniform float snow_from : hint_range(0.0, 1.0) = 0.05;   // how steep a leaf may be and still carry snow
uniform float ridge : hint_range(0.0, 1.0) = 0.0;        // conifers: snow lies along the middle of a branch, the needles stay dark

varying float dice;
varying vec3 world_n;
varying float when;
varying float sky;
varying float own;
varying float bright;

void vertex() {
	vec2 home = MODEL_MATRIX[3].xz;
	own = fract(sin(dot(floor(home * 10.0), vec2(41.3, 289.1))) * 43758.5453);
	if (ridge > 0.0) {
		// The fir boughs in nature.py fan out from the trunk. Stagger them
		// in height and length, and let snow weigh down their outside edges.
		float spread_out = mix(1.12, 1.34, own) * mix(0.93, 1.15, COLOR.b);
		float edge = abs(UV.x - 0.5) * 2.0;
		float droop = 0.22 + COLOR.b * 0.24 + 0.32 * edge + snow_amount * 0.15;
		float sweep = droop * length(VERTEX.xz) + edge * 0.24;
		VERTEX.y -= ridge * min(1.15, sweep) * smoothstep(0.15, 0.56, COLOR.g);
		VERTEX.xz *= mix(1.0, spread_out, ridge);
	}
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float gust = gust_at(w.xz);
	vec3 push = vec3(wind.x, 0.0, wind.y) * (0.15 + 1.5 * smoothstep(0.3, 0.9, gust)) * wind.z;
	push += vec3(sin(TIME * 2.6 + w.x * 1.7 + w.y), sin(TIME * 2.2 + w.z * 1.9) * 0.5, cos(TIME * 2.4 + w.y * 1.6 + w.z)) * 0.22 * (0.25 + wind.z);
	VERTEX += (inverse(mat3(MODEL_MATRIX)) * push) * sway * COLOR.g;
	dice = COLOR.b;
	bright = COLOR.r;
	world_n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	// They let go one by one, but nobody comes out before the snow has gone.
	float apart = spread * mix(1.0, 0.18, smoothstep(1.0, 1.4, season) * (1.0 - smoothstep(2.15, 2.8, season)));
	when = fract((season + (own - 0.5) * apart) * 0.25);
	sky = cloud_at(w.xz);
}

void fragment() {
	vec4 r = texture(ramp, vec2(when, 0.5));
	vec4 t = texture(leaf_tex, UV);
	if (dice * 0.98 + 0.02 > r.a) {
		discard;
	}
	vec2 px = UV * vec2(textureSize(leaf_tex, 0));
	vec2 ddx = dFdx(px);
	vec2 ddy = dFdy(px);
	if (!IN_SHADOW_PASS) {       // what hangs in the way doesn't fade, it gets smaller, one card after the other
		bool solid = dot(ddx, ddx) + dot(ddy, ddy) < 0.000001;       // no picture on it: a blade, or the dark heart of a crown
		if (solid && drawing > 0.0 && !FRONT_FACING) {
			discard;                                                 // nobody should see a tree from the inside
		}
		float keep = out_of_the_way(VERTEX, (VIEW_MATRIX * vec4(player_pos.xyz + vec3(0.0, 1.0, 0.0), 1.0)).xyz);
		if (keep < 0.999) {
			vec3 w = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
			float hole = solid ? 0.78 + 0.14 * sin(w.x * 7.0 + w.y * 5.0) * sin(w.z * 7.0 - w.y * 6.0) - keep : length(UV * 2.0 - 1.0) + (0.5 - t.r) * 0.6 + dice * 0.6 - keep * 2.1;
			if (hole > 0.0) {
				discard;
			}
		}
	}
	float lod = max(0.0, 0.5 * log2(max(max(dot(ddx, ddx), dot(ddy, ddy)), 0.0001)));
	ALPHA = clamp(t.a * (1.0 + lod * 0.30), 0.0, 1.0);         // or far trees go bald
	ALPHA_SCISSOR_THRESHOLD = 0.45;       // no ALPHA_ANTIALIASING_EDGE: that would draw leaves too late for the Invi to bend them
	vec3 c = r.rgb * mix(0.52, 1.34, COLOR.r) * mix(1.0, mix(0.55, 1.42, t.r), drawing);
	// Cool blue bounced light on a crown's underside, sun-yellow edges.
	// Pale blossom keeps its own colour, and snow is painted on last.
	float green = smoothstep(0.0, 0.12, r.g - r.r);
	vec3 shade = mix(vec3(0.87, 0.77, 1.18), vec3(0.54, 0.81, 1.42), green);
	vec3 tip = mix(vec3(1.08, 1.04, 0.94), vec3(1.19, 1.05, 0.88), green);
	float high = smoothstep(0.30, 0.91, bright + (t.r - 0.5) * drawing * 0.32);
	c *= mix(shade, tip, high) * mix(0.88, 1.12, own);
	float up = smoothstep(snow_from, snow_from * 0.45 + 0.73, world_n.y + (dice - 0.5) * snow_from) * mix(0.75, 1.0, COLOR.r);
	up *= 1.0 - ridge * smoothstep(0.18, 0.80, abs(UV.x - 0.5) * 2.0 + (0.55 - t.r) * 0.5 + (dice - 0.5) * 0.35);
	c = with_snow(c, up, 1.0 - t.r);
	ALBEDO = c;
	NORMAL = normalize((VIEW_MATRIX * vec4(world_n, 0.0)).xyz);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	float ndl = dot(NORMAL, LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		float sun = mix(0.18, 1.0, smoothstep(0.25, 0.75, ATTENUATION)) * sky;
		vec3 k = scene_light(ndl + 0.10, sun, mix(0.45, 1.0, bright), 0.055);
		float back = smoothstep(0.26, 1.0, dot(-LIGHT, VIEW)) * (1.0 - smoothstep(-0.6, 0.35, ndl));
		float fine = smoothstep(0.44, 0.84, bright + 0.12 * dice);
		k += vec3(1.50, 1.02, 0.48) * back * through * sky * mix(0.40, 1.0, fine);
		float brim = smoothstep(0.57, 0.79, 1.0 - abs(dot(VIEW, NORMAL))) * smoothstep(-0.15, 0.60, ndl);
		k += vec3(0.35, 0.24, 0.10) * brim * fine * sun;
		DIFFUSE_LIGHT += k * LIGHT_COLOR / PI;
	} else {
		DIFFUSE_LIGHT += smoothstep(-0.3, 0.6, ndl) * lamplight(ATTENUATION) * LIGHT_COLOR / PI;
	}
}
