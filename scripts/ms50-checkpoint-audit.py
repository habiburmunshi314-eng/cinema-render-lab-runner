import hashlib,json,os,sys,tarfile,wave
from pathlib import Path,PurePosixPath
src=Path(sys.argv[1]); root=Path(sys.argv[2]);root.mkdir(parents=True,exist_ok=True)
with tarfile.open(src,"r:*") as t:
 seen=set()
 for m in t.getmembers():
  rel=m.name.removeprefix("./")
  if m.isdir() and rel in ("",".","audio"):continue
  if not m.isfile() or rel in seen or not (rel=="voice_checkpoint.json" or __import__("re").fullmatch(r"audio/[0-9]{2}-wav_path\.wav",rel)):raise SystemExit("CHECKPOINT_ARCHIVE_INVALID")
  if m.size>100_000_000:raise SystemExit("CHECKPOINT_MEMBER_TOO_LARGE")
  seen.add(rel); dest=root/rel;dest.parent.mkdir(parents=True,exist_ok=True)
  with t.extractfile(m) as f,dest.open("wb") as o:
   import shutil
   shutil.copyfileobj(f,o)
m=json.loads((root/"voice_checkpoint.json").read_text())
if m.get("lab_ref")!="9574d941842f8e445c06f5f5ca33f9d12d5a2765" or m.get("voice")!="Sadachbia" or m.get("stage")!="main" or m.get("version")!=1:raise SystemExit("CHECKPOINT_IDENTITY_INVALID")
p=m.get("phases",[])
if len(p)!=9 or m.get("script",{}).get("phases")!=p or set(m.get("files",{}))!=set(x.get("wav_path") for x in p) or len(m["files"])!=9:raise SystemExit("CHECKPOINT_PHASE_BINDING_INVALID")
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
print("CHECKPOINT_VERIFIED=main:9:7")
print(f"CHECKPOINT_MAIN_AUDIO_SECONDS={total:.1f}")
