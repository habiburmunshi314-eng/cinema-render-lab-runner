from pathlib import Path
import sys
p=Path("src/main.js");s=p.read_text()
s=s.replace("const SHOT = Q.has('shot') || Q.has('bake') || Q.has('film');","const SHOT = true;")
a=s.index("  if (Q.has('bake')) {");b=s.index("  // ---- reflections",a)
s=s[:a]+'''  // Lab silent renderer: require the procedural bake pinned with the visual.
  const r=await fetch((import.meta.env.BASE_URL||"./")+"bake/gi.bin",{cache:"no-store"});
  if(!r.ok)throw Error("Missing pinned GI bake");
  bakeInfo=applyBake(scene,await r.arrayBuffer());
  if(!bakeInfo.ok)throw Error("GI bake does not match generated scene");
  '''+s[b:]
a=s.index("  if (Q.has('film'))");b=s.index("  state.ready = true",a)
s=s[:a]+'''  const payload=Q.get("payload");
  if(!payload||!payload.startsWith("/_case_assets/")||payload.includes(".."))throw Error("Exact cue payload required");
  const resp=await fetch(payload);if(!resp.ok)throw Error("Missing subject payload");
  const meta=await resp.json();
  if(!["modern_bedroom_at_dawn","generic_modern_bedroom_at_dawn"].includes(meta.cueSubject)||meta.cueAssertion!=="illustrative"||(meta.photos||[]).length||meta.nativeSlot)throw Error("Unsupported bedroom cue");
  window.__CASE_META__=meta;window.__CASE_IMAGES__=[];
  const note=document.createElement("div");note.textContent="CONCEPTUAL MODERN BEDROOM · NOT ARCHIVAL";
  Object.assign(note.style,{position:"fixed",left:"3%",bottom:"3%",color:"#fff",background:"rgba(0,0,0,.48)",padding:"8px 12px",font:"600 19px Arial,sans-serif",zIndex:"999"});document.body.appendChild(note);
  window.DUR=6;window.EXPLAINER_META={id:"ud30-room-at-dawn",duration:6,fps:30};
  window.seekTo=t=>{
    if(!Number.isFinite(t)||t<0||t>6)throw Error("Bad seek");
    const c=api.CAMS.bed;
    return api.shot({cam:{...c,pos:[c.pos[0]+t*.15,c.pos[1],c.pos[2]]},w:1920,h:1080,accum:1,time:2+t});
  };
  await window.seekTo(0);
  window.READY=true;
  '''+s[b:]
assert "startGame" not in s and "runFilm" not in s and "runBake" not in s and "const SHOT = true" in s
p.write_text(s)
