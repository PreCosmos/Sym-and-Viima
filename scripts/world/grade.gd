class_name Grade
extends CompositorEffect
## The last look at every picture before it is shown, while it still knows how bright
## things really are. Two small jobs:
##  - at night everything that no lamp shines on turns silver and blue, as it does;
##  - no single pixel may be a hundred times brighter than white (the soft focus and the
##    glow would turn it into a flare out of nowhere).

const SHADER := "#version 450
layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;
layout(rgba16f, set = 0, binding = 0) uniform image2D picture;
layout(push_constant, std430) uniform Params { vec2 size; float night; float most; } p;

void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (at.x >= int(p.size.x) || at.y >= int(p.size.y)) {
		return;
	}
	vec4 was = imageLoad(picture, at);
	vec3 c = was.rgb;
	if (any(isnan(c)) || any(isinf(c))) {
		c = vec3(0.0);
	}
	c = max(c, vec3(0.0));
	float top = max(c.r, max(c.g, c.b));
	if (top > p.most) {
		c *= p.most / top;
	}
	if (p.night > 0.001) {
		const vec3 W = vec3(0.2126, 0.7152, 0.0722);
		float lum = dot(c, W);
		float warm = smoothstep(0.05, 0.30, c.r - c.b) * smoothstep(0.06, 0.26, lum);
		float bright = smoothstep(0.45, 1.0, top);
		float take = p.night * (1.0 - max(warm, bright));
		vec3 tint = mix(vec3(0.34, 0.52, 1.35), vec3(0.74, 0.96, 1.32), smoothstep(0.0, 0.16, lum));
		vec3 moon = tint * lum / dot(tint, W);
		c = mix(c, moon, take * 0.46);
		c *= 1.0 + take * (0.62 * smoothstep(0.012, 0.16, lum) - 0.10);
	}
	imageStore(picture, at, vec4(c, was.a));
}
"

var night := 0.0
var _rd: RenderingDevice
var _shader: RID
var _pipeline: RID


func _init() -> void:
	effect_callback_type = EFFECT_CALLBACK_TYPE_POST_TRANSPARENT
	_rd = RenderingServer.get_rendering_device()
	if _rd == null:                             # no such luck on this machine: the pictures stay as they are
		return
	RenderingServer.call_on_render_thread(_build)


func _build() -> void:
	var source := RDShaderSource.new()
	source.language = RenderingDevice.SHADER_LANGUAGE_GLSL
	source.source_compute = SHADER
	var code := _rd.shader_compile_spirv_from_source(source)
	if code.compile_error_compute != "":
		push_error("Grade: " + code.compile_error_compute)
		return
	_shader = _rd.shader_create_from_spirv(code)
	if _shader.is_valid():
		_pipeline = _rd.compute_pipeline_create(_shader)


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and _shader.is_valid():
		RenderingServer.get_rendering_device().free_rid(_shader)


func _render_callback(_type: int, data: RenderData) -> void:
	if not _pipeline.is_valid():
		return
	var buffers := data.get_render_scene_buffers() as RenderSceneBuffersRD
	if buffers == null:
		return
	var size := buffers.get_internal_size()
	if size.x == 0 or size.y == 0:
		return
	var params := PackedFloat32Array([size.x, size.y, night, 12.0]).to_byte_array()
	for view in buffers.get_view_count():
		var u := RDUniform.new()
		u.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
		u.binding = 0
		u.add_id(buffers.get_color_layer(view))
		var set_ := UniformSetCacheRD.get_cache(_shader, 0, [u])
		var list := _rd.compute_list_begin()
		_rd.compute_list_bind_compute_pipeline(list, _pipeline)
		_rd.compute_list_bind_uniform_set(list, set_, 0)
		_rd.compute_list_set_push_constant(list, params, params.size())
		_rd.compute_list_dispatch(list, ceili(size.x / 8.0), ceili(size.y / 8.0), 1)
		_rd.compute_list_end()
