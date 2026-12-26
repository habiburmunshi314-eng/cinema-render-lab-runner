from pathlib import Path
p=Path("src/main.js");s=p.read_text()
for line in ["import { UI, UI_CSS } from './ui.js';", "import { AudioEngine, renderSoundtrack, encodeWav } from './audio/audio.js';"]:
    assert s.count(line)==1;s=s.replace(line,"")
a=s.index("  // Film soundtrack");b=s.index("  // Debug: fraction",a);s=s[:a]+s[b:]
a=s.index("// Live audio:");s=s[:a]
old="const params = new URLSearchParams(location.search);";assert s.count(old)==1
s=s.replace(old,old+"\nparams.set('render','1');params.set('q','rt');params.set('scale','1');params.set('msaa','2');")
old="rt: { cloudDiv: 2, detailFoot: 50, steps: 80, lightSteps: 5, lightDetail: 2, blend: 0.14, msaa: 4, hdr: 'r11g11b10f', check: true, fft: [256, 256, 128, 128], angular: 400, upSteps: 2 }"
assert s.count(old)==1
s=s.replace(old,"rt: { cloudDiv: 3, detailFoot: 75, steps: 56, lightSteps: 4, lightDetail: 2, blend: 0.14, msaa: 2, hdr: 'r11g11b10f', check: false, fft: [256, 256, 128, 128], angular: 400, upSteps: 2 }")
s+=r'''
// Lab wrapper: silent, conceptual open ocean at sunset only. No source footage/audio.
const payload=params.get("payload");
if(!payload||!payload.startsWith("/_case_assets/")||payload.includes(".."))throw Error("Exact cue payload required");
const resp=await fetch(payload);if(!resp.ok)throw Error("Missing subject payload");
const meta=await resp.json();
if(!["sunset_ocean","calm_ocean_at_sunset","open_ocean_at_sunset"].includes(meta.cueSubject)||meta.cueAssertion!=="illustrative"||(meta.photos||[]).length||meta.nativeSlot)throw Error("Unsupported ocean cue");
window.__CASE_META__=meta;window.__CASE_IMAGES__=[];
const note=document.createElement("div");note.textContent="CONCEPTUAL OPEN OCEAN AT SUNSET · NOT ARCHIVAL";
Object.assign(note.style,{position:"fixed",left:"3%",bottom:"3%",color:"#fff",background:"rgba(0,0,0,.48)",padding:"8px 12px",font:"600 19px Arial,sans-serif",zIndex:"999"});document.body.appendChild(note);
window.DUR=6;window.EXPLAINER_META={id:"ud30-open-water-sunset",duration:6,fps:30};
app.resize(1920,1080);
window.seekTo=t=>{if(!Number.isFinite(t)||t<0||t>6)throw Error("Bad seek");app.filmFrame(2+t,1/30,2);app.gl.finish();};
window.seekTo(0);window.READY=true;
'''
assert 'AudioEngine' not in s and 'filmAudio' not in s and 'requestAnimationFrame(loop)' not in s
p.write_text(s)
