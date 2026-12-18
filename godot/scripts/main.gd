extends Node3D
## Together (Godot test). Builds the island exported from the web version
## (godot/island/, made by godot/tools/export_island.js) with real collisions:
## - ground, bridge, platform, props: their real shapes (trimesh)
## - buildings: walls from the model's data, door gap left open, a floor
## - trees and rocks: trunks (cylinders)
## - water: invisible walls along the sea and the streams (not under the bridge)
## Tap or click to walk. Drag to turn, scroll or pinch to zoom.

const ISL := "res://island/"
const LAYER_WORLD := 1     # things you can click on
const LAYER_BLOCK := 2     # invisible walls (water, fences): block you, not clicks

var data: Dictionary
var player: CharacterBody3D
var cam: Camera3D
var region: NavigationRegion3D
var buildings := []
var static_root: Node3D
var cam_yaw := 0.6
var cam_pitch := 0.62
var cam_dist := 13.0
var marker: MeshInstance3D
var touches := {}
var drag_moved := 0.0
var pinch_d := 0.0
var demo := ""
var free_cam := false

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--demo="):
			demo = a.substr(7)
	if OS.has_feature("web"):
		var q = JavaScriptBridge.eval("location.search", true)
		if q is String and q.find("demo=") >= 0:
			demo = q.split("demo=")[1].split("&")[0]
	_environment()
	data = JSON.parse_string(FileAccess.get_file_as_string(ISL + "island.json"))
	static_root = Node3D.new()
	static_root.name = "Static"
	add_child(static_root)
	_world()
	_instances()
	_buildings()
	_blockers()
	_navigation()
	_player()
	_hud()
	if demo != "":
		_run_demo.call_deferred()

# ---------------------------------------------------------------- look
func _environment() -> void:
	var env := Environment.new()
	var sky := Sky.new()
	var sm := ProceduralSkyMaterial.new()
	sm.sky_top_color = Color("8ea7cc")
	sm.sky_horizon_color = Color("f6cfae")
	sm.ground_horizon_color = Color("f6cfae")
	sm.ground_bottom_color = Color("d2b8d0")
	sm.sun_angle_max = 20
	sky.sky_material = sm
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.75
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 1.1
	env.fog_enabled = true
	env.fog_light_color = Color("f6cfae")
	env.fog_density = 0.0015
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.light_color = Color("ffc48a")
	sun.light_energy = 1.05
	sun.rotation_degrees = Vector3(-32, 150, 0)
	sun.shadow_enabled = true
	sun.shadow_bias = 0.03
	sun.shadow_normal_bias = 0.6
	sun.directional_shadow_max_distance = 70
	add_child(sun)
	var fill := DirectionalLight3D.new()
	fill.light_color = Color("8f92f0")
	fill.light_energy = 0.3
	fill.rotation_degrees = Vector3(-50, -30, 0)
	add_child(fill)

var FLAT := preload("res://shaders/flat.gdshader")
var mat_solid: ShaderMaterial
var mat_see: ShaderMaterial

func _mats() -> void:
	mat_solid = ShaderMaterial.new()
	mat_solid.shader = FLAT
	mat_see = ShaderMaterial.new()
	mat_see.shader = FLAT
	mat_see.set_shader_parameter("see_through", true)

func _fix_materials(n: Node, see := false) -> void:
	# the colours live in the vertices: one shared flat-shaded material
	if not mat_solid:
		_mats()
	for c in n.find_children("*", "MeshInstance3D", true, false):
		var mi := c as MeshInstance3D
		if String(mi.name).to_lower().begins_with("sea"):
			continue
		mi.material_override = mat_see if see else mat_solid

# ---------------------------------------------------------------- the island
func _world() -> void:
	var w: Node3D = load(ISL + "world.glb").instantiate()
	add_child(w)
	_fix_materials(w)
	for c in w.find_children("*", "MeshInstance3D", true, false):
		var mi := c as MeshInstance3D
		var nm := String(mi.name).to_lower()
		if not (nm.begins_with("terrain") or nm.begins_with("ribbon") or nm.begins_with("sea") or nm.begins_with("mesh")):
			mi.material_override = mat_see
		if nm.begins_with("sea"):
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			continue
		if nm.begins_with("ribbon"):
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			continue
		_trimesh(mi)

