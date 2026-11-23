#!/bin/bash
# chạy render Godot (hero-rig-render, 4.7.2 arm64): đồng bộ tools/godot → work/godot rồi chạy. run3d.sh <scene> <out dir (trong work/fr)> <job.json (res://jobs/..)>
A=/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/v3
SCENE=$1; OUT=$2; JOB=$3
mkdir -p $A/work/fr/$OUT $A/work/godot/jobs
cp $A/tools/godot/*.gd $A/tools/godot/*.gdshader $A/tools/godot/*.tscn $A/tools/godot/project.godot $A/work/godot/
docker run --rm --entrypoint bash -v $A/work/godot:/p -v $A/work/fr/$OUT:/out hero-rig-render -c "cd /p; godot --headless --import >/tmp/imp.log 2>&1 || tail -5 /tmp/imp.log; xvfb-run -a -s '-screen 0 1600x1000x24' godot --rendering-driver opengl3 --audio-driver Dummy --path /p res://$SCENE.tscn -- $JOB $4 $5 $6 2>&1 | grep -v -E '^$|V-Sync|set_use_vsync|^Godot Engine|^OpenGL'"
