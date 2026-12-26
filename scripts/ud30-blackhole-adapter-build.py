from pathlib import Path
p=Path("main.js");s=p.read_text()
old="new THREE.WebGPURenderer({ antialias: true })";assert s.count(old)==1
s=s.replace(old,"new THREE.WebGPURenderer({ antialias: true, forceWebGL: true, preserveDrawingBuffer: true })")
old="renderer.init().then(() => {";assert s.count(old)==1;s=s.replace(old,"renderer.init().then(async () => {")
old="  animate();\n}).catch(err => {";assert s.count(old)==1
s=s.replace(old,'''  const q=new URLSearchParams(location.search),payload=q.get("payload");
  if(!payload||!payload.startsWith("/_case_assets/")||payload.includes(".."))throw Error("Exact cue required");
  const response=await fetch(payload);if(!response.ok)throw Error("Missing cue");
  const meta=await response.json();
  if(!["black_hole","schwarzschild_black_hole"].includes(meta.cueSubject)||meta.cueAssertion!=="illustrative"||(meta.photos||[]).length||meta.nativeSlot)throw Error("Unsupported black hole cue");
  window.__CASE_META__=meta;window.__CASE_IMAGES__=[];
  for(const el of document.body.children)if(el!==renderer.domElement)el.style.display="none";
  const note=document.createElement("div");note.textContent="CONCEPTUAL BLACK HOLE VISUAL · NOT AN OBSERVATION";
  Object.assign(note.style,{position:"fixed",left:"3%",bottom:"3%",color:"#fff",background:"rgba(0,0,0,.48)",padding:"8px 12px",font:"600 19px Arial,sans-serif",zIndex:"999"});document.body.appendChild(note);
  window.DUR=6;window.EXPLAINER_META={id:"ud30-blackhole-raymarch",duration:6,fps:30};
  window.seekTo=t=>{
    if(!Number.isFinite(t)||t<0||t>6)throw Error("Bad seek");
    camera.position.set(20*Math.sin(t*.025),-5,20*Math.cos(t*.025));camera.lookAt(0,0,0);camera.updateMatrixWorld(true);
    blackHoleSimulation.uniforms.time.value=t;blackHoleSimulation.update(0,camera);
    if(postProcessing)postProcessing.render();else renderer.render(scene,camera);
  };
  window.seekTo(0);window.READY=true;
}).catch(err => {''')
p.write_text(s)