func _trimesh(mi: MeshInstance3D) -> void:
	var body := StaticBody3D.new()
	body.collision_layer = LAYER_WORLD
	var cs := CollisionShape3D.new()
	cs.shape = mi.mesh.create_trimesh_shape()
	body.add_child(cs)
	static_root.add_child(body)
	body.global_transform = mi.global_transform

func _xf(e: Array) -> Transform3D:
	# three.js matrices are column-major
	return Transform3D(Basis(Vector3(e[0], e[1], e[2]), Vector3(e[4], e[5], e[6]), Vector3(e[8], e[9], e[10])), Vector3(e[12], e[13], e[14]))

func _instances() -> void:
	# trees, rocks, flowers: one MultiMesh per kind
	for k in data.kinds.size():
		var kd: Dictionary = data.kinds[k]
		var src: Node = load(ISL + "kind_%d.glb" % k).instantiate()
		var found := src.find_children("*", "MeshInstance3D", true, false)
		if found.is_empty():
			continue
		var smi := found[0] as MeshInstance3D
		var xf: Array = kd.xf
		var n := xf.size() / 16
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = smi.mesh
		mm.instance_count = n
		for i in n:
			mm.set_instance_transform(i, _xf(xf.slice(i * 16, i * 16 + 16)))
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = mm
		mmi.material_override = mat_see
		add_child(mmi)
		src.free()
	for o in data.obstacles:
		var r: float = o[2]
		var tag: String = o[3]
		if tag.begins_with("tree"):
			r = 0.45          # the trunk, not the crown
		else:
			r *= 0.8
		_cylinder(Vector3(o[0], float(o[4]) if o.size() > 4 else 0.0, o[1]), r, LAYER_WORLD)

func _cylinder(p: Vector3, r: float, layer: int) -> void:
	var body := StaticBody3D.new()
	body.collision_layer = layer
	var cs := CollisionShape3D.new()
	var sh := CylinderShape3D.new()
	sh.radius = r
	sh.height = 8
	cs.shape = sh
	body.add_child(cs)
	static_root.add_child(body)
	body.position = p + Vector3(0, 2, 0)

func _box(center: Vector3, size: Vector3, yaw: float, layer: int, parent: Node3D = null) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.collision_layer = layer
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	sh.size = size
	cs.shape = sh
	body.add_child(cs)
	(parent if parent else static_root).add_child(body)
	body.position = center
	body.rotation.y = yaw
	return body

func _buildings() -> void:
	for b in data.buildings:
		var node: Node3D = load("res://models/%s.glb" % b.name).instantiate()
		add_child(node)
		node.global_transform = _xf(b.m)
		_fix_materials(node, true)
		var ex := _extras(node)
		var walls: Array = JSON.parse_string(str(ex.get("walls", "[]")))
		var fp: Array = JSON.parse_string(str(ex.get("footprint", "[-2,-2,2,2]")))
		var holder := Node3D.new()
		node.add_child(holder)
		for wl in walls:
			# island-local (x, y) -> model space (x, -y)
			var a := Vector3(wl[0], 0, -wl[1])
			var c := Vector3(wl[2], 0, -wl[3])
			var mid := (a + c) * 0.5
			var d := c - a
			_box(mid + Vector3(0, 1.6, 0), Vector3(d.length() + 0.1, 3.2, 0.3), -atan2(d.z, d.x), LAYER_WORLD, holder)
		var cx: float = (fp[0] + fp[2]) * 0.5
		var cy: float = (fp[1] + fp[3]) * 0.5
		_box(Vector3(cx, -0.09, -cy), Vector3(fp[2] - fp[0], 0.3, fp[3] - fp[1]), 0, LAYER_WORLD, holder)
		var roof := node.find_child("roof", true, false)
		buildings.append({"node": node, "fp": fp, "roof": roof})

func _ramp(top: Vector3, foot: Vector3, width: float) -> void:
	# a thin slab from the ground up to the deck edge (invisible, you walk on it)
	var body := StaticBody3D.new()
	body.collision_layer = LAYER_WORLD
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	var d := top - foot
	sh.size = Vector3(width, 0.2, d.length() + 0.3)
	cs.shape = sh
	body.add_child(cs)
	static_root.add_child(body)
	var mid := (top + foot) * 0.5 - Vector3(0, 0.1, 0)
	body.global_transform = Transform3D(Basis.looking_at(d.normalized(), Vector3.UP), mid)

