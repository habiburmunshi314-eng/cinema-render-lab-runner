from pathlib import Path
import re
p=Path("src/main.js");s=p.read_text()
audio="  ['audio', () => import('./audio/ambience.js'), { interactive: true }],"
assert s.count(audio)==1
s=s.replace(audio,"")
needle="const params = parseParams();"
assert s.count(needle)==1
s=s.replace(needle,'''const cuePayload=new URLSearchParams(location.search).get("payload");
if(!cuePayload||!cuePayload.startsWith("/_case_assets/")||cuePayload.includes(".."))throw Error("Exact cue payload required");
const response=await fetch(cuePayload);if(!response.ok)throw Error("Missing cue payload");
const meta=await response.json();
const selectedSite=({"fictional_drowned_observatory":"observatory","conceptual_drowned_observatory":"observatory","fictional_inverted_temple":"temple","conceptual_inverted_temple":"temple"})[meta.cueSubject];
if(!selectedSite||meta.cueAssertion!=="illustrative"||(meta.photos||[]).length||meta.nativeSlot)throw Error("Unsupported fictional landscape cue");
window.__CASE_META__=meta;window.__CASE_IMAGES__=[];
const params=parseParams();
params.shot=true;params.q="medium";params.modules=["sky","terrain","water","rocks","landmark:"+selectedSite];
params.skip=[];''')
a="requestAnimationFrame(frame);";assert s.count(a)==2
s=s.replace(a,"if (!params.shot) requestAnimationFrame(frame);")
n="  MW.ready = true;";assert s.count(n)==1
s=s.replace(n,'''  const landmark=ctx.landmarks.find(x=>x.site.id===selectedSite);
  if(!landmark?.viewpoints?.length||MW.errors.length||Object.values(MW.modules).some(m=>!m.ok))throw Error("Missing qualified landmark or module failure");
  const view=landmark.viewpoints[0];
  MW.setHour(view.hour??17.5);MW.setView(view.pos,view.look);
  const note=document.createElement("div");note.textContent=selectedSite==="observatory"?"FICTIONAL DROWNED OBSERVATORY · NOT ARCHIVAL":"FICTIONAL INVERTED TEMPLE · NOT ARCHIVAL";
  Object.assign(note.style,{position:"fixed",left:"3%",bottom:"3%",color:"#fff",background:"rgba(0,0,0,.48)",padding:"8px 12px",font:"600 19px Arial,sans-serif",zIndex:"999"});document.body.appendChild(note);
  const look=new THREE.Vector3(...view.look),base=new THREE.Vector3(...view.pos).sub(look),axis=new THREE.Vector3(0,1,0);
  window.DUR=6;window.EXPLAINER_META={id:"ud30-monolith-world",duration:6,fps:30};
  window.seekTo=t=>{
    if(!Number.isFinite(t)||t<0||t>6)throw Error("Bad seek");
    const pos=base.clone().applyAxisAngle(axis,t*.084).add(look);
    MW.setView(pos.toArray(),view.look);ctx.tick(1/30,t);ctx.render(1/30);ctx.renderer.getContext().finish();
  };
  window.seekTo(0);MW.ready=true;window.READY=true;''')
assert "import('./audio/ambience.js')" not in s
p.write_text(s)
p=Path("index.html");s=p.read_text()
s=re.sub(r'<link[^>]+(?:fonts.googleapis.com|fonts.gstatic.com)[^>]*>','',s)
p.write_text(s)
