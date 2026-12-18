// Together look in Godot: per-face (flat) shading from the painted vertex colours,
// soft paint unevenness, and see-through near the camera and around your villager.
shader_type spatial;
render_mode cull_disabled;

global uniform vec3 player_pos;
uniform bool see_through = false;
uniform float roughness_v = 0.88;

varying vec3 wpos;

float hash(vec3 p) { return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453); }
float vnoise(vec3 p) {
	vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	float a = mix(mix(hash(i), hash(i + vec3(1,0,0)), f.x), mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), f.x), f.y);
	float b = mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), f.x), mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), f.x), f.y);
	return mix(a, b, f.z);
}

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	if (see_through) {
		vec3 cam = (INV_VIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
		vec3 tgt = player_pos + vec3(0.0, 1.0, 0.0);
		vec3 ab = tgt - cam;
		float t = clamp(dot(wpos - cam, ab) / dot(ab, ab), 0.0, 1.0);
		float d = length(wpos - (cam + ab * t));
		float keep = smoothstep(1.4, 3.2, d) + step(0.97, t) * step(1.6, d);
		keep = max(keep, smoothstep(2.2, 3.2, length(wpos - cam)) * step(t, 0.0001));
		float n = hash(vec3(floor(FRAGCOORD.xy), 0.0));
		if (keep < n) discard;
	}
	vec3 nrm = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	if (dot(nrm, VIEW) < 0.0) nrm = -nrm;          // always the side you see
	NORMAL = nrm;
	float paint = 0.92 + 0.16 * vnoise(wpos * 0.9);
	ALBEDO = COLOR.rgb * paint;
	ROUGHNESS = roughness_v;
	METALLIC = 0.0;
}