func _extras(node: Node) -> Dictionary:
	for n in [node] + node.find_children("*", "", true, false):
		if n.has_meta("extras"):
			var e = n.get_meta("extras")
			if e is Dictionary and e.has("walls"):
				return e
	return {}

func _blockers() -> void:
	# water you can't walk into: 0.5 m strips along every shore and stream bank
	for s in data.water:
		var x0: float = s[0]
		var x1: float = s[1]
		var za: float = s[2]
		var zb: float = s[3]
		_box(Vector3((x0 + x1) * 0.5, 0, (za + zb) * 0.5), Vector3(x1 - x0, 60, abs(zb - za)), 0, LAYER_BLOCK)
	# ramps up onto the bridge and the platform, like real ones have
	for d in data.decks:
		var a := deg_to_rad(float(d.rot))
		var u := Vector3(cos(a), 0, -sin(a))
		var v := Vector3(-sin(a), 0, -cos(a))
		var yaw := atan2(-u.z, u.x)
		var c := Vector3(d.x, 0, d.z)
		var top: float = d.top
		var ends := [[-5.3, -7.8], [5.3, 7.8]] if d.kind == "bridge" else [[-1.0, -2.8]]
		for i in ends.size():
			var p0: Vector3 = c + u * ends[i][0] + Vector3(0, top, 0)
			var p1: Vector3 = c + u * ends[i][1] + Vector3(0, float(d.foot[i]) - 0.05, 0)
			_ramp(p0, p1, 2.8 if d.kind == "bridge" else 2.6)
	# fences you can't see: the water sides of the fishing platform
	for d in data.decks:
		if d.kind != "fishing spot":
			continue
		var a := deg_to_rad(float(d.rot))
		var u := Vector3(cos(a), 0, -sin(a))
		var v := Vector3(-sin(a), 0, -cos(a))
		var o := Vector3(d.x, float(d.y) + 1.2, d.z)
		var yaw := atan2(-u.z, u.x)
		for side in [-1.65, 1.65]:
			_box(o + u * 2.4 + v * side, Vector3(4.2, 2, 0.2), yaw, LAYER_BLOCK)
		_box(o + u * 4.55, Vector3(0.2, 2, 3.5), yaw, LAYER_BLOCK)

# ---------------------------------------------------------------- walking
func _navigation() -> void:
	region = NavigationRegion3D.new()
	add_child(region)
	var nm: NavigationMesh
	if ResourceLoader.exists(ISL + "nav.res"):
		nm = load(ISL + "nav.res")
	else:
		nm = bake_nav()
	region.navigation_mesh = nm

func bake_nav() -> NavigationMesh:
	var nm := NavigationMesh.new()
	nm.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS
	nm.geometry_collision_mask = LAYER_WORLD | LAYER_BLOCK
	nm.geometry_source_geometry_mode = NavigationMesh.SOURCE_GEOMETRY_ROOT_NODE_CHILDREN
	nm.cell_size = 0.15
	nm.cell_height = 0.1
	nm.agent_radius = 0.3
	nm.agent_height = 1.6
	nm.agent_max_climb = 0.5
	nm.agent_max_slope = 42
	nm.region_min_size = 8
	var src := NavigationMeshSourceGeometryData3D.new()
	NavigationServer3D.parse_source_geometry_data(nm, src, self)
	NavigationServer3D.bake_from_source_geometry_data(nm, src)
	return nm

func _player() -> void:
	player = CharacterBody3D.new()
	player.set_script(load("res://scripts/villager.gd"))
	add_child(player)
	var s: Array = data.spawn
	player.global_position = Vector3(s[0], s[1] + 0.3, s[2])
	cam = Camera3D.new()
	cam.fov = 50
	cam.far = 900
	add_child(cam)
	marker = MeshInstance3D.new()
	var tm := TorusMesh.new()
	tm.inner_radius = 0.28
	tm.outer_radius = 0.38
	marker.mesh = tm
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color("ffe9a8")
	marker.material_override = mat
	marker.visible = false
	add_child(marker)

