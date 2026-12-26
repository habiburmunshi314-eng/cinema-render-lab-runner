from pathlib import Path
p=Path("art/build.py");s=p.read_text();older="ramp.inputs['Factor']";assert s.count(older)==1;s=s.replace(older,"(ramp.inputs.get('Factor') or ramp.inputs['Fac'])");p.write_text(s)
p=Path("src/ta-loader.js");p.write_text('export const loader={progress(){},message(text){window.__ERROR=text;},ready(fn){fn(false);}};')
p=Path("src/sound.js");p.write_text('export function makeSound(){return {muted:true,prepare(){},setMuted(){},update(){}}}')
p=Path("src/main.js");s=p.read_text();old="const Q = new URLSearchParams(location.search);";assert s.count(old)==1;s=s.replace(old,old+'\nQ.set("px","1");Q.set("skip","1");')
old="new THREE.WebGLRenderer({ canvas, antialias: false";assert s.count(old)==1;s=s.replace(old,"new THREE.WebGLRenderer({ canvas, preserveDrawingBuffer:true, antialias: false");
old="  renderer.setAnimationLoop(frame);";assert s.count(old)==1
s=s.replace(old,'''  renderer.setAnimationLoop(frame);
  api.captureFrame=(t,kind)=>{
    if(!Number.isFinite(t)||t<0||t>7||!["lagoon","waterfall"].includes(kind))throw Error("bad frame");
    renderer.setAnimationLoop(null);entered=true;view.vaz=view.vel=0;tour.on=true;tour.v=0;ease.k=0;
    const idx=kind==="lagoon"?0:5;
    tour.s=tourLen[Math.round(NT*idx/STOPS.length)]+t*2;api.stepTo=t;tPrev=t-1/30;
    frame(performance.now());renderer.getContext().finish();return renderer.domElement.toDataURL("image/png");
  };
''')
p.write_text(s)

p=Path("src/main.js");s=p.read_text()
old='Q.set("px","1");Q.set("skip","1");'
assert s.count(old)==1
s=s.replace(old,old+'''
const payload=Q.get("payload");
if(!payload||!payload.startsWith("/_case_assets/")||payload.includes(".."))throw Error("Exact cue required");
const response=await fetch(payload);if(!response.ok)throw Error("Missing cue");
const meta=await response.json();
if(!["fictional_turquoise_lagoon_pavilions","fantasy_lagoon_with_sailboats"].includes(meta.cueSubject)||meta.cueAssertion!=="illustrative"||(meta.photos||[]).length||meta.nativeSlot)throw Error("Unsupported fictional lagoon cue");
window.__CASE_META__=meta;window.__CASE_IMAGES__=[];
''')
old="  if (Q.has('nomirror')) sea.update.skip = true;"
assert s.count(old)==1
s=s.replace(old,'''  const note=document.createElement("div");note.textContent="FICTIONAL LAGOON · NOT AN ACTUAL PLACE";
  Object.assign(note.style,{position:"fixed",left:"3%",bottom:"3%",color:"#fff",background:"rgba(0,0,0,.48)",padding:"8px 12px",font:"600 19px Arial,sans-serif",zIndex:"999"});document.body.appendChild(note);
  window.DUR=6;window.EXPLAINER_META={id:"ud30-water-world-lagoon",duration:6,fps:30};
  window.seekTo=t=>{if(!Number.isFinite(t)||t<0||t>6)throw Error("Bad seek");api.captureFrame(1+t,"lagoon");};
  window.seekTo(0);window.READY=true;
'''+old)
p.write_text(s)
