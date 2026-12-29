// One palette for the turf underfoot, the blades and the far slopes. Broad,
// cool washes break into warmer patches on the scale of a few tufts.
vec3 meadow_tone(vec2 p, float big, float small) {
	vec3 c = grass_tone(p, big, small);
	float green = smoothstep(0.0, 0.16, c.g - c.r);
	vec3 cool = mix(vec3(0.72, 0.78, 1.26), vec3(0.48, 0.75, 1.45), green);
	vec3 warm = mix(vec3(1.05, 0.96, 0.84), vec3(0.99, 1.02, 1.04), green);
	float warmth = smoothstep(0.30, 0.69, big * 0.68 + small * 0.32);
	return c * mix(cool, warm, warmth);
}

// A crest crosses the whole meadow. Stems follow the same wind at different
// rates, so the flowers nod a little after the grass has bent.
float wind_crest(vec2 p, float gust, float delay) {
	float along = dot(p, wind.xy) - (TIME - delay) * 2.15;
	float crest = sin(along * 1.7 + 7.0 * gust + sin(p.y * 1.35 + p.x * 0.4));
	return smoothstep(0.10, 0.96, crest) * smoothstep(0.25, 0.75, gust);
}
