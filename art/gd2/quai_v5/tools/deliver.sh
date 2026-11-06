#!/bin/sh
# deliver.sh <code> : chép 1x vào client (không đè file khác nhánh), thêm sprites_entries, ảnh duyệt
cd "$(dirname "$0")/.."
C=$1; DST=../../../client/assets/sprites
for d in down up side; do
  f=${C}_$d.png
  if [ -f $DST/$f ] && ! cmp -s $DST/$f sprites/$f && [ ! -f work/.mine_$f ]; then echo "TRÙNG TÊN $f — dừng"; exit 1; fi
  cp sprites/$f $DST/$f && touch work/.mine_$f
done
python3 - "$C" <<'P'
import json,sys,os
p='sprites_entries.json'; e=json.load(open(p)) if os.path.exists(p) else {}
for d in ('down','up','side'): e[f'{sys.argv[1]}_{d}']={"cell":[128,128],"pivot":[64,120]}
json.dump(e,open(p,'w'),indent=1,ensure_ascii=False)
P
uv run -q --python 3.12 --with pillow python tools/preview.py $C
