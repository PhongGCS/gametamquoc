#!/bin/bash
# mua động tác cho rig của <name>: anim.sh <name> <id,id,...> <out_glb_name>
A=/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/v3; D=$A/work/meshy; T=$A/tools
N=$1; IDS=$2; OUT=${3:-${N}_anims}
echo "{\"rig_task_id\": \"$(cat $D/$N.rig)\", \"action_ids\": [$IDS]}" > $D/${OUT}_anim.json
AID=$(node $T/meshy.mjs post animations $D/${OUT}_anim.json) || exit 1
echo $AID > $D/$OUT.anim
node $T/meshy.mjs wait animations $AID $D/${OUT}_anim_task.json | tail -2
/opt/homebrew/bin/python3.14 -c "
import json,urllib.request;t=json.load(open('$D/${OUT}_anim_task.json'));r=t.get('result') or {}
urllib.request.urlretrieve(r['animation_glb_url'],'$A/work/godot/glb/${OUT}.glb'); print('$OUT ok')"
