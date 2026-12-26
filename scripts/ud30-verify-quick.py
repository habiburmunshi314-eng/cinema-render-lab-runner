import sys,json,os,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
p=Path(sys.argv[1]);files=sorted(p.glob("frame-*.png")); assert 10<=len(files)<=15
imgs=[];thumbs=[]
for x in files:
    im=Image.open(x).convert("RGB");assert im.size==(1920,1080)
    thumb=im.resize((384,216));imgs.append(np.asarray(thumb,dtype=np.float32));thumbs.append(thumb)
motion=[float(np.mean(abs(a-b))) for a,b in zip(imgs,imgs[1:])]
std=[float(x.std()) for x in imgs]
assert min(std)>3 and max(motion)>.12, "blank or frozen preview"
sheet=Image.new("RGB",(384*5,216*((len(files)+4)//5))); 
for n,x in enumerate(thumbs):sheet.paste(x,((n%5)*384,(n//5)*216))
sheet.save(p/"proof.jpg",quality=80)
r=json.loads((p/"browser.json").read_text());assert r["frames"]==len(files);r.update(status="VISUAL_MOTION_CANDIDATE",motion=motion,nonblank_std=std,source_commit=os.environ["SOURCE_COMMIT"],license_blob=os.environ["LICENSE_BLOB"],repository=os.environ["SOURCE_REPO"])
(p/"proof.json").write_text(json.dumps(r,indent=2))
print("QUICK_PROOF_PASS="+r["id"]+":"+str(len(files)))
