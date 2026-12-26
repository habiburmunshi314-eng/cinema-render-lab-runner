from pathlib import Path
p=Path("src/main.js");s=p.read_text()
old="import { Ambience } from './audio/engine.js';";assert s.count(old)==1;s=s.replace(old,"")
a=s.index("    this.ambience = new Ambience({");b=s.index("    });",a)+len("    });")
s=s[:a]+"    this.ambience = {setWaterfallPosition(){},update(){},setPaused(){},dispose(){}};"+s[b:]
old="      antialias: false,";assert s.count(old)==1;s=s.replace(old,old+"\n      preserveDrawingBuffer: true,")
a=s.index("if (gateRequired()) {")
s=s[:a]+'''
const url=new URL(location.href);url.hash="manual&tier=medium";history.replaceState(null,"",url);
const payload=url.searchParams.get("payload");
if(!payload||!payload.startsWith("/_case_assets/")||payload.includes(".."))throw Error("Exact cue required");
const response=await fetch(payload);if(!response.ok)throw Error("Missing cue");
const meta=await response.json();
const selected=({"tropical_jungle_trail":.34,"dense_tropical_forest_trail":.34,"overgrown_jungle_ruins":.81,"fictional_jungle_stone_ruins":.81})[meta.cueSubject];
if(selected===undefined||meta.cueAssertion!=="illustrative"||(meta.photos||[]).length||meta.nativeSlot)throw Error("Unsupported jungle cue");
window.__CASE_META__=meta;window.__CASE_IMAGES__=[];
const game=boot();game.setPaused(true);
const note=document.createElement("div");note.textContent=selected===.34?"CONCEPTUAL TROPICAL JUNGLE TRAIL · NOT ARCHIVAL":"CONCEPTUAL OVERGROWN JUNGLE RUINS · NOT ARCHIVAL";
Object.assign(note.style,{position:"fixed",left:"3%",bottom:"3%",color:"#fff",background:"rgba(0,0,0,.48)",padding:"8px 12px",font:"600 19px Arial,sans-serif",zIndex:"999"});document.body.appendChild(note);
window.DUR=6;window.EXPLAINER_META={id:"ud30-jungle-trail",duration:6,fps:30};
window.seekTo=t=>{if(!Number.isFinite(t)||t<0||t>6)throw Error("Bad seek");const pos=selected+t*.002;game.goTo(pos);game.walker.setAuto(pos,"walk");game.walker.pitch=.1;game.step(1/30);game.render();game.renderer.getContext().finish()};
window.seekTo(0);window.READY=true;
'''
p.write_text(s)
