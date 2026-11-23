shader_type spatial;
render_mode unshaded, cull_front, depth_draw_opaque;
uniform float width = 0.02;
uniform vec4 color : source_color = vec4(0.165, 0.102, 0.071, 1.0);
void vertex() {
	VERTEX += normalize(NORMAL) * width;
}
void fragment() {
	ALBEDO = color.rgb;
}
