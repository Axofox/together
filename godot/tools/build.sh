#!/bin/sh
# Import, bake the walking mesh, export the web build into site/godot/.
# GODOT=/path/to/godot sh tools/build.sh   (run from the godot/ folder)
G=${GODOT:-godot}
$G --headless --path . --import >/dev/null 2>&1
$G --headless --path . --script res://tools/bake_nav.gd 2>&1 | grep -E "NAV|SCRIPT ERROR|Parse Error"
mkdir -p ../site/godot
$G --headless --path . --export-release "Web" ../site/godot/index.html 2>&1 | grep -E "SCRIPT ERROR|Parse Error"
echo built
