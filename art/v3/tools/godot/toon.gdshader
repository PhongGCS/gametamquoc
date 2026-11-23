shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque;
uniform sampler2D tex : source_color, filter_linear_mipmap;
uniform vec3 light_dir = vec3(-0.45, 0.65, 0.62); // view space: trái-trên-trước
uniform float shadow = 0.70;
uniform float sat = 1.30;
uniform float contrast = 1.18;
uniform float spec = 0.14;
uniform float bright = 0.92;
uniform vec3 black_lift = vec3(0.15, 0.15, 0.19); // tóc / đồ đen tuyền → xám lam đậm, còn thấy khối
void fragment() {
	vec4 c = texture(tex, UV);
	vec3 n = normalize(NORMAL);
	vec3 l = normalize(light_dir);
	float d = dot(n, l);
	float band = mix(shadow, 1.0, smoothstep(0.0, 0.10, d));
	vec3 col = c.rgb;
	col = (col - 0.5) * contrast + 0.5;
	float lum = dot(col, vec3(0.299, 0.587, 0.114));
	col = mix(vec3(lum), col, sat);
	float l2 = dot(col, vec3(0.299, 0.587, 0.114));
	col += (1.0 - smoothstep(0.0, 0.2, l2)) * black_lift;
	col *= band * bright;
	// vệt sáng kim loại kiểu cel: chỉ ở vùng xám ít bão hoà (mũ / giáp)
	float chroma = max(max(c.r, c.g), c.b) - min(min(c.r, c.g), c.b);
	vec3 h = normalize(l + vec3(0.0, 0.0, 1.0));
	float sp = step(0.965, dot(n, h)) * (1.0 - smoothstep(0.08, 0.2, chroma));
	col += spec * sp;
	ALBEDO = clamp(col, 0.0, 1.0);
}
