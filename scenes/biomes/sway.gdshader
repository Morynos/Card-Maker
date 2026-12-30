shader_type canvas_item;
// Kołysanie korony na wietrze: rzędy pikseli przesuwają się tym mocniej, im wyżej leżą,
// więc podstawa stoi w miejscu. Każdy obiekt ma inną fazę z własnej pozycji.

// Wysokość obiektu i część (0..1) od dołu, która się nie rusza, np. pień.
uniform float height = 120.0;
uniform float still : hint_range(0.0, 1.0) = 0.3;
// Wychylenie czubka i drobne drżenie liści w pikselach grafiki.
uniform float bend = 1.6;
uniform float rustle = 0.5;
uniform float speed = 0.9;

varying vec4 tint;
varying float level;
varying flat float phase;

void vertex() {
	tint = COLOR;
	level = -VERTEX.y;
	vec2 place = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xy;
	// Fala idzie przez las z lewej strony, a drobna różnica zostaje między sąsiadami.
	phase = place.x * 0.011 + place.y * 0.017 + fract(place.x * 0.37 + place.y * 0.73) * 1.5;
}

void fragment() {
	float up = clamp((level / height - still) / (1.0 - still), 0.0, 1.0);
	float time = TIME * speed;
	float gust = sin(time - phase) + 0.45 * sin(time * 2.3 - phase * 1.7);
	float leaves = sin(time * 4.1 + level * 0.21 - phase * 3.0);
	float shift = gust * bend * up * up + leaves * rustle * min(up * 2.0, 1.0);
	COLOR = texture(TEXTURE, UV + vec2(shift * TEXTURE_PIXEL_SIZE.x, 0.0)) * tint;
}
