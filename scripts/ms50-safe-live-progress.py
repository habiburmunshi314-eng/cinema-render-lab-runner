"""Run private child process with an allowlisted public progress stream."""
import os,re,subprocess,sys
from pathlib import Path
STAGES={
 "script_start":"Script and case research started",
 "case_contract_ok":"Case count and titles verified",
 "bookends_ok":"Intro/outro factual review passed",
 "level_hooks_ok":"Level hooks factual review passed",
 "voice_start":"Sadachbia voice synthesis started",
 "voice_qa_ok":"Sadachbia voice QA passed",
 "level_audio_ok":"Level callout audio verified",
 "voice_backup_ready":"Voice recovery checkpoint prepared",
 "timeline_ok":"Actual voice and timeline verified",
 "chart_ok":"Original Iceberg and chart prepared",
 "visual_plan_start":"Word-timed visual planning started",
 "visual_plan_ok":"Word-timed scene plan created",
 "source_assets_ok":"Scene assets and rights checks complete",
 "prep_ok":"Private preparation complete",
 "shard_ok":"Shard clips verified",
 "merge_start":"Final merge and media validation started",
 "merge_ok":"Final merge and media QA passed",
}
def safe_line(line):
 line=line.strip()
 m=re.fullmatch(r"\[MS50_PROGRESS\] stage=([a-z_]{1,32})",line)
 if m and m[1] in STAGES:return STAGES[m[1]]
 m=re.fullmatch(r"🎙️\s*\[([0-9]{1,2})/([0-9]{1,2})\]\s+Sadachbia[^\r\n]*?\s+->\s+([0-9]{1,4}\.[0-9])s\s+\([^\r\n]*\)",line)
 if m:
  idx,total=int(m[1]),int(m[2]);dur=float(m[3])
  if 1<=idx<=total<=62 and 0<dur<=600:return f"Voice phase {idx}/{total} complete ({dur:.1f}s)"
 m=re.fullmatch(r"\[MS50_PROGRESS\] cues=([0-9]{1,4})",line)
 if m and 0<int(m[1])<=5000:return f"Word-timed visual plan: {int(m[1])} cues"
 m=re.fullmatch(r"\[MS50_PROGRESS\] scene=([0-9]{1,4}):([0-9]{1,4}) phase=([0-9]{1,2})",line)
 if m:
  done,total,phase=map(int,m.groups())
  if 1<=done<=total<=5000 and 1<=phase<=62:return f"Phase {phase}: visual {done}/{total} verified"
 m=re.fullmatch(r"\[MS50_PROGRESS\] (restored_voice|preserved_voice)=([0-9]{1,2})",line)
 if m and 1<=int(m[2])<=62:return f"Saved main voice: {int(m[2])} WAVs rechecked; no main TTS"
 m=re.fullmatch(r"\[MS50_PROGRESS\] depth_asset=([0-9]{1,3}):([0-9]{1,3})",line)
 if m:
  done,total=map(int,m.groups())
  if 1<=done<=total<=180:return f"Exact cue depth visual {done}/{total} verified"
 m=re.fullmatch(r"\[MS50_PROGRESS\] restored_aux=([0-9]{1,2})",line)
 if m and 1<=int(m[1])<=62:return f"Saved level audio: {int(m[1])} WAVs rechecked; no auxiliary TTS"
 m=re.fullmatch(r"\[TIMED_CUE_(VALIDATION|REVIEW)_RETRY\] ([1-5])",line)
 if m:return f"Word-timed cue {m[1].lower()} repair {m[2]}"
 m=re.fullmatch(r"\[MS50_PROGRESS\] label_retake=([12])",line)
 if m:return f"Level label voice retry {m[1]}/2"
 m=re.fullmatch(r"\[MS50_EVIDENCE_CARDS\] added=([0-9]{1,2}) reviewed=([0-9]{1,2})",line)
 if m and 0<=int(m[1])<=int(m[2])<=48:return f"Real photo cards: {m[1]} accepted from {m[2]} reviewed"
 m=re.fullmatch(r"\[LEVEL_ROOM_DURATION_RETRY\] level=([1-5]) attempt=([1-3]) measured=([0-9]{1,3}\.[0-9]{3}) max=([0-9]{1,2}\.[0-9]{3})",line)
 if m:return f"Level {int(m[1])} room voice natural retake {int(m[2])}"
 return None
def main():
 if len(sys.argv)<4 or sys.argv[2]!="--":raise SystemExit("Usage: safe-progress log -- argv...")
 os.umask(0o077)
 path=Path(sys.argv[1])
 with path.open("wb") as log:
  proc=subprocess.Popen(sys.argv[3:],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,bufsize=0)
  seen=set()
  try:
   for raw in iter(proc.stdout.readline,b""):
    log.write(raw);log.flush()
    out=safe_line(raw.decode("utf-8",errors="replace"))
    if out and out not in seen:print(out,flush=True);seen.add(out)
   return proc.wait()
  finally:
   if proc.poll() is None:proc.terminate();proc.wait()
if __name__=="__main__":raise SystemExit(main())