func _process(dt: float) -> void:
	if not player:
		return
	RenderingServer.global_shader_parameter_set("player_pos", player.global_position)
	if free_cam:
		return
	# follow camera; swings gently behind you while you walk
	if player.walking():
		var behind: float = player.yaw + PI
		cam_yaw = lerp_angle(cam_yaw, behind, dt * 0.6)
	var t := player.global_position + Vector3(0, 1.3, 0)
	var off := Vector3(sin(cam_yaw) * cos(cam_pitch), sin(cam_pitch), cos(cam_yaw) * cos(cam_pitch)) * cam_dist
	cam.global_position = cam.global_position.lerp(t + off, min(1.0, dt * 6.0)) if cam.global_position != Vector3.ZERO else t + off
	cam.look_at(t)
	# inside a building: lift the roof off
	for b in buildings:
		if b.roof:
			var l: Vector3 = b.node.global_transform.affine_inverse() * player.global_position
			var inside: bool = l.x > b.fp[0] and l.x < b.fp[2] and -l.z > b.fp[1] and -l.z < b.fp[3]
			b.roof.visible = not inside
	if marker.visible and not player.walking():
		marker.visible = false

# ---------------------------------------------------------------- input
func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.pressed:
			touches[e.index] = e.position
			drag_moved = 0.0
			if touches.size() == 2:
				pinch_d = touches.values()[0].distance_to(touches.values()[1])
		else:
			if touches.size() == 1 and drag_moved < 12:
				_tap(e.position)
			touches.erase(e.index)
	elif e is InputEventScreenDrag:
		touches[e.index] = e.position
		drag_moved += e.relative.length()
		if touches.size() == 1:
			cam_yaw -= e.relative.x * 0.006
			cam_pitch = clamp(cam_pitch + e.relative.y * 0.004, 0.2, 1.3)
		elif touches.size() == 2:
			var d: float = touches.values()[0].distance_to(touches.values()[1])
			if pinch_d > 0:
				cam_dist = clamp(cam_dist * pinch_d / d, 5, 40)
			pinch_d = d
	elif e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed:
				drag_moved = 0.0
			elif drag_moved < 6:
				_tap(e.position)
		elif e.button_index == MOUSE_BUTTON_WHEEL_UP:
			cam_dist = max(5, cam_dist * 0.9)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			cam_dist = min(40, cam_dist * 1.1)
	elif e is InputEventMouseMotion and (e.button_mask & (MOUSE_BUTTON_MASK_LEFT | MOUSE_BUTTON_MASK_RIGHT)):
		drag_moved += e.relative.length()
		cam_yaw -= e.relative.x * 0.006
		cam_pitch = clamp(cam_pitch + e.relative.y * 0.004, 0.2, 1.3)

func _tap(screen: Vector2) -> void:
	var from := cam.project_ray_origin(screen)
	var to := from + cam.project_ray_normal(screen) * 600
	var q := PhysicsRayQueryParameters3D.create(from, to, LAYER_WORLD)
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	if hit.is_empty():
		return
	player.walk_to(hit.position)
	marker.global_position = hit.position + Vector3(0, 0.08, 0)
	marker.visible = true

func _hud() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	var l := Label.new()
	l.text = "Together (Godot test) · tap to walk · drag to turn · pinch or scroll to zoom"
	l.position = Vector2(16, 12)
	l.add_theme_color_override("font_color", Color(1, 1, 1))
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.6))
	l.add_theme_constant_override("outline_size", 6)
	layer.add_child(l)

# ---------------------------------------------------------------- tests (?demo=... on the web, --demo=... in the editor)
func _run_demo() -> void:
	await get_tree().physics_frame
	while NavigationServer3D.map_get_closest_point(get_world_3d().navigation_map, player.global_position) == Vector3.ZERO:
		await get_tree().physics_frame
	await get_tree().physics_frame
	if demo == "collide":
		await _collide_test()
	else:
		await _view(demo)
	if DisplayServer.get_name() == "headless":
		get_tree().quit()

func _shot(eye: Vector3, at: Vector3) -> void:
	free_cam = true
	cam.global_position = eye
	cam.look_at(at)

