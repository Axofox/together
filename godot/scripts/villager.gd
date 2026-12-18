extends CharacterBody3D
## Your villager: a capsule that really collides (walls, trees, water, railings),
## walks along the navigation mesh, steps up small ledges and follows the hills.

const SPEED := 3.4
const STEP := 0.5          # highest ledge you can step onto (door sills, bridge ends)
const GRAVITY := 20.0

var agent: NavigationAgent3D
var model: Node3D
var parts := {}
var phase := 0.0
var move := 0.0
var lean := 0.0
var yaw := 0.0
var stuck_t := 0.0

func _ready() -> void:
	var cap := CapsuleShape3D.new()
	cap.radius = 0.3
	cap.height = 1.6
	var cs := CollisionShape3D.new()
	cs.shape = cap
	cs.position.y = 0.8
	add_child(cs)
	collision_layer = 4
	collision_mask = 1 | 2
	floor_max_angle = deg_to_rad(42)
	floor_snap_length = 0.6
	safe_margin = 0.02
	model = load("res://models/villager_1.glb").instantiate()
	add_child(model)
	var flat := ShaderMaterial.new()
	flat.shader = load("res://shaders/flat.gdshader")
	for c in model.find_children("*", "MeshInstance3D", true, false):
		c.material_override = flat
	for n in ["body", "head", "arm_L", "arm_R", "leg_L", "leg_R"]:
		var p := model.find_child(n, true, false)
		if p:
			parts[n] = {"node": p, "y": p.position.y}
	agent = NavigationAgent3D.new()
	agent.path_desired_distance = 0.5
	agent.target_desired_distance = 0.4
	agent.radius = 0.35
	agent.height = 1.6
	add_child(agent)
	# a soft contact shadow so feet always read as on the ground
	var blob := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(0.9, 0.9)
	q.orientation = PlaneMesh.FACE_Y
	blob.mesh = q
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_texture = _blob_tex()
	m.albedo_color = Color(0.12, 0.1, 0.1, 0.45)
	m.render_priority = 1
	blob.material_override = m
	blob.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	blob.position.y = 0.04
	add_child(blob)

func _blob_tex() -> Texture2D:
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1))
	g.set_color(1, Color(1, 1, 1, 0))
	var t := GradientTexture2D.new()
	t.gradient = g
	t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5)
	t.fill_to = Vector2(1.0, 0.5)
	return t

func walk_to(p: Vector3) -> void:
	agent.target_position = p
	stuck_t = 0.0

func walking() -> bool:
	return not agent.is_navigation_finished()

func _physics_process(dt: float) -> void:
	var dir := Vector3.ZERO
	if not agent.is_navigation_finished():
		var nxt := agent.get_next_path_position()
		dir = nxt - global_position
		dir.y = 0
		if dir.length() > 0.05:
			dir = dir.normalized()
		else:
			dir = Vector3.ZERO
	# hills: slower uphill, a bit faster downhill
	var grade := 0.0
	if dir != Vector3.ZERO and is_on_floor():
		var n := get_floor_normal()
		grade = -n.dot(dir) / max(n.y, 0.2)
	var hill: float = clamp(1.0 - grade * 0.9, 0.55, 1.18)
	velocity.x = dir.x * SPEED * hill
	velocity.z = dir.z * SPEED * hill
	velocity.y = 0.0 if is_on_floor() else velocity.y - GRAVITY * dt
	var before := global_position
	move_and_slide()
	# step up small ledges (a door sill, the end of the bridge), like stairs
	if dir != Vector3.ZERO and is_on_wall():
		_try_step(dir * SPEED * dt * 1.5)
	# give up if you are pushing into something you can't pass
	var moved := Vector2(global_position.x - before.x, global_position.z - before.z).length()
	if dir != Vector3.ZERO and moved < SPEED * dt * 0.15:
		stuck_t += dt
		if stuck_t > 0.8:
			agent.target_position = global_position
	else:
		stuck_t = 0.0
	_animate(dt, dir, grade)

func _try_step(motion: Vector3) -> void:
	var t := global_transform
	if test_move(t, Vector3.UP * STEP):
		return
	var up := t.translated(Vector3.UP * STEP)
	if test_move(up, motion):
		return
	# find the ledge height and stand on it
	var res := KinematicCollision3D.new()
	var moved := up.translated(motion)
	if test_move(moved, Vector3.DOWN * STEP, res):
		global_position = moved.origin + res.get_travel()
	else:
		return

func _animate(dt: float, dir: Vector3, grade: float) -> void:
	var moving := dir != Vector3.ZERO
	move = lerp(move, 1.0 if moving else 0.0, min(1.0, dt * 8.0))
	phase += dt * (SPEED * 3.1 if moving else 1.6)
	if moving:
		var want := atan2(dir.x, dir.z)
		yaw = lerp_angle(yaw, want, min(1.0, dt * 10.0))
		model.rotation.y = yaw
	lean = lerp(lean, clamp(grade * 0.4, -0.14, 0.22) * move, min(1.0, dt * 6.0))
	var s := sin(phase)
	if parts.has("leg_L"): parts["leg_L"].node.rotation.x = s * 0.7 * move
	if parts.has("leg_R"): parts["leg_R"].node.rotation.x = -s * 0.7 * move
	if parts.has("arm_L"): parts["arm_L"].node.rotation.x = -s * 0.6 * move
	if parts.has("arm_R"): parts["arm_R"].node.rotation.x = s * 0.6 * move
	if parts.has("body"):
		parts["body"].node.rotation.x = lean
		parts["body"].node.position.y = parts["body"].y + abs(cos(phase)) * 0.05 * move + sin(phase * 0.5) * 0.01 * (1.0 - move)
