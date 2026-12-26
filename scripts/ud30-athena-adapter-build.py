from pathlib import Path
import re
p=Path("index.html");s=p.read_text();s,n=re.subn(r'<script type="importmap">.*?</script>',"",s,flags=re.S);assert n==1;p.write_text(s)
p=Path("src/main.js");s=p.read_text()
old="const P = new URLSearchParams(location.search);"
assert s.count(old)==1
s=s.replace(old,old+'''
const payload=P.get("payload");
if(!payload||!payload.startsWith("/_case_assets/")||payload.includes(".."))throw Error("Exact cue required");
const response=await fetch(payload);if(!response.ok)throw Error("Missing cue");const meta=await response.json();
const modes={conceptual_greek_doric_temple:2,greek_doric_temple_exterior:2,classical_greek_column_orders:3,doric_ionic_corinthian_columns:3};
const view=modes[meta.cueSubject];
if(view===undefined||meta.cueAssertion!=="illustrative"||(meta.photos||[]).length||meta.nativeSlot)throw Error("Unsupported Greek architectural model cue");
P.set("mode","still");P.set("test","temple");P.set("view",String(view));P.set("quality","preview");P.set("spp","1");P.set("w","1920");P.set("h","1080");
window.__CASE_META__=meta;window.__CASE_IMAGES__=[];
''')
old="  window.__READY = true;"
assert s.count(old)==1
s=s.replace(old,'''
  const note=document.createElement("div");note.textContent="ILLUSTRATIVE CLASSICAL GREEK ARCHITECTURE · NOT ARCHIVAL";
  Object.assign(note.style,{position:"fixed",left:"3%",bottom:"3%",color:"#fff",background:"rgba(0,0,0,.48)",padding:"8px 12px",font:"600 19px Arial,sans-serif",zIndex:"999"});document.body.appendChild(note);
  window.DUR=6;window.EXPLAINER_META={id:"ud30-athenaion-greek-architecture",duration:6,fps:30};
  const pose={...engine.shot,pos:[...engine.shot.pos],target:[...engine.shot.target]};
  window.seekTo=async t=>{
    if(!Number.isFinite(t)||t<0||t>6)throw Error("Bad seek");
    const dx=view===2?1.95:.9;
    const s={...pose,pos:[pose.pos[0]+t*dx,pose.pos[1],pose.pos[2]+t*dx*.3],time:1+t};
    return window.__renderShotObj(s,1);
  };
  await window.seekTo(0);window.__READY=true;window.READY=true;
''')
p.write_text(s)
