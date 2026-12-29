class_name Grade
extends CompositorEffect
## The last look at every picture before it is shown, while it still knows how bright
## things really are, and how far away:
##  - what is far is painted with a broader brush; what is near stays crisp, faces above all;
##  - behind every outline a little violet shade gathers, so that things come forward;
##  - the side of a silhouette that looks at the sun catches a thin line of its light;
##  - shadows lean towards violet and lights towards honey, and what is very bright rolls
##    over softly instead of hitting the ceiling;
##  - the paper has a tooth to it, and the picture darkens towards its corners;
##  - at night everything that no lamp shines on turns silver and blue, as it does;
##  - no single pixel may be a hundred times brighter than white (the soft focus and the
##    glow would turn it into a flare out of nowhere).

const COPY := "#version 450
layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;
layout(rgba16f, set = 0, binding = 0) uniform restrict readonly image2D picture;
layout(rgba16f, set = 0, binding = 1) uniform restrict writeonly image2D sketch;
layout(push_constant, std430) uniform Params { vec2 size; float most; float pad; } p;

void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (at.x >= int(p.size.x) || at.y >= int(p.size.y)) {
		return;
	}
	vec4 c = imageLoad(picture, at);
	if (any(isnan(c.rgb)) || any(isinf(c.rgb))) {
		c.rgb = vec3(0.0);
	}
	c.rgb = max(c.rgb, vec3(0.0));
	float top = max(c.r, max(c.g, c.b));
	if (top > p.most) {
		c.rgb *= p.most / top;
	}
	imageStore(sketch, at, c);
}
"

const SHADER := "#version 450
layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;
layout(rgba16f, set = 0, binding = 0) uniform restrict writeonly image2D picture;
layout(set = 0, binding = 1) uniform sampler2D sketch;
layout(set = 0, binding = 2) uniform sampler2D depths;
layout(push_constant, std430) uniform Params {
	vec2 size; float night; float paint;
	vec2 sun; float rim; float brush;
	float near; float far; float lens; float outside;
} p;

const vec3 W = vec3(0.2126, 0.7152, 0.0722);

float hash(vec2 q) {
	vec3 k = fract(vec3(q.xyx) * 0.1031);
	k += dot(k, k.yzx + 33.33);
	return fract((k.x + k.y) * k.z);
}

