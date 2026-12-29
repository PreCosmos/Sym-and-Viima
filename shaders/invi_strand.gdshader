shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded, shadows_disabled, fog_disabled;
// The hair of the unseen: threads of light, so fine and so faint that one mostly
// notices them when they move. Same strands as strand.gdshader, most of them dark.

uniform vec4 warm : source_color = vec4(1.0, 0.88, 0.62, 1.0);
uniform vec4 cool : source_color = vec4(0.62, 0.88, 1.0, 1.0);
uniform float strength : hint_range(0.0, 1.0) = 0.09;

instance uniform float presence : hint_range(0.0, 1.0), instance_index(1) = 1.0;
#include "fibres.gdshaderinc"

varying float own;
varying float high;

float dice(float x) {
	return fract(sin(x * 127.1) * 43758.5453);
}

void vertex() {
	own = dice(floor(UV.x));
	high = VERTEX.y;
	float edge = fract(UV.x) < 0.5 ? -1.0 : 1.0;
	vec3 across = normalize(cross(NORMAL, normalize(TANGENT)));
	float free = UV.y * UV.y;
	VERTEX += comb(UV.y);
	float now = TIME * (0.6 + own * 0.5);
	float wave = sin(now + own * 40.0 + UV.y * 3.0);
	VERTEX += (across * wave + NORMAL * sin(now * 0.7 + own * 90.0) + hair_wind * (0.5 + 0.3 * wave)) * 0.005 * free * (1.0 - 0.5 * wetness);
	float d = max(0.05, -(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z);
	float half_px = d / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
	VERTEX += across * edge * (max(half_px * 0.8, 0.00022) - max(UV2.x, 0.0) * 0.001);
	if (own < 0.72) {                                     // most of them stay dark
		VERTEX = vec3(0.0);
	}
}

void fragment() {
	float away = length(VERTEX);
	float run = 0.35 + 0.65 * smoothstep(0.2, 1.0, sin(UV.y * 5.0 - TIME * 0.5 + own * 60.0));
	float show = smoothstep(0.10, 0.75, high) * smoothstep(0.35, 1.1, away) * smoothstep(6.5, 2.0, away);
	ALBEDO = mix(cool.rgb, warm.rgb, smoothstep(0.9, 1.4, high)) * run * strength * show * presence * (1.0 - 0.5 * UV.y);
}
