from pathlib import Path
p=Path("src/main.js");s=p.read_text()
for line in ["import { inject as injectAnalytics } from '@vercel/analytics';","injectAnalytics({ mode: import.meta.env.DEV ? 'development' : 'production' });"]:
    assert s.count(line)==1;s=s.replace(line,"")
old="  requestAnimationFrame((t) => {\n    last = t;\n    frame(t);\n  });"
assert s.count(old)==1;s=s.replace(old,"")
needle="boot().catch((err) => {"
assert s.count(needle)==1
s=s.replace(needle,'''const url=new URL(location.href);
url.searchParams.set("quality","medium");url.searchParams.set("adaptive","0");
history.replaceState(null,"",url);
const payload=url.searchParams.get("payload");
if(!payload||!payload.startsWith("/_case_assets/")||payload.includes(".."))throw Error("Exact cue required");
const response=await fetch(payload);if(!response.ok)throw Error("Missing cue");
const meta=await response.json();
if(!["cherry_blossom_tree_canopy","sakura_tree_canopy"].includes(meta.cueSubject)||meta.cueAssertion!=="illustrative"||(meta.photos||[]).length||meta.nativeSlot)throw Error("Unsupported cherry blossom cue");
window.__CASE_META__=meta;window.__CASE_IMAGES__=[];
boot().then(()=>{
 const s=window.SAKURA;
 if(!s?.engine?.renderer)throw Error("Missing source scene");
 s.systems.player.update=()=>{};s.state.time.timeOfDay=16.0;s.state.time.daySpeed=0;s.systems.weather.setWeather?.("clear",.01);
 s.systems.post.exposureBias=.50;
 const note=document.createElement("div");note.textContent="CONCEPTUAL BLOOMING CHERRY TREE · NOT ARCHIVAL";
 Object.assign(note.style,{position:"fixed",left:"3%",bottom:"3%",color:"#fff",background:"rgba(0,0,0,.48)",padding:"8px 12px",font:"600 19px Arial,sans-serif",zIndex:"999"});document.body.appendChild(note);
 const ui=document.getElementById("ui-root");if(ui)ui.style.display="none";
 const place=t=>{s.ctx.camera.position.set(3+.06*t,1.7,7);s.ctx.camera.lookAt(0,11,0);s.ctx.camera.updateMatrixWorld(true)};
 place(0);for(let i=0;i<5;i++)s.tick(1/30);
 window.DUR=6;window.EXPLAINER_META={id:"ud30-sakura-canopy",duration:6,fps:30};
 window.seekTo=t=>{if(!Number.isFinite(t)||t<0||t>6)throw Error("Bad seek");place(t);s.tick(1/30);s.engine.renderer.getContext().finish()};
 window.seekTo(0);window.READY=true;
}).catch((err) => {''')
p.write_text(s)
p=Path("src/core/engine.js");s=p.read_text();assert s.count("preserveDrawingBuffer: false")==1;p.write_text(s.replace("preserveDrawingBuffer: false","preserveDrawingBuffer: true"))
p=Path("src/core/quality.js");s=p.read_text();assert s.count("renderScale: 0.9,")==1;p.write_text(s.replace("renderScale: 0.9,","renderScale: 1.0,").replace("pixelBudget: 1.75e6","pixelBudget: 2.15e6"))
