from pathlib import Path
import re
for p in Path("src").rglob("*.js"):
    s=p.read_text()
    s=re.sub(r"([\x27\x22\x60])/(views|models|textures)/",r"\1./\2/",s)
    p.write_text(s)
p=Path("src/core/renderer.js");s=p.read_text()
old="const renderer = new THREE.WebGPURenderer( {"
assert s.count(old)==1
s=s.replace(old,old+" forceWebGL: true, preserveDrawingBuffer: true,")
p.write_text(s)
p=Path("src/audio/ambience.js");p.parent.mkdir(exist_ok=True);p.write_text("export class Ambience { update(){} toggle(){} }")
p=Path("index.html");s=p.read_text();s=re.sub(r'<link[^>]+https://fonts[^>]+>',"",s);assert "https://fonts" not in s;p.write_text(s)
p=Path("src/main.js");s=p.read_text()
old="const params = new URLSearchParams( location.search );"
assert s.count(old)==1
s=s.replace(old,old+'''
params.set("capture","1");params.set("video","1");params.set("q","high");params.set("ao","0");params.set("shot","ref4");params.set("view","golden-hour");
const payload=params.get("payload");
if(!payload||!payload.startsWith("/_case_assets/")||payload.includes(".."))throw Error("Exact cue required");
const response=await fetch(payload);if(!response.ok)throw Error("Missing cue");
const meta=await response.json();
if(!["modern_cliffside_living_room_at_sunset","cliffside_lounge_at_sunset"].includes(meta.cueSubject)||meta.cueAssertion!=="illustrative"||(meta.photos||[]).length||meta.nativeSlot)throw Error("Unsupported cliffside lounge cue");
window.__CASE_META__=meta;window.__CASE_IMAGES__=[];
''')
old="const dyn = { scale: 0.8, moving: 0.8"
assert s.count(old)==1;s=s.replace(old,"const dyn = { scale: 1.0, moving: 1.0")
old="window.__captureReady = true;"
assert s.count(old)==1
s=s.replace(old,'''renderer.setAnimationLoop(null);
grade.grain.value=0;
const note=document.createElement("div");note.textContent="CONCEPTUAL MODERN LOUNGE · NOT ARCHIVAL";
Object.assign(note.style,{position:"fixed",left:"3%",bottom:"3%",color:"#fff",background:"rgba(0,0,0,.48)",padding:"8px 12px",font:"600 19px Arial,sans-serif",zIndex:"999"});document.body.appendChild(note);
window.DUR=6;window.EXPLAINER_META={id:"ud30-casa-cliffside-lounge",duration:6,fps:30};
const realNow=performance.now.bind(performance);performance.now=()=>window.__vclock===undefined?realNow():1e7+window.__vclock*1000;
window.seekTo=async t=>{
  if(!Number.isFinite(t)||t<0||t>6)throw Error("Bad seek");
  const a=SHOTS.ref4,b=SHOTS.ref3,u=(2.5+t)/10;
  return window.__api.videoFrame({pos:a.pos.map((v,j)=>v+(b.pos[j]-v)*u),yaw:a.yaw+(b.yaw-a.yaw)*u,pitch:a.pitch+(b.pitch-a.pitch)*u,fov:a.fov+(b.fov-a.fov)*u},2.5+t);
};
await window.seekTo(0);await window.seekTo(0);await window.seekTo(0);window.__captureReady=true;window.READY=true;''')
p.write_text(s)
