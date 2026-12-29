// Shared by everything a person is made of.
//
// People ignore the shadow map: at this scale it only ever draws dirt on faces.
// Instead each vertex carries baked occlusion in COLOR.a, which pushes creases,
// the neck and the skin under the fringe into shade first, and `in_sun` (set by
// scripts/actors/sun_probe.gd) darkens the whole person under trees and roofs.

global uniform vec4 shade_tint : source_color;     // colour of the shadow side
// The numbers keep every material on one body in step: see outline_actor and invi.
instance uniform float in_sun : hint_range(0.0, 1.0), instance_index(0) = 1.0;
instance uniform float presence : hint_range(0.0, 1.0), instance_index(1) = 1.0;
instance uniform vec4 made : instance_index(2) = vec4(0.0, 0.0, 0.0, -1.0);   // where they begin, and how far they have got (w < 0: all there)

uniform vec4 tint : source_color = vec4(1.0);
uniform vec4 edge_tint : source_color = vec4(1.0, 0.62, 0.50, 1.0); // the warm line where light turns to shade
uniform float edge_width : hint_range(0.0, 0.3) = 0.06;
uniform float softness : hint_range(0.001, 0.2) = 0.018;
uniform float turn : hint_range(0.0, 1.0) = 0.50;  // where light turns to shade
uniform float occlusion : hint_range(0.0, 1.0) = 0.55;
uniform float rim : hint_range(0.0, 1.0) = 0.40;
uniform float flatten_light : hint_range(0.0, 1.0) = 0.0;

vec3 ink_free(vec3 c) {
	return pow(max(c, vec3(0.0)), vec3(2.2));
}

// A fine mesh instead of glass: for people who step through a door, and for
// anybody the camera would otherwise be inside of.
bool faded(vec2 pixel, float away) {
	float keep = presence * smoothstep(0.18, 0.46, away);
	return keep < 0.999 && fract(52.9829189 * fract(dot(pixel, vec2(0.06711056, 0.00583715)))) > keep;
}

const vec3 BURN = vec3(2.0, 1.40, 0.55);

// Somebody who is only just coming true, out of light. x: is this point of them here
// yet? y: how brightly the edge of it burns.
vec2 so_far(vec3 p) {
	if (made.w < 0.0) {
		return vec2(1.0, 0.0);
	}
	float rag = sin(p.x * 43.0 + p.y * 21.0) * sin(p.y * 37.0 - p.z * 29.0) * 0.030 + sin(p.x * 121.0 - p.z * 97.0) * 0.008;
	float k = made.w - distance(p, made.xyz) + rag;
	return vec2(step(0.0, k), smoothstep(0.17, 0.0, k));
}

// How lit a point is, from its normal, the light and the baked occlusion.
vec3 cel(vec3 n, vec3 l, float ao, float sun) {
	float shape = dot(n, l) * 0.5 + 0.5;
	float w = shape * mix(1.0, ao, occlusion);
	float lit = smoothstep(turn - softness, turn + softness, w) * sun;
	float near = smoothstep(turn - edge_width - softness * 2.0, turn - softness, w) * sun;
	float deep = smoothstep(0.10, 0.34, w);
	vec3 shade = shade_tint.rgb * mix(0.72, 1.02, deep);
	// The ground throws a little warmth back up into the side that lies in shade.
	shade += vec3(0.085, 0.050, 0.020) * smoothstep(0.42, 0.05, w) * sun;
	// Glaze a red edge over the penumbra, keeping its value between the two
	// adjacent tones. A hot stripe here cuts across the neck and shoulders.
	vec3 band = mix(shade, vec3(1.0), 0.18) * mix(vec3(1.0), edge_tint.rgb, 0.16);
	vec3 key = mix(vec3(0.86, 0.84, 0.88), vec3(1.0), smoothstep(0.36, 0.93, shape));
	vec3 paint = mix(mix(shade, band, near), key, lit);
	return paint * mix(1.0, 0.52 + 0.48 * ao, occlusion);
}

// Right beside a lantern things are bright, but they do not burn out.
float lamplight(float a) {
	return a < 1.0 ? a : 1.0 + 0.45 * (1.0 - exp(1.0 - a));
}
