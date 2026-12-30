shader_type canvas_item;
// Mgła nad ziemią: dwie warstwy kłębów płyną obok siebie, więc wzór ciągle się zmienia.
// Barwa jest ciepła, bo chłodny ambient i tak ją ochładza: wychodzi szara mgła, a nie błękitna woda.
// Ambient ją przyciemnia, a latarnia i okna ją rozświetlają, bo to zwykły obiekt świata.

uniform sampler2D clouds : repeat_enable, filter_linear;
uniform vec3 tint : source_color = vec3(0.92, 0.88, 0.76);
uniform float density : hint_range(0.0, 1.0) = 0.5;
// Ile terenu zostaje bez mgły.
uniform float clear : hint_range(0.0, 1.0) = 0.42;
// Rozmiar kłębów w pikselach świata; szerokie i niskie, bo leżą na podłodze.
uniform vec2 size = vec2(620.0, 300.0);
uniform vec2 drift = vec2(9.0, 1.5);

varying vec2 place;

void vertex() {
	place = VERTEX;
}

void fragment() {
	// Mgła trzyma się siatki pikseli grafiki.
	vec2 at = floor(place);
	float a = texture(clouds, (at - drift * TIME) / size).r;
	float b = texture(clouds, (at + drift * vec2(0.55, -0.8) * TIME) / (size * 0.61) + 0.37).r;
	float fog = smoothstep(clear, 1.0, 0.5 * (a + b) + 0.12 * (a - b));
	COLOR = vec4(tint, fog * density);
}
