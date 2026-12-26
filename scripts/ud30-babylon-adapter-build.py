from pathlib import Path
p=Path("src/world/World.ts");s=p.read_text()
old="""    const people = await loadPeople(app.renderer, (f) => progress(0.8 + 0.06 * f, 'Gathering the people of Babylon'));
    this.crowd = new Crowd(this.mats, people);
    this.crowd.build();
    this.crowd.fraction = app.quality.crowdFraction;
    this.group.add(this.crowd.group);"""
assert s.count(old)==1
s=s.replace(old,"""    // Architecture-only illustration: no people or non-CC0 motion capture.
    this.crowd = {group:new THREE.Group(),fraction:0,censers:[],crowdSpots:[],processionPos:new THREE.Vector3(),cameraClearance:0,update(){},setProcessionHead(){}} as unknown as Crowd;
    this.group.add(this.crowd.group);""")
s=s.replace("import { loadPeople } from '../characters/People';","").replace("import { Crowd } from '../characters/Crowd';","import type { Crowd } from '../characters/Crowd';")
p.write_text(s)
p=Path("src/Experience.ts");s=p.read_text();old="private listener = new THREE.AudioListener();";assert s.count(old)==1;s=s.replace(old,"private listener = new THREE.Object3D();");p.write_text(s)
p=Path("src/audio/Soundscape.ts");p.parent.mkdir(exist_ok=True);p.write_text("""export class Soundscape {
 started=false; constructor(..._a:unknown[]){} setTimeOfDay(..._a:unknown[]){} addCrowdEmitter(..._a:unknown[]){} addFireEmitter(..._a:unknown[]){} addWaterEmitter(..._a:unknown[]){} addBirdEmitter(..._a:unknown[]){} setWind(..._a:unknown[]){} setProcession(..._a:unknown[]){} update(..._a:unknown[]){} async start(){} setMuted(..._a:unknown[]){}
}""")
p=Path("src/core/Renderer.ts");s=p.read_text();assert s.count("preserveDrawingBuffer: false")==1;p.write_text(s.replace("preserveDrawingBuffer: false","preserveDrawingBuffer: true"))
p=Path("src/core/Quality.ts");s=p.read_text()
assert s.count("renderScaleMin: 0.6,")==1 and s.count("renderScaleMax: 0.85,")==1
s=s.replace("renderScaleMin: 0.6,","renderScaleMin: 1,").replace("renderScaleMax: 0.85,","renderScaleMax: 1,")
p.write_text(s)

p=Path("src/main.ts");s=p.read_text()
import re
s,n=re.subn(r"^import '@fontsource[^\n]*\n","",s,flags=re.M);assert n==4
old="const exp = new Experience();"
assert s.count(old)==1
s=s.replace(old,'''const params=new URLSearchParams(location.search),payload=params.get("payload");
if(!payload||!payload.startsWith("/_case_assets/")||payload.includes(".."))throw Error("Exact cue required");
const response=await fetch(payload);if(!response.ok)throw Error("Missing cue");const meta=await response.json();
const modes={ishtar_gate_reconstruction:"gate",babylon_ishtar_gate_exterior:"gate",babylon_processional_way_lion_relief:"lion",ishtar_gate_processional_way:"lion"};
const mode=modes[meta.cueSubject];
if(!mode||meta.cueAssertion!=="illustrative"||(meta.photos||[]).length||meta.nativeSlot)throw Error("Unsupported Babylon architecture cue");
params.set("q","low");params.set("time","golden");params.set("cam","0,19,36,0,11,-14");params.delete("tour");
history.replaceState(null,"",location.pathname+"?"+params.toString());
(window as any).__CASE_META__=meta;(window as any).__CASE_IMAGES__=[];
const exp = new Experience();''')
old="    (window as unknown as { world: unknown }).world = exp.world;"
assert s.count(old)==1
s=s.replace(old,old+'''
    const a=exp.app;
    a.renderer.setAnimationLoop(null);
    exp.rig.update=()=>undefined;exp.ui.setHidden(true);
    const note=document.createElement("div");note.textContent="ILLUSTRATIVE BABYLON RECONSTRUCTION · NOT ARCHIVAL";
    Object.assign(note.style,{position:"fixed",left:"3%",bottom:"3%",color:"#fff",background:"rgba(0,0,0,.48)",padding:"8px 12px",font:"600 19px Arial,sans-serif",zIndex:"999"});document.body.appendChild(note);
    const pose=mode==="gate"?[0,19,36]:[-6.2,2.4,150],target=mode==="gate"?[0,11,-14]:[-10.4,1.9,148],fov=mode==="gate"?50:45;
    const w=window as any;w.DUR=6;w.EXPLAINER_META={id:"ud30-babylon-ishtar-gate",duration:6,fps:30};
    w.seekTo=(t:number)=>{
      if(!Number.isFinite(t)||t<0||t>6)throw Error("Bad seek");
      a.camera.position.set(pose[0]+t*.75,pose[1],pose[2]-t*1.6);a.camera.lookAt(target[0],target[1],target[2]);a.camera.fov=fov;a.camera.updateProjectionMatrix();a.time=t+1;a.step(1/30);a.renderer.getContext().finish();
    };
    for(let i=0;i<8;i++)w.seekTo(0);
    w.READY=true;
''')
p.write_text(s)
