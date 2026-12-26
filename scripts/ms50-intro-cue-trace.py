"""Isolated real audio intro cue preflight. No voice synthesis, no render."""
import hashlib,json,os,re,sys,wave
from pathlib import Path
import main_v72 as mv
from engine_v72 import ms50_timed_cues as timed
from engine_v72 import v13_multistyle_50_bridge as bridge
from engine_v72.ms50_opening_pacing import take_hook_prefix
from engine_v72.ms50_voice_checkpoint import restore_complete_voice_checkpoint,assert_recovered_voice_unchanged
root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
script,models,phases,hashes=restore_complete_voice_checkpoint(root,"6ae6c42708642f93cc1c8dbe048177355b3ede30",out/"audio",expected_phases=9)
p=phases[0];bookend=p.get("ms50_bookend") or {};case=bookend.get("case")
if not p.get("is_intro") or not case or not any(x.get("entry_title")==case for x in phases[1:-1]):raise SystemExit("INTRO_CHECKPOINT_INVALID")
hookph={**p,"entry_title":case,"is_intro":False,"is_outro":False}
vd=mv._read_wav(hookph["wav_path"]).shape[0]/float(mv.SR)
keys=mv.load_all_keys()
# This adds the previously fact-reviewed bookend evidence, not any new facts.
# Neutral series/navigation language may use matching abstract visual cues,
# while concrete factual words must still pass the original strict compiler and independent reviewer.
ctx={"role":"intro","verified_bookend":bookend,
 "selected_case_evidence":next(x.get("narration_english") for x in phases[1:-1] if x.get("entry_title")==case),
 "editorial_contract":"Use the exact first-clue subject on its word onset. Generic introductory orientation, invitation or unanswered questions may use a matching neutral series-navigation or inquiry visual ONLY if no concrete subject/action is spoken there. Never represent speculation as observed fact, and never use case-title objects under unrelated spoken words. Return only real semantic discrepancies with exact recognized word indices. Do not demand literal illustrations of grammatical/connective language. Preserve the reviewed spoken script. For ASR differences, compare to both the locked Hinglish and English text; do not invent facts or ignore a real semantic mismatch."}
trace={"version":1,"bookend":bookend,"locked_hinglish":hookph["narration_hindi"],"locked_english":hookph["narration_english"],"duration":vd,"attempts":[]}
trace_path=out/"intro-cue-trace.json"
def save_trace():
 trace_path.write_text(json.dumps(trace,ensure_ascii=False),encoding="utf8")
def safe_row(r):
 if not isinstance(r,dict):return {"invalid_type":type(r).__name__}
 return {k:(str(r[k])[:500] if k not in ("start_word","end_word","word_index") else r[k] if type(r[k]) is int else None) for k in ("start_word","end_word","anchor","subject","english_beat","visual_action","assertion","word_index","reason") if k in r}
save_trace()
raw_compile=timed.compile_timed_acts
raw_plan=timed.plan_timed_phase
def reason_categories(reason):
 s=str(reason).casefold()
 patterns={"subject":r"subject|object|noun|visual.*match","translation":r"translat|hinglish|english","anchor":r"anchor|verbatim|prefix","partition":r"partition|omitted|coverage|missing word","assertion":r"assertion|hypothes|speculat|negat|fact","timing":r"onset|early|timing|duration|shorter|seconds","orientation":r"intro|navigat|generic|filler|connect|question|abstract","era_source":r"era|location|source|evidence|invent","field":r"character|nonempty|slug|exactly"}
 return ",".join(k for k,v in patterns.items() if re.search(v,s)) or "other"
def checked_compile(words,candidate,duration,expected_text):
 try:return raw_compile(words,candidate,duration,expected_text)
 except timed.CueError as e:
  trace["attempts"][-1]["validation_error"]=str(e)[:400];save_trace();print("PREFLIGHT_VALIDATION="+reason_categories(e),flush=True);raise
timed.compile_timed_acts=checked_compile
def instrumented_plan(ph,duration,planner,reviewer,**kw):
 def plan(packet):
  trace["words"]=[{"i":i,"word":w.get("word"),"start":w.get("start"),"end":w.get("end"),"probability":w.get("probability")} for i,w in enumerate(packet["words"])]
  response=planner({**packet,"bookend_context":ctx})
  rows=response.get("cues") if isinstance(response,dict) else None
  trace["attempts"].append({"cues":[safe_row(r) for r in rows[:200]] if isinstance(rows,list) else None})
  save_trace()
  return response
 def review(packet):
  verdict=reviewer({**packet,"bookend_context":ctx})
  if isinstance(verdict,dict):
   missed=verdict.get("missed_cues");rows=missed if isinstance(missed,list) else []
   trace["attempts"][-1]["review"]={"pass":verdict.get("pass") if type(verdict.get("pass")) is bool else None,"missed_cues":[safe_row(r) for r in rows[:100]]};save_trace();cats=sorted({c for r in rows if isinstance(r,dict) for c in reason_categories(r.get("reason")).split(",")})
   print(f"PREFLIGHT_REVIEW={'pass' if verdict.get('pass') is True else 'reject'}:{len(rows)}:" + (",".join(cats) or "none"),flush=True)
  else:print("PREFLIGHT_REVIEW=malformed",flush=True)
  return verdict
 return raw_plan(ph,duration,plan,reviewer=review,**kw)
timed.plan_timed_phase=instrumented_plan
print("PREFLIGHT_INTRO_START",flush=True)
try:
 acts=bridge._timed_case_acts(hookph,vd,keys,models)
 prefix=take_hook_prefix(acts,round(vd*30))
 assert_recovered_voice_unchanged(phases,hashes)
except Exception as e:
 trace["failure_type"]=type(e).__name__;trace["failure"]=str(e)[:400];save_trace();print("PREFLIGHT_FAILURE="+("cue_validation_or_review" if isinstance(e,timed.CueError) else "hook_boundary_or_runtime"),flush=True)
 raise
payload={"version":1,"lab_ref":"becf4e68eaf474f9ea91d3c922b1eefa06f7198e","voice_binding":hookph["ms50_timing_binding"],
 "script_binding":hashlib.sha256(json.dumps({"h":hookph["narration_hindi"],"e":hookph["narration_english"],"b":bookend},ensure_ascii=False,sort_keys=True).encode()).hexdigest(),
 "acts":acts,"words":hookph["ms50_timed_words"],"summary":hookph["ms50_timing_summary"],"prefix_frames":prefix[-1]["end_frame"]}
(out/"bookend-cue-preflight.json").write_text(json.dumps(payload,ensure_ascii=False),encoding="utf8")
print(f"PREFLIGHT_INTRO_PASS={len(acts)}:{len(payload['words'])}:{payload['prefix_frames']}",flush=True)
trace["passed"]=True;trace["prefix_frames"]=payload["prefix_frames"];save_trace();print("PREFLIGHT_ALL_VOICE_UNCHANGED=19",flush=True)
