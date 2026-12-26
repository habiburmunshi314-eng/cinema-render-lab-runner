from pathlib import Path
p=Path("src/main.js");s=p.read_text()
old="forceWebGL:new URLSearchParams(location.search).has('webgl'),powerPreference:'high-performance'"
assert s.count(old)==1;s=s.replace(old,old+",preserveDrawingBuffer:true")
old="renderer.setAnimationLoop(frame);worker.postMessage({type:'pause',value:paused});"
assert s.count(old)==1
s=s.replace(old,"""worker.postMessage({type:'pause',value:false});
  navigation.setView(selectedView,true);
  const baseX=navigation.position.x;
  const note=document.createElement("div");note.textContent="CONCEPTUAL COASTAL WATER SIMULATION · NOT ARCHIVAL";
  Object.assign(note.style,{position:"fixed",left:"3%",bottom:"3%",color:"#fff",background:"rgba(0,0,0,.48)",padding:"8px 12px",font:"600 19px Arial,sans-serif",zIndex:"999"});document.body.appendChild(note);
  $('interface').style.display="none";
  window.DUR=6;window.EXPLAINER_META={id:"ud30-coastal-shore",duration:6,fps:30};
  window.seekTo=t=>{if(!Number.isFinite(t)||t<0||t>6)throw Error("Bad seek");navigation.position.x=baseX+.66*t;frame(last+1000/30)};
  window.seekTo(0);window.READY=true;""")
assert s.rstrip().endswith("init();")
s=s.rstrip()[:-len("init();")]+'''
const url=new URL(location.href);url.searchParams.set("webgl","1");history.replaceState(null,"",url);
const payload=url.searchParams.get("payload");
if(!payload||!payload.startsWith("/_case_assets/")||payload.includes(".."))throw Error("Exact cue required");
const response=await fetch(payload);if(!response.ok)throw Error("Missing cue");
const meta=await response.json();
const selectedView=({"rocky_shoreline_waves":"shore","coastal_shoreline_waves":"shore","breaking_coastal_swells":"breaker","coastal_breaking_waves":"breaker"})[meta.cueSubject];
if(!selectedView||meta.cueAssertion!=="illustrative"||(meta.photos||[]).length||meta.nativeSlot)throw Error("Unsupported coastal cue");
window.__CASE_META__=meta;window.__CASE_IMAGES__=[];
init();
'''
p.write_text(s)
