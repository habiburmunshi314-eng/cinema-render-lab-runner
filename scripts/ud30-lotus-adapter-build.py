from pathlib import Path
import re
p=Path("index.html");s=p.read_text();s,n=re.subn(r'<script type="importmap">.*?</script>',"",s,flags=re.S);assert n==1;p.write_text(s)
p=Path("src/main.js");s=p.read_text()
old="const q = new URLSearchParams(location.search);"
assert s.count(old)==1
s=s.replace(old,old+'''
q.set("w","1920");q.set("h","1080");q.set("zones","terrain,pond,bridge");q.set("scale","1");q.set("msaa","1");q.set("samples","1");q.set("shadow","2048");q.set("t","14.5");q.delete("play");
const payload=q.get("payload");
if(!payload||!payload.startsWith("/_case_assets/")||payload.includes(".."))throw Error("Exact cue required");
const response=await fetch(payload);if(!response.ok)throw Error("Missing cue");const meta=await response.json();
if(!["pink_lotus_flower_closeup","lotus_flower_pond_macro"].includes(meta.cueSubject)||meta.cueAssertion!=="illustrative"||(meta.photos||[]).length||meta.nativeSlot)throw Error("Unsupported lotus cue");
window.__CASE_META__=meta;window.__CASE_IMAGES__=[];
''')
old="} else {\n  renderAt(Number(q.get('t') ?? 0));\n}"
assert s.count(old)==1
s=s.replace(old,''' } else {
  const note=document.createElement("div");note.textContent="ILLUSTRATIVE LOTUS FLOWER · NOT A PHOTOGRAPH";
  Object.assign(note.style,{position:"fixed",left:"3%",bottom:"3%",color:"#fff",background:"rgba(0,0,0,.48)",padding:"8px 12px",font:"600 19px Arial,sans-serif",zIndex:"999"});document.body.appendChild(note);
  window.DUR=6;window.EXPLAINER_META={id:"ud30-codefilms-lotus-pond",duration:6,fps:30};
  window.seekTo=t=>{if(!Number.isFinite(t)||t<0||t>6)throw Error("Bad seek");renderAt(14.5+t*.4);};
  window.seekTo(0);window.READY=true;
}''')
p.write_text(s)
