from pathlib import Path
p=Path("src/main.js");s=p.read_text()
old="const Q = new URLSearchParams(location.search);"
assert s.count(old)==1
s=s.replace(old,old+'''
Q.set("mode","still");Q.set("skipfirst","1");Q.set("w","1920");Q.set("h","1080");Q.set("q","preview");Q.set("spp","1");Q.set("modules","pagoda,terrain");
const payload=Q.get("payload");
if(!payload||!payload.startsWith("/_case_assets/")||payload.includes(".."))throw Error("Exact cue required");
const response=await fetch(payload);if(!response.ok)throw Error("Missing cue");
const meta=await response.json();
if(!["japanese_five_storey_pagoda","japanese_pagoda_exterior"].includes(meta.cueSubject)||meta.cueAssertion!=="illustrative"||(meta.photos||[]).length||meta.nativeSlot)throw Error("Unsupported pagoda cue");
window.__CASE_META__=meta;window.__CASE_IMAGES__=[];
''')
old="if (Q.has('skipfirst')) { status(''); window.__READY = true; return; }"
assert s.count(old)==1
s=s.replace(old,'''if (Q.has("skipfirst")) {
  status("");document.getElementById("hud")?.remove();
  const note=document.createElement("div");note.textContent="CONCEPTUAL JAPANESE PAGODA · NOT ARCHIVAL";
  Object.assign(note.style,{position:"fixed",left:"3%",bottom:"3%",color:"#fff",background:"rgba(0,0,0,.48)",padding:"8px 12px",font:"600 19px Arial,sans-serif",zIndex:"999"});document.body.appendChild(note);
  window.DUR=6;window.EXPLAINER_META={id:"ud30-golden-temple-pagoda",duration:6,fps:30};
  window.seekTo=async t=>{
    if(!Number.isFinite(t)||t<0||t>6)throw Error("Bad seek");
    const local=4.5+t*.4;
    return window.__renderView("shot=3&t="+local+"&spp=1&fi="+Math.round(t*30)+"&dof=0&ao=0");
  };
  await window.seekTo(0);window.__READY=true;window.READY=true;return;
}''')
p.write_text(s)
