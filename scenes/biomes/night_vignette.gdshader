shader_type canvas_item;
render_mode unshaded, blend_premul_alpha;
// Ciemność napierająca z brzegów ekranu. Brzeg faluje jak kłęby dymu, a przy świetle latarni
// i chaty ustępuje; chata dokłada do niego ciepłą poświatę.

uniform sampler2D smoke : repeat_enable, filter_linear;
uniform vec3 darkness : source_color = vec3(0.012, 0.016, 0.035);
uniform vec3 warmth : source_color = vec3(1.0, 0.56, 0.22);
uniform float strength : hint_range(0.0, 1.0) = 0.88;
// Odległość od środka ekranu (1 to brzeg), od której i do której ciemność narasta.
uniform float inner = 0.5;
uniform float outer = 1.22;
uniform float wobble = 0.34;
uniform float haven_glow : hint_range(0.0, 1.0) = 0.16;
// Wszystko w pikselach widoku; ustawia ForestDread.
uniform vec2 view_size = vec2(1280.0, 720.0);
uniform vec2 lantern = vec2(640.0, 360.0);
uniform vec2 haven = vec2(-9999.0);

float falloff(vec2 from, vec2 size) {
	vec2 d = from / size;
	return exp(-dot(d, d));
}

void fragment() {
	vec2 pixel = UV * view_size;
	vec2 p = UV * 2.0 - 1.0;
	// Dwie warstwy dymu płyną w różne strony, a całość powoli się zaciska i odpuszcza.
	vec2 at = pixel / 900.0;
	float clouds = texture(smoke, at + vec2(TIME * 0.011, TIME * 0.007)).r;
	clouds = 0.5 * (clouds + texture(smoke, at * 1.7 - vec2(TIME * 0.016, -TIME * 0.005)).r) - 0.5;
	float squeeze = 0.035 * sin(TIME * 0.55) + 0.02 * sin(TIME * 1.27);
	float edge = smoothstep(inner, outer, length(p) + wobble * clouds + squeeze);

	float near_lantern = falloff(pixel - lantern, vec2(300.0, 220.0));
	float near_haven = falloff(pixel - haven, vec2(420.0, 300.0));
	float alpha = edge * strength * (1.0 - 0.75 * near_lantern) * (1.0 - 0.7 * near_haven);
	vec3 glow = warmth * near_haven * haven_glow * (1.0 + 0.06 * sin(TIME * 2.1));
	// Drobne ziarno, żeby ciemne przejścia nie układały się w pasy.
	float grain = (fract(sin(dot(floor(pixel), vec2(12.9898, 78.233))) * 43758.5453) - 0.5) / 128.0;
	COLOR = vec4(darkness * alpha + glow, clamp(alpha + grain, 0.0, 1.0));
}
