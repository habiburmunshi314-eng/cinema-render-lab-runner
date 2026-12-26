import hashlib,json,os,sys,tarfile,wave
from pathlib import Path,PurePosixPath
src=Path(sys.argv[1]); root=Path(sys.argv[2]);root.mkdir(parents=True,exist_ok=True)
with tarfile.open(src,"r:*") as t:
 seen=set()
 for m in t.getmembers():
  rel=m.name.removeprefix("./")
  if m.isdir() and rel in ("",".","audio"):continue
  if not m.isfile() or rel in seen or not (rel=="voice_checkpoint.json" or __import__("re").fullmatch(r"audio/[0-9]{2}-(wav_path|level_callout_wav|level_room_wav)\.wav",rel)):raise SystemExit("CHECKPOINT_ARCHIVE_INVALID")
  if m.size>100_000_000:raise SystemExit("CHECKPOINT_MEMBER_TOO_LARGE")
  seen.add(rel); dest=root/rel;dest.parent.mkdir(parents=True,exist_ok=True)
  with t.extractfile(m) as f,dest.open("wb") as o:
   import shutil
   shutil.copyfileobj(f,o)
m=json.loads((root/"voice_checkpoint.json").read_text())
if m.get("lab_ref")!="6ae6c42708642f93cc1c8dbe048177355b3ede30" or m.get("voice")!="Sadachbia" or m.get("stage")!="complete" or m.get("version")!=1:raise SystemExit("CHECKPOINT_IDENTITY_INVALID")
p=m.get("phases",[])
if len(p)!=9 or m.get("script",{}).get("phases")!=p or set(m.get("files",{}))!={x[k] for x in p for k in ("wav_path","level_callout_wav","level_room_wav") if x.get(k)}:raise SystemExit("CHECKPOINT_PHASE_BINDING_INVALID")
if not p[0].get("is_intro") or not p[-1].get("is_outro") or any(x.get("is_intro") or x.get("is_outro") for x in p[1:-1]):raise SystemExit("CHECKPOINT_CASE_SHAPE_INVALID")
total=0
for i,ph in enumerate(p):
 name=ph.get("wav_path")
 if name!=f"audio/{i:02d}-wav_path.wav" or not str(ph.get("voice_engine","")).startswith("Sadachbia"):raise SystemExit("CHECKPOINT_AUDIO_BINDING_INVALID")
 f=root/name;rec=m["files"][name]
 with f.open("rb") as stream: digest=hashlib.file_digest(stream,"sha256").hexdigest()
 if digest!=rec["sha256"] or f.stat().st_size!=rec["bytes"]:raise SystemExit("CHECKPOINT_AUDIO_DIGEST_INVALID")
 with wave.open(str(f),"rb") as w:
  if w.getsampwidth()!=2 or w.getnframes()<=0:raise SystemExit("CHECKPOINT_AUDIO_FORMAT_INVALID")
  total+=w.getnframes()/w.getframerate()
old=json.loads((Path(sys.argv[3])/"voice_checkpoint.json").read_text())
aux=0
for i,ph in enumerate(p):
 name=ph["wav_path"]
 if m["files"][name]["sha256"]!=old["files"][name]["sha256"]:raise SystemExit("CHECKPOINT_MAIN_CHANGED")
 for field in ("level_callout_wav","level_room_wav"):
  if not ph.get(field):continue
  name=ph[field]
  if name!=f"audio/{i:02d}-{field}.wav" or not str(ph.get(field.replace("_wav","_voice_engine"),"")).startswith("Sadachbia"):raise SystemExit("CHECKPOINT_AUX_BINDING_INVALID")
  f=root/name;rec=m["files"][name]
  with f.open("rb") as stream:digest=hashlib.file_digest(stream,"sha256").hexdigest()
  if digest!=rec["sha256"] or f.stat().st_size!=rec["bytes"]:raise SystemExit("CHECKPOINT_AUX_DIGEST_INVALID")
  with wave.open(str(f),"rb") as w:
   if w.getsampwidth()!=2 or w.getnframes()<=0:raise SystemExit("CHECKPOINT_AUX_FORMAT_INVALID")
  aux+=1
print(f"CHECKPOINT_COMPLETE_VERIFIED=9:{aux}:7")
print("CHECKPOINT_MAIN_HASH_MATCH=9")
print(f"CHECKPOINT_MAIN_AUDIO_SECONDS={total:.1f}")