func _view(which: String) -> void:
	var d: Dictionary = data.decks[0]
	var a := deg_to_rad(float(d.rot))
	var u := Vector3(cos(a), 0, -sin(a))
	var v := Vector3(-sin(a), 0, -cos(a))
	var bc := Vector3(d.x, float(d.y), d.z)
	if which == "view-bridge":
		player.global_position = NavigationServer3D.map_get_closest_point(get_world_3d().navigation_map, bc - u * 9) + Vector3(0, 0.3, 0)
		await get_tree().physics_frame
		player.walk_to(NavigationServer3D.map_get_closest_point(get_world_3d().navigation_map, bc + u * 9))
		var t := 0.0
		while t < 12.0 and player.global_position.distance_to(bc) > 1.0:
			await get_tree().physics_frame
			t += 1.0 / 60.0
		player.walk_to(player.global_position)
		_shot(bc + v * 9 + u * 3 + Vector3(0, 4, 0), player.global_position + Vector3(0, 0.6, 0))
	elif which == "view-tavern":
		var b: Node3D = buildings[0].node
		player.walk_to(b.global_transform * Vector3(-1.0, 0, 0.5))
		var t := 0.0
		while t < 20.0 and player.walking():
			await get_tree().physics_frame
			t += 1.0 / 60.0
		var l: Vector3 = b.global_transform.affine_inverse() * player.global_position
		print("TAVERN inside local ", l)
		_shot(player.global_position + (b.global_transform.basis * Vector3(4, 0, 5)).normalized() * 7 + Vector3(0, 7, 0), player.global_position)
	elif which == "view-platform":
		var p2: Dictionary = data.decks[1]
		var a2 := deg_to_rad(float(p2.rot))
		var u2 := Vector3(cos(a2), 0, -sin(a2))
		var c2 := Vector3(p2.x, float(p2.top), p2.z)
		player.global_position = NavigationServer3D.map_get_closest_point(get_world_3d().navigation_map, c2 - u2 * 8) + Vector3(0, 0.3, 0)
		await get_tree().physics_frame
		player.walk_to(c2 + u2 * 3.6)
		var t := 0.0
		while t < 15.0 and player.walking():
			await get_tree().physics_frame
			t += 1.0 / 60.0
		print("PLATFORM player ", player.global_position, " deck top ", p2.top)
		var side := Vector3(-sin(a2), 0, -cos(a2))
		_shot(player.global_position + side * 7 - u2 * 2 + Vector3(0, 3.5, 0), player.global_position + Vector3(0, 0.6, 0))
	elif which == "overview":
		var b: Node3D = buildings[0].node
		_shot(b.global_position + Vector3(22, 20, 22), b.global_position)
	elif which == "closeup":
		var p := player.global_position
		_shot(p + Vector3(3.2, 1.6, 3.2), p + Vector3(0, 0.7, 0))
	print("VIEW ", which, " player ", player.global_position, " on floor ", player.is_on_floor())

func _collide_test() -> void:
	# random walks around buildings, the bridge and the platform; count steps through walls, water and railings
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var spots := []
	for b in buildings:
		spots.append(b.node.global_position)
	for d in data.decks:
		spots.append(Vector3(d.x, d.y, d.z))
	var reached := 0
	var tries := 0
	var worst := 0.0
	var worst_at := ""
	for k in 24:
		var c: Vector3 = spots[k % spots.size()]
		var a1 := rng.randf() * TAU
		var a2 := a1 + PI + rng.randf_range(-0.5, 0.5)
		var r1 := rng.randf_range(4, 9)
		var r2 := rng.randf_range(4, 9)
		var start := NavigationServer3D.map_get_closest_point(get_world_3d().navigation_map, c + Vector3(cos(a1) * r1, 0, sin(a1) * r1))
		var goal := NavigationServer3D.map_get_closest_point(get_world_3d().navigation_map, c + Vector3(cos(a2) * r2, 0, sin(a2) * r2))
		player.global_position = start + Vector3(0, 0.2, 0)
		player.velocity = Vector3.ZERO
		await get_tree().physics_frame
		player.walk_to(goal)
		tries += 1
		var t := 0.0
		while t < 12.0 and player.walking():
			await get_tree().physics_frame
			t += 1.0 / 60.0
			# how far the feet are from the ground right under them
			var q := PhysicsRayQueryParameters3D.create(player.global_position + Vector3(0, 1, 0), player.global_position + Vector3(0, -3, 0), LAYER_WORLD)
			var h := get_world_3d().direct_space_state.intersect_ray(q)
			if not h.is_empty() and t > 0.4:
				var gap: float = player.global_position.y - h.position.y
				if gap > worst:
					worst = gap
					worst_at = "%s (%s)" % [player.global_position, h.collider.get_parent().name if h.collider.get_parent() else "?"]
		if player.global_position.distance_to(goal) < 1.2:
			reached += 1
		else:
			print("MISS k ", k, " spot ", c, " from ", start, " to ", goal, " stopped at ", player.global_position, " path ", player.agent.get_current_navigation_path().size())
	print("COLLIDE reached %d of %d, highest feet above ground %.2f m at %s" % [reached, tries, worst, worst_at])
