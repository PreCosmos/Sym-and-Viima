// The same drawing must stay in place as an Invi comes into the light.
// Face coordinates are in metres on the unscaled head. Screen right is the
// character's left. The two eyes share one drawing, mirrored at the nose.
uniform vec3 eye_at = vec3(0.045, -0.0205, 0.0405);
uniform vec3 mouth_at = vec3(0.0, -0.082, 0.026);
instance uniform vec2 eyes : instance_index(3) = vec2(0.0);
instance uniform float mouth : instance_index(4) = 8.0;
instance uniform vec2 gaze : instance_index(5) = vec2(0.0);
instance uniform float blink : instance_index(10) = 0.0;
instance uniform vec2 lip_scale : instance_index(11) = vec2(1.0);

vec2 on_sheet(float cell, vec2 uv) {
	return (vec2(mod(cell, 4.0), floor(cell / 4.0 + 0.01)) + clamp(uv, 0.004, 0.996)) * 0.25;
}

// A rotating head can carry a fine lash through a whole pixel in a frame.
// Integrate four subpixel positions, clamped within this expression's cell.
vec4 drawing(sampler2D sheet, float cell, vec2 uv) {
	vec2 x = clamp(dFdx(uv), vec2(-0.25), vec2(0.25));
	vec2 y = clamp(dFdy(uv), vec2(-0.25), vec2(0.25));
	vec2 a = (x + 3.0 * y) * 0.125;
	vec2 b = (3.0 * x - y) * 0.125;
	return (texture(sheet, on_sheet(cell, uv - a)) + texture(sheet, on_sheet(cell, uv + a)) +
			texture(sheet, on_sheet(cell, uv - b)) + texture(sheet, on_sheet(cell, uv + b))) * 0.25;
}

float spark_at(vec2 p, vec2 radius) {
	vec2 scaled = p / radius;
	float footprint = max(0.1, 0.5 * length(fwidth(scaled)));
	return (1.0 - smoothstep(1.0 - footprint, 1.0 + footprint, length(scaled))) / max(1.0, footprint);
}

float inside(vec2 uv) {
	vec2 a = step(abs(uv - 0.5), vec2(0.496));
	return a.x * a.y;
}

vec2 eye_coords(vec2 h) {
	vec2 uv = (vec2(abs(h.x), h.y) - eye_at.xy) / eye_at.z * vec2(0.5, -0.5);
	// Fuller, rounder openings on younger faces.
	uv.y /= mix(0.68, 0.84, smoothstep(0.033, 0.045, eye_at.z));
	return uv + 0.5;
}

// Compress the opening towards the curve traced by the closed lash.
// Only the lids move. The iris underneath stays round throughout the blink.
vec2 lid_coords(vec2 uv, float cell) {
	float close = (cell == 2.0 || cell == 3.0) ? 0.0 : blink;
	float x = uv.x - 0.5;
	float lid = 0.605 - 0.96 * x * x;
	uv.y = lid + (uv.y - lid) / (1.0 - 0.84 * close);
	return uv;
}

vec2 lip_coords(vec2 h) {
	return (h - mouth_at.xy) / (mouth_at.z * max(lip_scale, vec2(0.25))) * vec2(0.5, -0.5) + 0.5;
}