float grain(vec2 q) {
	vec2 i = floor(q), f = fract(q);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

ivec2 inside(ivec2 q) {
	return clamp(q, ivec2(0), ivec2(p.size) - 1);
}

// metres in front of the lens; the sky is a kilometre away
float away(ivec2 q) {
	float d = texelFetch(depths, inside(q), 0).r;
	return d <= 0.0 ? 1000.0 : p.near * p.far / (p.near + d * (p.far - p.near));
}

vec3 soft(vec2 q) {
	vec3 c = textureLod(sketch, (clamp(q, vec2(0.0), p.size - 1.0) + 0.5) / p.size, 0.0).rgb;
	return c / (1.0 + max(c.r, max(c.g, c.b)));
}

// Four corners around the point. Bilinear taps move continuously with the
// brush radius and keep the cost fixed at 36 samples even at high resolutions.
vec3 brushed(ivec2 at, vec3 was, float r, float keep) {
	vec3 best = vec3(0.0);
	float all = 0.0;
	for (int k = 0; k < 4; k++) {
		vec2 way = vec2((k & 1) * 2 - 1, (k & 2) - 1);
		vec3 sum = vec3(0.0), sq = vec3(0.0);
		float many = 0.0;
		for (int y = 0; y < 3; y++) {
			for (int x = 0; x < 3; x++) {
				vec2 offset = (vec2(x, y) + 0.28) / 3.0;
				float w = 1.0 - 0.68 * dot(offset, offset);
				vec3 c = soft(vec2(at) + offset * r * way);
				sum += c * w;
				sq += c * c * w;
				many += w;
			}
		}
		sum /= many;
		float rough = dot(abs(sq / many - sum * sum), vec3(1.0));
		float w = 1.0 / (0.00002 + rough * rough * 60.0);
		best += sum * w;
		all += w;
	}
	best /= all;
	best = best / max(1.0 - max(best.r, max(best.g, best.b)), 0.02);
	return mix(was, best, keep * 0.90);
}

// Inverse depth changes linearly along a plane. Take the smaller derivative
// on each axis so a discontinuity at a boot's edge won't tilt the floor.
float slope(ivec2 at, float z, ivec2 axis) {
	float a = z / away(at + axis) - 1.0;
	float b = 1.0 - z / away(at - axis);
	return abs(a) < abs(b) ? a : b;
}

float contact(ivec2 at, float z, vec2 plane, ivec2 offset) {
	float other = away(at + offset);
	float height = z * (z / other - 1.0 - dot(plane, vec2(offset)));
	float spread = length(vec2(offset)) * z / p.lens;
	float shade = smoothstep(0.008 + spread * 0.1, 0.028 + spread * 0.55, height);
	return shade * (1.0 - smoothstep(0.18, 1.20, abs(other - z)));
}

void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (at.x >= int(p.size.x) || at.y >= int(p.size.y)) {
		return;
	}
	vec4 was = texelFetch(sketch, at, 0);
	vec3 c = was.rgb;
	float unit = p.size.y / 1080.0;
	float z = away(at);
	if (p.brush > 0.0) {
		float r = p.brush * unit * smoothstep(6.0, 30.0, z) * (z > 900.0 ? 0.6 : 1.0);
		if (r > 0.6) {
			c = brushed(at, c, min(r, 6.0), smoothstep(0.6, 1.6, r));
		}
	}
	if (p.paint > 0.0) {
		// shade behind whatever stands in front
		if (z < 80.0) {
			float wide = clamp(p.lens * 0.24 / z, 5.0 * unit, 32.0 * unit);
			vec2 plane = vec2(slope(at, z, ivec2(1, 0)), slope(at, z, ivec2(0, 1)));
			float shade = 0.0;
			// Two staggered rings: the tight contact and its softer penumbra.
			for (int i = 0; i < 6; i++) {
				float a = float(i) * 0.523599;
				float r = wide * (i % 2 == 0 ? 0.27 : 0.84);
				ivec2 v = ivec2(round(vec2(cos(a), sin(a)) * r));
				shade += contact(at, z, plane, v) + contact(at, z, plane, -v);
			}
			shade = min(1.0, shade * 0.14) * p.outside * (1.0 - smoothstep(28.0, 80.0, z));
			c *= mix(vec3(1.0), mix(vec3(0.54, 0.43, 0.62), vec3(0.55, 0.55, 0.72), p.night), shade * p.paint);
		}
		// the thin line of light
		if (p.rim > 0.0 && z < 45.0) {
			float px = clamp(p.lens * 0.0125 / z, 1.0, 5.0 * unit);
			float gap = away(at + ivec2(round(p.sun * px))) - z;
			float gap2 = away(at + ivec2(round(p.sun * px * 0.5))) - z;
			float line = smoothstep(0.5 + z * 0.02, 1.1 + z * 0.05, gap) * 0.65 + smoothstep(0.5 + z * 0.02, 1.1 + z * 0.05, gap2) * 0.35;
			float lum = dot(c, W);
			line *= p.rim * (1.0 - smoothstep(22.0, 45.0, z)) * smoothstep(0.015, 0.12, lum) * (1.0 - smoothstep(0.65, 1.1, lum));
			vec3 behind = soft(vec2(at) + p.sun * (px + 1.0));
			vec3 wrap = vec3(0.09, 0.065, 0.035) + behind * vec3(0.55, 0.48, 0.40);
			c = mix(c, c * vec3(1.65, 1.48, 1.22) + wrap, line * p.paint);
		}
	}
	float top = max(c.r, max(c.g, c.b));
	if (p.night > 0.001) {
		float lum = dot(c, W);
		float warm = smoothstep(0.05, 0.30, c.r - c.b) * smoothstep(0.06, 0.26, lum);
		float bright = smoothstep(0.45, 1.0, top);
		float take = p.night * (1.0 - max(warm, bright));
		vec3 tint = mix(vec3(0.34, 0.52, 1.35), vec3(0.74, 0.96, 1.32), smoothstep(0.0, 0.16, lum));
		vec3 moon = tint * lum / dot(tint, W);
		c = mix(c, moon, take * 0.46);
		c *= 1.0 + take * (0.62 * smoothstep(0.012, 0.16, lum) - 0.10);
	}
	if (p.paint > 0.0) {
		float lum = dot(c, W);
		float day = 1.0 - p.night;
		float dark = 1.0 - smoothstep(0.0, 0.26, lum);
		float light = smoothstep(0.22, 0.80, lum);
		vec3 tone = mix(vec3(1.0), vec3(0.89, 0.93, 1.20), dark * day);
		tone = mix(tone, vec3(1.040, 1.015, 0.968), light * mix(1.0, 0.25, p.night));
		vec3 g = c * tone;
		g = mix(vec3(dot(g, W)), g, 1.0 + 0.10 * day);                         // a little more colour in it
		g = max(g, vec3(0.0));
		g *= mix(1.0, 0.90 + 0.22 * smoothstep(0.03, 0.55, lum), day);        // and a little more between dark and light
		// Compress by the strongest channel, keeping a sunlit face or cloud
		// the same hue. The brightest lamps can still bloom.
		float peak = max(g.r, max(g.g, g.b));
		float over = max(peak - 0.68, 0.0);
		g *= (0.68 + over / (1.0 + over * 1.12)) / (0.68 + over);
		vec2 uv = (vec2(at) + 0.5) / p.size;
		float ratio = p.size.x / p.size.y;
		float corner = smoothstep(0.55, 1.15, length((uv - 0.5) * vec2(min(ratio, 1.9), 1.0)));
		g *= mix(vec3(1.0), vec3(0.74, 0.70, 0.84), corner);
		// paper: long soft fibres and a fine tooth, the same size whatever the screen
		vec2 q = uv * vec2(ratio, 1.0) * 900.0;
		float tooth = grain(q * 0.62) * 0.55 + grain(vec2(q.x * 0.20 + q.y * 0.07, q.y * 0.95)) * 0.45 - 0.5;
		g *= 1.0 + tooth * 0.060 * (1.0 - 0.5 * light);
		c = mix(c, g, p.paint);
	}
	imageStore(picture, at, vec4(c, was.a));
}
"

