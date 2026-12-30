shader_type spatial;
render_mode cull_back, ambient_light_disabled, specular_disabled;
// Wood, stone, houses, tools, animals: flat colour from the vertices (alpha =
// baked occlusion), brush strokes laid over it, crisp light, a thin rim, and snow
// that settles on anything facing up.

#include "valley.gdshaderinc"

uniform vec4 tint : source_color = vec4(1.0);
uniform float rim : hint_range(0.0, 1.0) = 0.22;
uniform float strokes : hint_range(0.0, 1.0) = 0.22;   // painted texture
uniform float stroke_size = 0.45;
uniform float softness : hint_range(0.005, 0.2) = 0.035;
uniform float snow_take : hint_range(0.0, 1.0) = 1.0;
uniform float drift : hint_range(0.0, 1.0) = 0.0;       // trunks: how much snow the wind has thrown against one side
uniform float glow : hint_range(0.0, 8.0) = 0.0;
uniform float grain : hint_range(0.0, 1.0) = 0.0;       // wood: streaks along UV.x, which is measured in metres
uniform float lit : hint_range(0.0, 8.0) = 0.0;         // windows and lanterns: how bright once it gets dark
uniform vec4 lamp_tone : source_color = vec4(1.0, 0.74, 0.36, 1.0);
uniform float room : hint_range(0.0, 1.0) = 0.0;        // windows: the lamp stands in one corner, the rest of the room is darker
uniform float sway : hint_range(0.0, 1.0) = 0.0;        // plants: how far the wind bends them, per metre of height
uniform float dissolve : hint_range(0.0, 1.0) = 0.0;
uniform float withers : hint_range(0.0, 1.0) = 0.0;     // wild things: brown and dry from the first frost until spring
uniform sampler2D painting : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float painted : hint_range(0.0, 1.0) = 0.0;     // concept art laid over the model (art/paint); UV.x < 0: no brush got there
uniform sampler2D skin : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;     // painted bark (art/make_skins.py): 0.5 leaves the colour as it is
uniform float skinned : hint_range(0.0, 1.0) = 0.0;
uniform float skin_size = 0.55;
instance uniform float late : hint_range(0.0, 1.0) = 0.3;                // nobody lights their lamp at the same minute

varying vec3 world_n;
varying vec3 world_p;
varying float sky;
varying float ao;
varying float on;
varying float brush;                                    // where light turns to shade, the brush shows

void vertex() {
	vec3 wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
	world_n = wn / max(length(wn), 0.0001);
	world_p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	if (sway > 0.0) {
		vec2 root = MODEL_MATRIX[3].xz;
		float h = max(VERTEX.y, 0.0);
		vec2 push = wind.xy * (0.3 + 1.4 * smoothstep(0.3, 0.9, gust_at(root))) * wind.z;
		push += vec2(sin(TIME * 2.3 + root.x * 3.0 + h * 2.0), cos(TIME * 1.9 + root.y * 3.0 + h * 2.4)) * 0.30 * (0.3 + wind.z);
		vec3 step_ = inverse(mat3(MODEL_MATRIX)) * vec3(push.x, 0.0, push.y);
		VERTEX += step_ * sway * h;
	}
	sky = cloud_at(world_p.xz);
	ao = mix(COLOR.a, 1.0, 0.55 * painted * step(0.0, UV.x));      // the painter has already put shade into the corners
	on = lit > 0.0 ? smoothstep(late, late + 0.3, lamps) : 0.0;
}

void fragment() {
	vec3 c = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2)) * tint.rgb;
	float art = painted * step(0.0, UV.x);
	c = mix(c, texture(painting, UV).rgb * 1.10 * tint.rgb, art);
	vec3 n = world_n / max(length(world_n), 0.001);
	vec3 k = pow(abs(n), vec3(4.0));
	k /= max(k.x + k.y + k.z, 0.001);
	vec3 q = world_p * stroke_size;
	float s = texture(valley_noise, q.zy * vec2(1.0, 0.35)).g * k.x + texture(valley_noise, q.xz).g * k.y + texture(valley_noise, q.xy * vec2(1.0, 0.35)).g * k.z;
	c *= 1.0 + (s - 0.5) * 2.0 * strokes * (1.0 - 0.6 * art);
	if (skinned > 0.0) {
		vec3 b = world_p * skin_size;
		vec3 hide = texture(skin, vec2(b.z, -b.y)).rgb * k.x + texture(skin, b.xz).rgb * k.y + texture(skin, vec2(b.x, -b.y)).rgb * k.z;
		c *= mix(vec3(1.0), hide * 2.0, skinned);
	}
	brush = (s - 0.5) * smoothstep(0.0, 0.2, strokes);
	if (grain > 0.0 && painted == 0.0) {
		float g = texture(valley_noise, UV * vec2(0.10, 1.9)).r * 0.55 + texture(valley_noise, UV * vec2(0.34, 5.3) + 0.4).g * 0.45;
		c *= 1.0 + (g - 0.5) * 1.6 * grain;
		c = mix(c, c * vec3(0.66, 0.56, 0.56), smoothstep(0.56, 0.68, g) * grain);
	}
	if (withers > 0.0) {
		float dry = smoothstep(0.75, 1.05, season) * (1.0 - smoothstep(2.0, 2.35, season));
		c = mix(c, vec3(0.42, 0.29, 0.16) * (0.35 + 1.1 * dot(c, vec3(0.3, 0.5, 0.2))), dry * withers);
	}
	vec3 shine = lamp_tone.rgb * mix(0.75, 1.1, s);
	if (room > 0.0) {
		shine *= mix(vec3(1.0), mix(vec3(1.10, 1.04, 0.95), vec3(0.80, 0.50, 0.36), smoothstep(0.50, 0.92, COLOR.b)), room);
	}
	c = mix(c, shine, on);
	float up = smoothstep(0.35, 0.85, n.y);
	if (drift > 0.0) {
		up = max(up, drift * smoothstep(0.30, 1.0, dot(n, vec3(-0.77, 0.12, -0.62)) + (s - 0.5) * 0.8));
	}
	c = mix(c, with_snow(c, up, 1.0 - s), snow_take);
	c *= mix(1.0, 0.72, wetness * (1.0 - snow_amount) * snow_take);
	if (dissolve > 0.0 && fract(sin(dot(floor(world_p * 60.0), vec3(12.9898, 78.233, 37.719))) * 43758.5453) < dissolve) {
		discard;
	}
	ALBEDO = c;
	// Bright from across the valley, but it must not dazzle anybody who talks in front of it.
	EMISSION = c * (glow + lit * on * mix(0.35, 1.0, smoothstep(2.0, 15.0, length(VERTEX))));
	NORMAL = dot(NORMAL, NORMAL) > 0.01 ? NORMAL : VIEW;     // slivers have no direction of their own
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	float ndl = dot(NORMAL, LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		ndl += brush * 0.32;
		float sun = smoothstep(0.25, 0.75, ATTENUATION + brush * 0.45 * step(0.02, ATTENUATION)) * sky;
		float edge = smoothstep(0.64, 0.74, 1.0 - max(dot(NORMAL, VIEW), 0.0)) * smoothstep(0.0, 0.3, ndl) * sun;
		DIFFUSE_LIGHT += (scene_light(ndl, sun, ao, softness) + edge * rim) * LIGHT_COLOR / PI;
	} else {
		DIFFUSE_LIGHT += smoothstep(-0.10, 0.25, ndl) * lamplight(ATTENUATION) * LIGHT_COLOR / PI;
	}
}
