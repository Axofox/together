extends SceneTree
# Bakes the walking mesh once and saves it (godot --headless --path godot --script res://tools/bake_nav.gd)
func _initialize() -> void:
	if FileAccess.file_exists("res://island/nav.res"):
		DirAccess.remove_absolute("res://island/nav.res")
	var main = load("res://main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	await physics_frame
	var t := Time.get_ticks_msec()
	var nm: NavigationMesh = main.bake_nav()
	print("NAV baked in ", Time.get_ticks_msec() - t, " ms, polygons ", nm.get_polygon_count())
	ResourceSaver.save(nm, "res://island/nav.res", ResourceSaver.FLAG_COMPRESS)
	quit()
