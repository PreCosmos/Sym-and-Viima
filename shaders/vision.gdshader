shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;
// What the sky offers: pictures made of stars that draw themselves, and go out when
// somebody says no thank you. art/make_visions.py paints them: r = the line and its
// glow, g = how soon that bit of it is drawn, b = the stars it hangs from.

uniform sampler2D drawing : filter_linear_mipmap, repeat_disable;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform float drawn : hint_range(0.0, 1.0) = 0.0;
uniform float gone : hint_range(0.0, 1.0) = 0.0;
uniform float strength = 1.0;
uniform bool wheels = false;                     // the works behind it all
uniform vec4 gold : source_color = vec4(1.0, 0.80, 0.42, 1.0);
uniform vec4 pale : source_color = vec4(0.72, 0.86, 1.0, 1.0);

const float TURN = 6.28318530718;

vec2 wheel(vec2 p, float at, float teeth, float speed, float w) {
	float r = length(p);
	float a = atan(p.y, p.x) / TURN + TIME * speed;
	float line = smoothstep(w, w * 0.25, abs(r - at));
	float tooth = smoothstep(0.10, 0.04, abs(fract(a * teeth) - 0.5)) * step(at, r) * smoothstep(at + 0.026, at + 0.024, r);
	float mark = smoothstep(0.055, 0.02, abs(fract(a * teeth * 0.25) - 0.5)) * step(r, at) * step(at - 0.040, r);
	float ang = fract(a) - 0.5;
	float star = exp(-pow(length(vec2(ang * TURN * at, r - at)) / 0.012, 2.0)) * 2.4 + exp(-pow(length(vec2(ang * TURN * at, r - at)) / 0.045, 2.0)) * 0.35;
	return vec2(line * 0.55 + tooth * 0.42 + mark * 0.5, star);
}

void fragment() {
	vec3 c = vec3(0.0);
	if (wheels) {
		vec2 p = (UV - 0.5) * vec2(2.0, 2.0);
		p.y += 0.10;
		vec2 s = vec2(0.0);
		s += wheel(p, 0.22, 24.0, 0.0110, 0.0040);
		s += wheel(p, 0.36, 60.0, -0.0062, 0.0030);
		s += wheel(p, 0.52, 48.0, 0.0042, 0.0045);
		s += wheel(p, 0.70, 120.0, -0.0025, 0.0032);
		s += wheel(p, 0.90, 96.0, 0.0016, 0.0050);
		s += wheel(p - vec2(0.61, 0.33), 0.17, 28.0, -0.0140, 0.0036) * 0.8;
		s += wheel(p - vec2(-0.66, 0.24), 0.21, 36.0, 0.0105, 0.0036) * 0.8;
		float r = length(p);
		float spoke = smoothstep(0.0035, 0.0, abs(sin(atan(p.y, p.x) * 6.0 + TIME * 0.02)) * r / 6.0) * smoothstep(0.06, 0.08, r) * smoothstep(0.225, 0.215, r);
		s.x += spoke * 0.4;
		float seen = smoothstep(drawn * 1.35, drawn * 1.35 - 0.25, r) * (1.0 - gone);
		c = (pale.rgb * s.x * 0.62 + gold.rgb * s.y) * seen * smoothstep(1.0, 0.85, max(abs(UV.x - 0.5), abs(UV.y - 0.5)) * 2.0);
	} else {
		vec2 uv = UV;
		float n = texture(noise, uv * vec2(3.0, 2.2)).r;
		vec4 t = texture(drawing, uv);
		float on = smoothstep(drawn + 0.004, drawn - 0.020, t.g);
		float pen = exp(-pow((t.g - drawn) / 0.012, 2.0)) * step(drawn, 0.995) * step(0.002, drawn);
		float stay = smoothstep(gone * 1.4 - 0.15, gone * 1.4 + 0.02, n + 0.05);
		c = gold.rgb * t.r * on * stay * (1.0 - gone * 0.6);
		c += vec3(1.0, 0.95, 0.8) * t.r * pen * 2.2;
		c += gold.rgb * t.r * on * exp(-pow((n + 0.05 - gone * 1.4) / 0.05, 2.0)) * step(0.01, gone) * 1.6;
		vec4 low = texture(drawing, uv - vec2(0.0, gone * gone * (0.10 + 0.25 * n)));      // and the stars let go
		float tw = 0.75 + 0.25 * sin(TIME * 2.3 + uv.x * 60.0 + uv.y * 41.0);
		c += pale.rgb * low.b * smoothstep(drawn + 0.02, drawn - 0.01, low.g) * tw * (1.0 - gone) * 1.5;
	}
	ALBEDO = c * strength;
	ALPHA = 1.0;
}
