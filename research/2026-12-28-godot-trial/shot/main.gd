extends Node3D
## Godot trial shot: a match catches light, then smoke rises.
## Everything is built in code (no editor-authored scene content beyond the
## one-node bootstrap in main.tscn). Motion is a pure function of the frame
## counter (t = frame / FPS) so a Movie Maker render is deterministic.

const FPS := 24.0
const IGNITE_T := 0.8

var frame := 0

var camera: Camera3D
var flame_group: Node3D
var flame_outer: MeshInstance3D
var flame_light: OmniLight3D
var head_mat: StandardMaterial3D
var label: Label3D
var sparks: Array[MeshInstance3D] = []
var spark_vels: Array[Vector3] = []
var smoke_sprites: Array[Sprite3D] = []
var flame_tip := Vector3.ZERO


func _ready() -> void:
	_build_environment()
	_build_table()
	_build_match()
	_build_props()
	_build_smoke()
	_build_label()
	_build_camera()
	flame_tip = flame_group.global_position + Vector3(0.0, 0.22, 0.0)
	_apply_state(0.0)


func _process(_delta: float) -> void:
	frame += 1
	_apply_state(float(frame) / FPS)


# ---------------------------------------------------------------- helpers

func _ss(a: float, b: float, x: float) -> float:
	var u := clampf((x - a) / (b - a), 0.0, 1.0)
	return u * u * (3.0 - 2.0 * u)


