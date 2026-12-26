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