var night := 0.0
var paint := 1.0                    ## how much of a painting it is: 0 = clean
var brush := 5.0                    ## how broad the brush is for what is far away, in pixels at 1080p
var sun := Vector3.UP               ## where the light comes from
var sunny := 0.0                    ## and how much of it there is
var outside := 1.0                  ## shade behind outlines
var _rd: RenderingDevice
var _shaders: Array[RID] = []
var _pipelines: Array[RID] = []
var _sampler: RID
var _linear: RID


func _init() -> void:
	effect_callback_type = EFFECT_CALLBACK_TYPE_POST_TRANSPARENT
	access_resolved_color = true
	access_resolved_depth = true
	_rd = RenderingServer.get_rendering_device()
	if _rd == null:                             # no such luck on this machine: the pictures stay as they are
		return
	RenderingServer.call_on_render_thread(_build)


func _build() -> void:
	for text: String in [COPY, SHADER]:
		var source := RDShaderSource.new()
		source.language = RenderingDevice.SHADER_LANGUAGE_GLSL
		source.source_compute = text
		var code := _rd.shader_compile_spirv_from_source(source)
		if code.compile_error_compute != "":
			push_error("Grade: " + code.compile_error_compute)
			return
		_shaders.append(_rd.shader_create_from_spirv(code))
		_pipelines.append(_rd.compute_pipeline_create(_shaders[-1]))
	var sampling := RDSamplerState.new()
	_sampler = _rd.sampler_create(sampling)
	sampling.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	sampling.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	_linear = _rd.sampler_create(sampling)


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:
		for s in _shaders + [_sampler, _linear]:
			if s.is_valid():
				RenderingServer.get_rendering_device().free_rid(s)


static func _uniform(binding: int, type: RenderingDevice.UniformType, ids: Array[RID]) -> RDUniform:
	var u := RDUniform.new()
	u.uniform_type = type
	u.binding = binding
	for id in ids:
		u.add_id(id)
	return u


func _run(step: int, set_: RID, params: PackedFloat32Array, size: Vector2i) -> void:
	var bytes := params.to_byte_array()
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipelines[step])
	_rd.compute_list_bind_uniform_set(list, set_, 0)
	_rd.compute_list_set_push_constant(list, bytes, bytes.size())
	_rd.compute_list_dispatch(list, ceili(size.x / 8.0), ceili(size.y / 8.0), 1)
	_rd.compute_list_end()


func _render_callback(_type: int, data: RenderData) -> void:
	if _pipelines.size() < 2:
		return
	var buffers := data.get_render_scene_buffers() as RenderSceneBuffersRD
	var scene := data.get_render_scene_data()
	if buffers == null or scene == null:
		return
	var size := buffers.get_internal_size()
	if size.x == 0 or size.y == 0:
		return
	if not buffers.has_texture(&"grade", &"sketch"):
		buffers.create_texture(&"grade", &"sketch", RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT,
				RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT, RenderingDevice.TEXTURE_SAMPLES_1, size, buffers.get_view_count(), 1, true, false)
	var lens := scene.get_cam_projection()
	# Which way the sun is on the picture. Right behind the camera it is nowhere, and there is no line.
	var to := scene.get_cam_transform().basis.orthonormalized().inverse() * sun
	var flat := Vector2(to.x, -to.y)
	var rim := sunny * smoothstep(0.08, 0.38, flat.length()) * lerpf(1.0, 0.50, smoothstep(-0.15, 0.80, to.z))
	flat = flat.normalized() if flat.length() > 0.001 else Vector2.UP
	for view in buffers.get_view_count():
		var picture := buffers.get_color_layer(view)
		var sketch := buffers.get_texture_slice(&"grade", &"sketch", view, 0, 1, 1)
		var depth := buffers.get_depth_layer(view)
		_run(0, UniformSetCacheRD.get_cache(_shaders[0], 0, [_uniform(0, RenderingDevice.UNIFORM_TYPE_IMAGE, [picture]), _uniform(1, RenderingDevice.UNIFORM_TYPE_IMAGE, [sketch])]),
				PackedFloat32Array([size.x, size.y, 12.0, 0.0]), size)
		_run(1, UniformSetCacheRD.get_cache(_shaders[1], 0, [_uniform(0, RenderingDevice.UNIFORM_TYPE_IMAGE, [picture]),
				_uniform(1, RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE, [_linear, sketch]), _uniform(2, RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE, [_sampler, depth])]),
				PackedFloat32Array([size.x, size.y, night, paint, flat.x, flat.y, rim, brush * paint, lens.get_z_near(), lens.get_z_far(), absf(lens.y.y) * size.y * 0.5, outside]), size)
