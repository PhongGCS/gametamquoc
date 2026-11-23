#!/bin/bash
# chờ multi-image-to-3d → tải GLB → rig (biped|quadruped) → tải rigged + walking. Dùng: flow.sh <name> <biped|quadruped>
A=/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/v3; D=$A/work/meshy; T=$A/tools
N=$1; K=${2:-biped}; mkdir -p $D/dl
node $T/meshy.mjs wait multi-image-to-3d $(cat $D/$N.i23d) $D/${N}_i23d_task.json | tail -1
/opt/homebrew/bin/python3.14 - <<PY
import json,urllib.request
t=json.load(open('$D/${N}_i23d_task.json'))
urllib.request.urlretrieve(t['model_urls']['glb'],'$D/dl/${N}.glb')
for k,u in (t.get('thumbnail_urls') or {}).items(): urllib.request.urlretrieve(u,'$D/dl/${N}_thumb_%s.png'%k)
PY
if [ "$K" = quadruped ]; then echo "{\"input_task_id\": \"$(cat $D/$N.i23d)\", \"animation_type\": \"quadruped\"}" > $D/${N}_rig.json
else echo "{\"input_task_id\": \"$(cat $D/$N.i23d)\", \"height_meters\": 1.7}" > $D/${N}_rig.json; fi
RID=$(node $T/meshy.mjs post rigging $D/${N}_rig.json) || exit 1
echo $RID > $D/$N.rig
node $T/meshy.mjs wait rigging $RID $D/${N}_rig_task.json | tail -2
/opt/homebrew/bin/python3.14 - <<PY
import json,urllib.request
t=json.load(open('$D/${N}_rig_task.json')); r=t.get('result') or {}
urllib.request.urlretrieve(r['rigged_character_glb_url'],'$A/work/godot/glb/${N}_rigged.glb')
ba=r.get('basic_animations') or {}
if ba.get('walking_glb_url'): urllib.request.urlretrieve(ba['walking_glb_url'],'$A/work/godot/glb/${N}_walking.glb')
print('$N rig ok')
PY