func _mat(color: Color, roughness := 0.85, metallic := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = roughness
	m.metallic = metallic
	return m


func _flame_shader_mat(core: Color, mid: Color, tip: Color, intensity: float) -> ShaderMaterial:
	var shader := Shader.new()
	shader.code = """
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never;

uniform vec4 core_color : source_color = vec4(1.0, 0.82, 0.42, 1.0);
uniform vec4 mid_color : source_color = vec4(1.0, 0.48, 0.08, 1.0);
uniform vec4 tip_color : source_color = vec4(0.85, 0.22, 0.02, 1.0);
uniform float intensity = 1.6;

varying float h;

void vertex() {
	h = clamp(VERTEX.y / 0.30 + 0.5, 0.0, 1.0);
	float pinch = 1.0 - 0.62 * smoothstep(0.5, 1.0, h);
	VERTEX.x *= pinch;
	VERTEX.z *= pinch;
}

void fragment() {
	vec3 col = mix(core_color.rgb, mid_color.rgb, smoothstep(0.0, 0.45, h));
	col = mix(col, tip_color.rgb, smoothstep(0.45, 1.0, h));
	float ndv = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float edge = smoothstep(0.0, 0.45, ndv);
	float vert = 1.0 - smoothstep(0.55, 1.0, h);
	ALBEDO = col * intensity * edge * (0.35 + 0.65 * vert);
}
"""
	var m := ShaderMaterial.new()
	m.shader = shader
	m.set_shader_parameter("core_color", core)
	m.set_shader_parameter("mid_color", mid)
	m.set_shader_parameter("tip_color", tip)
	m.set_shader_parameter("intensity", intensity)
	return m


func _flame_mat(color: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = color
	return m


func _box(parent: Node, size: Vector3, pos: Vector3, material: Material, node_name := "Box") -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = node_name
	var mesh := BoxMesh.new()
	mesh.size = size
	mesh.material = material
	mi.mesh = mesh
	mi.position = pos
	parent.add_child(mi)
	return mi


func _sphere(parent: Node, radius: float, pos: Vector3, material: Material, scl := Vector3.ONE) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2.0
	mesh.radial_segments = 24
	mesh.rings = 16
	mesh.material = material
	mi.mesh = mesh
	mi.position = pos
	mi.scale = scl
	parent.add_child(mi)
	return mi


func _cylinder(parent: Node, radius: float, height: float, pos: Vector3, material: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = height
	mesh.radial_segments = 20
	mesh.material = material
	mi.mesh = mesh
	mi.position = pos
	parent.add_child(mi)
	return mi


# ---------------------------------------------------------------- building

func _build_environment() -> void:
	var we := WorldEnvironment.new()
	we.name = "WorldEnvironment"
	add_child(we)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.045, 0.032, 0.027)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.45, 0.36, 0.28)
	env.ambient_light_energy = 0.5
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.glow_enabled = true
	env.fog_enabled = true
	env.fog_light_color = Color(0.05, 0.038, 0.032)
	env.fog_density = 0.015
	we.environment = env

	var key := DirectionalLight3D.new()
	key.name = "KeyLight"
	key.rotation_degrees = Vector3(-42.0, -38.0, 0.0)
	key.light_color = Color(1.0, 0.9, 0.78)
	key.light_energy = 0.7
	key.shadow_enabled = true
	add_child(key)


func _build_table() -> void:
	var wood := _mat(Color(0.145, 0.095, 0.065), 0.9)
	_box(self, Vector3(16.0, 0.18, 10.0), Vector3(0.0, -0.09, 0.0), wood, "Tabletop")
	var groove := _mat(Color(0.08, 0.05, 0.035), 0.95)
	for z in [-2.4, -0.8, 0.8, 2.4]:
		_box(self, Vector3(16.0, 0.012, 0.035), Vector3(0.0, 0.004, z), groove, "Groove")
	var wall := _mat(Color(0.09, 0.065, 0.052), 0.95)
	_box(self, Vector3(16.0, 7.0, 0.18), Vector3(0.0, 3.2, -3.4), wall, "Backdrop")


func _build_match() -> void:
	var match_root := Node3D.new()
	match_root.name = "Match"
	match_root.position = Vector3(-0.62, 0.05, 0.1)
	match_root.rotation_degrees = Vector3(0.0, -16.0, 3.0)
	add_child(match_root)

	var stick_mat := _mat(Color(0.76, 0.6, 0.38), 0.8)
	var stick := _cylinder(match_root, 0.042, 1.75, Vector3.ZERO, stick_mat)
	stick.rotation_degrees = Vector3(0.0, 0.0, 90.0)
	stick.name = "Stick"

	head_mat = _mat(Color(0.16, 0.05, 0.04), 0.55)
	head_mat.emission_enabled = true
	head_mat.emission = Color(1.0, 0.35, 0.05)
	head_mat.emission_energy = 0.0
	var head := _sphere(match_root, 0.105, Vector3(0.93, 0.01, 0.0), head_mat, Vector3(1.5, 0.92, 0.92))
	head.name = "Head"

	var strip_mat := _mat(Color(0.09, 0.07, 0.06), 1.0)
	_box(match_root, Vector3(0.55, 0.015, 0.34), Vector3(0.95, -0.045, 0.0), strip_mat, "StrikeStrip")

	flame_group = Node3D.new()
	flame_group.name = "Flame"
	flame_group.position = Vector3(1.06, 0.14, 0.0)
	match_root.add_child(flame_group)

	flame_outer = _sphere(flame_group, 0.15, Vector3(0.0, 0.16, 0.0), _flame_shader_mat(Color(1.0, 0.8, 0.4), Color(1.0, 0.47, 0.07), Color(0.85, 0.22, 0.02), 1.5), Vector3(0.72, 1.55, 0.72))
	flame_outer.name = "FlameOuter"
	flame_outer.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var flame_inner := _sphere(flame_group, 0.15, Vector3(0.0, 0.09, 0.0), _flame_shader_mat(Color(1.0, 0.9, 0.6), Color(1.0, 0.62, 0.14), Color(0.95, 0.35, 0.04), 2.2), Vector3(0.4, 0.85, 0.4))
	flame_inner.name = "FlameInner"
	flame_inner.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	flame_light = OmniLight3D.new()
	flame_light.name = "FlameLight"
	flame_light.position = Vector3(1.06, 0.3, 0.0)
	flame_light.light_color = Color(1.0, 0.52, 0.16)
	flame_light.light_energy = 0.0
	flame_light.omni_range = 4.0
	flame_light.omni_attenuation = 1.2
	flame_light.shadow_enabled = false
	match_root.add_child(flame_light)

	# Sparks: ballistic points, seeded RNG so both runs agree.
	var spark_mat := _flame_mat(Color(1.0, 0.8, 0.35, 1.0))
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261228
	for i in 14:
		var vel := Vector3(rng.randf_range(0.2, 1.4), rng.randf_range(0.8, 2.0), rng.randf_range(-0.7, 0.7))
		spark_vels.append(vel)
		var sp := _sphere(match_root, 0.016, Vector3(1.0, 0.14, 0.0), spark_mat)
		sp.name = "Spark%d" % i
		sp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		sp.visible = false
		sparks.append(sp)


func _build_props() -> void:
	# Matchbox at frame right.
	var box_root := Node3D.new()
	box_root.name = "Matchbox"
	box_root.position = Vector3(1.75, 0.0, -0.7)
	box_root.rotation_degrees = Vector3(0.0, 18.0, 0.0)
	box_root.scale = Vector3.ONE * 0.8
	add_child(box_root)
	_box(box_root, Vector3(0.95, 0.26, 0.68), Vector3(0.0, 0.13, 0.0), _mat(Color(0.82, 0.74, 0.58), 0.8), "BoxBody")
	_box(box_root, Vector3(0.97, 0.05, 0.5), Vector3(0.0, 0.28, 0.0), _mat(Color(0.55, 0.12, 0.09), 0.6), "BoxLabel")
	_box(box_root, Vector3(0.97, 0.12, 0.08), Vector3(0.0, 0.1, 0.37), _mat(Color(0.12, 0.09, 0.07), 1.0), "BoxStrip")

	# Deterministic pebbles for foreground interest.
	var pebble_mat := _mat(Color(0.32, 0.3, 0.29), 0.95)
	var spots := [
		Vector3(-1.7, 0.03, 1.15), Vector3(-2.3, 0.025, 0.55), Vector3(1.1, 0.03, 1.35),
		Vector3(2.4, 0.035, -0.5), Vector3(-0.9, 0.025, -1.25), Vector3(0.4, 0.02, 1.9),
	]
	for i in spots.size():
		var p: Vector3 = spots[i]
		var s := _sphere(self, 0.09 + 0.012 * float(i % 3), p, pebble_mat, Vector3(1.25, 0.55, 1.0))
		s.name = "Pebble%d" % i
		s.rotation_degrees = Vector3(0.0, float(i * 37 % 180), 0.0)


func _smoke_texture() -> ImageTexture:
	var s := 128
	var img := Image.create(s, s, false, Image.FORMAT_RGBA8)
	for y in range(s):
		for x in range(s):
			var d := Vector2(float(x) - 63.5, float(y) - 63.5).length() / 63.5
			var a := clampf(1.0 - d, 0.0, 1.0)
			a = a * a * (3.0 - 2.0 * a)
			img.set_pixel(x, y, Color(0.75, 0.73, 0.7, a * 0.85))
	return ImageTexture.create_from_image(img)


func _build_smoke() -> void:
	var tex := _smoke_texture()
	for i in 10:
		var sp := Sprite3D.new()
		sp.name = "Smoke%d" % i
		sp.texture = tex
		sp.pixel_size = 0.006
		sp.visible = false
		sp.modulate = Color(0.72, 0.7, 0.68, 0.0)
		add_child(sp)
		smoke_sprites.append(sp)


func _build_label() -> void:
	label = Label3D.new()
	label.name = "Caption"
	label.text = "the flame catches"
	label.position = Vector3(-1.05, 0.9, 0.35)
	label.font_size = 110
	label.pixel_size = 0.0014
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.modulate = Color(1.0, 0.95, 0.88, 0.0)
	label.outline_size = 18
	label.outline_modulate = Color(0.05, 0.03, 0.02, 0.0)
	add_child(label)


func _build_camera() -> void:
	camera = Camera3D.new()
	camera.name = "Camera"
	camera.fov = 38.0
	var attrs := CameraAttributesPractical.new()
	attrs.dof_blur_far_enabled = true
	attrs.dof_blur_far_distance = 6.5
	attrs.dof_blur_far_transition = 3.0
	attrs.dof_blur_amount = 0.03
	camera.attributes = attrs
	add_child(camera)
	camera.position = Vector3(2.7, 1.55, 3.5)
	camera.current = true


# ------------------------------------------------------------------ motion

func _apply_state(t: float) -> void:
	var ignite := _ss(IGNITE_T, IGNITE_T + 0.18, t)
	var flick := 0.85 + 0.15 * sin(t * 23.0) * sin(t * 7.7 + 1.3) + 0.06 * sin(t * 41.0)

	flame_group.visible = ignite > 0.02
	flame_group.scale = Vector3.ONE * maxf(ignite * flick, 0.001)
	flame_group.rotation.z = 0.10 * sin(t * 6.3) + 0.05 * sin(t * 13.7)
	flame_group.rotation.x = 0.06 * sin(t * 5.1 + 0.7)
	flame_outer.scale.y = 1.55 * (1.0 + 0.13 * sin(t * 17.0))
	flame_light.light_energy = ignite * 2.4 * flick

	var glow := 0.0
	if t > IGNITE_T:
		glow = ignite * 1.4 * clampf(1.0 - (t - IGNITE_T) / 1.4, 0.0, 1.0)
	head_mat.emission_energy = glow

	# Sparks fly/ballistic for 0.5 s after ignition.
	var dt := t - IGNITE_T
	for i in sparks.size():
		var sp := sparks[i]
		if dt > 0.0 and dt < 0.5:
			sp.visible = true
			sp.position = Vector3(1.0, 0.14, 0.0) + spark_vels[i] * dt + Vector3(0.0, -1.1, 0.0) * dt * dt
			sp.scale = Vector3.ONE * clampf(1.0 - dt / 0.5, 0.15, 1.0)
		else:
			sp.visible = false

	# Smoke: 10 sprites on a shared rising cycle, amber near flame -> grey.
	var count := smoke_sprites.size()
	for i in count:
		var sp := smoke_sprites[i]
		if t < 1.05:
			sp.visible = false
			continue
		var ph := fmod((t - 1.05) / 2.4 + float(i) / float(count), 1.0)
		sp.visible = true
		sp.position = flame_tip + Vector3(
			sin(t * 0.7 + float(i) * 1.7) * 0.12 * ph + ph * 0.35,
			ph * 1.7,
			cos(t * 0.5 + float(i) * 2.3) * 0.10 * ph)
		sp.scale = Vector3.ONE * lerpf(0.25, 0.95, ph)
		var warm := Color(0.7, 0.52, 0.38)
		var grey := Color(0.45, 0.45, 0.45)
		sp.modulate = warm.lerp(grey, ph)
		sp.modulate.a = sin(ph * PI) * 0.34

	# Caption fades in after ignition, out before the loop point.
	var la := _ss(1.25, 1.6, t) * (1.0 - _ss(2.65, 2.95, t))
	label.modulate.a = la
	label.outline_modulate.a = 0.8 * la

	# Slow push-in, locked off otherwise.
	var u := _ss(0.0, 3.0, t)
	camera.position = Vector3(2.7, 1.55, 3.5).lerp(Vector3(1.55, 0.95, 2.25), u)
	if camera.is_inside_tree():
		camera.look_at(Vector3(0.15, 0.28, 0.0).lerp(Vector3(0.35, 0.38, 0.05), u), Vector3.UP)
