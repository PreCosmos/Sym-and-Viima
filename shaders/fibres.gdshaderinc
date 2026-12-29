// The whole lock and its loose fibres share a direction of travel. The bones
// carry the weight. The last few millimetres respond to the relative air speed.
global uniform float wetness;
instance uniform vec3 toss : instance_index(9) = vec3(0.0);
instance uniform vec3 hair_wind : instance_index(12) = vec3(0.0);

vec3 comb(float u) {
	// The range [-2, -1] is reserved for the stiffer hair on the jaw and lip.
	float flex = u < -0.5 ? (u + 2.0) * 0.32 : u;
	return (toss + hair_wind * 0.0035) * flex * flex;
}

// Two lobes along the fibre. White light reflected at the cuticle and a
// broader, coloured reflection shifted the other way by the scale tilt.
// The light peaks when the half-vector is perpendicular to the hair.
vec3 hair_sheen(vec3 t, vec3 n, vec3 l, vec3 v, vec3 pigment, vec3 glint, float tilt, float rough) {
	vec3 h = normalize(l + v);
	float a = dot(t, h);
	float shift = tilt * dot(n, h);
	float s = a + shift;
	float b = a - 1.6 * shift;
	float m = mix(1.0, 1.6, wetness) / rough;
	float primary = exp2(-s * s * 122.0 * m);
	float secondary = exp2(-b * b * 32.0 * m);
	float grazing = 1.0 - clamp(dot(l, h), 0.0, 1.0);
	float fresnel = 0.21 + 0.76 * grazing * grazing * grazing * grazing;
	return glint * fresnel * primary * (1.0 + wetness * 0.55) + sqrt(pigment) * secondary * 0.46;
}
