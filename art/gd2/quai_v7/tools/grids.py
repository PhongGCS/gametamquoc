import sys
from PIL import Image
fs=sys.argv[1:]
ims=[Image.open(f'work/grid_{f}.png') for f in fs]
W=Image.new('RGB',(sum(i.width for i in ims),max(i.height for i in ims)),'white')
x=0
for i in ims: W.paste(i,(x,0)); x+=i.width
W.save('/private/tmp/claude-501/-Users-phongdo-Downloads-pagoda/b5c84282-880b-4028-87aa-e742ac04308e/scratchpad/g.png')
