shader_type canvas_item;
// Zalewa model kolorem trafienia albo uroku, zachowując jego kształt, a zamrożony
// przebarwia na lód: jasność piksela wybiera odcień od granatu do bieli. Widmo blednie tak samo.

uniform vec4 flash_color : source_color = vec4(1.0);
uniform float amount : hint_range(0.0, 1.0) = 0.0;
uniform float ice : hint_range(0.0, 1.0) = 0.0;
uniform float spectral : hint_range(0.0, 1.0) = 0.0;

const vec3 ICE_DARK = vec3(0.04, 0.22, 0.52);
const vec3 ICE_MIDDLE = vec3(0.34, 0.76, 1.0);
const vec3 ICE_LIGHT = vec3(0.92, 0.99, 1.0);
const vec3 SPECTRAL_DARK = vec3(0.16, 0.10, 0.36);
const vec3 SPECTRAL_LIGHT = vec3(0.86, 0.84, 1.0);

void fragment() {
	float light = dot(COLOR.rgb, vec3(0.3, 0.59, 0.11));
	vec3 frost = light < 0.4
		? mix(ICE_DARK, ICE_MIDDLE, light / 0.4)
		: mix(ICE_MIDDLE, ICE_LIGHT, (light - 0.4) / 0.6);
	COLOR.rgb = mix(COLOR.rgb, mix(SPECTRAL_DARK, SPECTRAL_LIGHT, smoothstep(0.0, 0.8, light)), spectral);
	COLOR.a *= 1.0 - 0.3 * spectral;
	COLOR.rgb = mix(COLOR.rgb, frost, ice);
	COLOR.rgb = mix(COLOR.rgb, flash_color.rgb, amount);
}
