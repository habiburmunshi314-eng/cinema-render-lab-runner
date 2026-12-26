from pathlib import Path
from PIL import Image,ImageDraw
import re,io,random,base64
p=Path("index.html");s=p.read_text()
rng=random.Random(1817);im=Image.new("RGB",(512,256),(151,151,151));d=ImageDraw.Draw(im)
for _ in range(500):
    x=rng.randrange(512);y=rng.randrange(256);r=rng.randint(2,21);v=rng.randint(100,178)
    d.ellipse((x-r,y-r,x+r,y+r),fill=(v,v,v),outline=(max(v-18,0),)*3)
b=io.BytesIO();im.save(b,format="PNG")
s,n=re.subn(r"const MOON_MAP = '[^']+';", "const MOON_MAP = 'data:image/png;base64,"+base64.b64encode(b.getvalue()).decode()+"';",s,count=1);assert n==1
s=s.replace("https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js","./vendor/three.min.js")
old="new THREE.WebGLRenderer({ antialias: false, depth: false, stencil: false, powerPreference: 'high-performance' })"
assert s.count(old)==1;s=s.replace(old,"new THREE.WebGLRenderer({ antialias: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: true })")
before='<script src="./vendor/three.min.js"></script>'
assert s.count(before)==1
s=s.replace(before,'''<script>
window.__cloudDebug={bakeN:64,scale:.5,t:2,frozen:true,frames:1};
</script>
'''+before)
assert s.count("</body>")==1
wrapper='''<script type="module">
const payload=new URLSearchParams(location.search).get("payload");
if(!payload||!payload.startsWith("/_case_assets/")||payload.includes(".."))throw Error("Exact cue required");
const response=await fetch(payload);if(!response.ok)throw Error("Missing payload");
const meta=await response.json();
if(!["moonlit_cloud_sea","moonlit_cloudscape"].includes(meta.cueSubject)||meta.cueAssertion!=="illustrative"||(meta.photos||[]).length||meta.nativeSlot)throw Error("Unsupported moonlit cloud cue");
window.__CASE_META__=meta;window.__CASE_IMAGES__=[];
const start=performance.now();
while(!window.__done||!window.__cloudScene){if(performance.now()-start>240000)throw Error("Procedural cloud bake timeout");await new Promise(r=>setTimeout(r,80))}
const canvas=Array.from(document.querySelectorAll("canvas")).find(c=>c.width===1920&&c.height===1080);
if(!canvas)throw Error("Missing native cloud canvas");
for(const el of document.body.children)if(el!==canvas)el.style.display="none";
canvas.style.opacity="1";canvas.style.visibility="visible";canvas.style.display="block";canvas.classList.add("on");canvas.classList.remove("soft");
const note=document.createElement("div");note.textContent="CONCEPTUAL MOONLIT CLOUD SEA · NOT ARCHIVAL";
Object.assign(note.style,{position:"fixed",left:"3%",bottom:"3%",color:"#fff",background:"rgba(0,0,0,.48)",padding:"8px 12px",font:"600 19px Arial,sans-serif",zIndex:"999"});document.body.appendChild(note);
window.DUR=6;window.EXPLAINER_META={id:"ud30-nightscape-cloud-sea",duration:6,fps:30};
window.seekTo=t=>{if(!Number.isFinite(t)||t<0||t>6)throw Error("Bad seek");window.__cloudScene.setTime(2+t-1/30);window.__cloudScene.setClock(t-1/30);window.__cloudScene.advance(1/30)};
window.seekTo(0);window.READY=true;
</script>'''
p.write_text(s.replace("</body>",wrapper+"\n</body>"))
