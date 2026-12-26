import sys,json,os
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
p=Path(sys.argv[1])
for f in p.glob("frame-*.rgba"):
    raw=f.read_bytes()
    if len(raw)==1920*1080*4:
        Image.frombytes("RGBA",(1920,1080),raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(f.with_suffix(".png"))
files=sorted([*p.glob("frame-*.png"),*p.glob("frame-*.jpg")]);imgs=[];thumbs=[];dimensions=[]
for x in files:
    im=Image.open(x).convert("RGB");dimensions.append(im.size)
    thumb=im.resize((384,216));imgs.append(np.asarray(thumb,dtype=np.float32));thumbs.append(thumb)
motion=[float(np.mean(abs(a-b))) for a,b in zip(imgs,imgs[1:])]
std=[float(x.std()) for x in imgs]
if thumbs:
    sheet=Image.new("RGB",(384*5,216*((len(files)+4)//5)))
    for n,x in enumerate(thumbs):sheet.paste(x,((n%5)*384,(n//5)*216))
    sheet.save(p/"proof.jpg",quality=80)
r=json.loads((p/"browser.json").read_text()) if (p/"browser.json").exists() else json.loads((p/"error.json").read_text()) if (p/"error.json").exists() else {}
ok=len(files)==5 and not r.get('errors') and all(x==(1920,1080) for x in dimensions) and min(std)>3 and max(motion)>.12 and not r.get("error")
r.update(id=os.environ["ID"],status="VISUAL_MOTION_CANDIDATE" if ok else "HOLD",actual_frames=len(files),motion=motion,nonblank_std=std,dimensions=dimensions,source_commit=os.environ["SOURCE_COMMIT"],license_blob=os.environ["LICENSE_BLOB"],repository=os.environ["SOURCE_REPO"])
(p/"proof.json").write_text(json.dumps(r,indent=2))
print(("QUICK_PROOF_PASS=" if ok else "QUICK_PROOF_HOLD=")+r["id"]+":"+str(len(files)))
