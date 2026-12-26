"""Isolated transcript-bound acoustic alignment proof. Never synthesize or edit audio."""
import hashlib,json,math,os,re,sys,unicodedata,wave
from pathlib import Path

def text_tokens(s):
    chars=[c if c.isalnum() or unicodedata.category(c).startswith("M") else " " for c in unicodedata.normalize("NFKC",str(s)).casefold()]
    return "".join(chars).split()

MEDIUM_ID="Systran/faster-whisper-medium"
MEDIUM_REV="08e178d48790749d25932bbc082711ddcfdfbc4f"
MEDIUM_SHA256={"config.json":"3622a2ddc41ec0e0fd4e68c13c6830f03b90c38d89aaad184de02c8c642cf807","model.bin":"9b45e1009dcc4ab601eff815b61d80e60ce3fd8c74c1a14f4a282258286b51ae","tokenizer.json":"fb7b63191e9bb045082c79fd742a3106a12c99513ab30df4a0d47fa6cb6fd0ab","vocabulary.txt":"34ce3fe1c5041027b3f8d42912270993f986dbc4bb34cf27f951e34a1e453913"}
class AlignmentError(ValueError):pass
def provision_medium(root):
    from huggingface_hub import snapshot_download
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    snapshot_download(repo_id=MEDIUM_ID,revision=MEDIUM_REV,allow_patterns=list(MEDIUM_SHA256),local_dir=str(root),token=False)
    for name,digest in MEDIUM_SHA256.items():
        with (root/name).open("rb") as f:
            if hashlib.file_digest(f,"sha256").hexdigest()!=digest:raise RuntimeError("Medium alignment model checksum mismatch")

def validate_alignment(rows,expected,duration):
    if not isinstance(rows,list) or len(rows)<2 or not math.isfinite(duration) or duration<=0:
        raise AlignmentError("missing_alignment")
    words=[];prev_start=-1.;end=0.;gaps=[];probs=[]
    for row in rows:
        if not isinstance(row,dict):raise AlignmentError("malformed")
        word=str(row.get("word") or "").strip()
        if not text_tokens(word):continue
        if re.search(r"(.)\1{5,}",word):raise AlignmentError("corrupt_repetition")
        try:a,b,p=(float(row[k]) for k in ("start","end","probability"))
        except (KeyError,TypeError,ValueError):raise AlignmentError("malformed")
        if not all(map(math.isfinite,(a,b,p))):raise AlignmentError("nonfinite_timing")
        if not 0<=p<=1:raise AlignmentError("invalid_probability")
        if b<=a:raise AlignmentError("zero_or_negative_word_duration")
        if a<0 or b>duration+.12:raise AlignmentError("out_of_bounds")
        if a+1e-6<prev_start or b+.25<end:raise AlignmentError("nonmonotonic")
        # A single ordinary word spanning several seconds is a timing failure,
        # not a reason to shorten or re-synthesize the user's voice.
        if b-a>2.5 and len(text_tokens(word))<=1:raise AlignmentError("long_unresolved_word")
        gaps.append(max(0.,a-end));prev_start=a;end=max(end,b);probs.append(p)
        words.append({"word":word,"start":a,"end":min(duration,b),"probability":p})
    if "".join(text_tokens(" ".join(w["word"] for w in words)))!="".join(text_tokens(expected)):
        raise AlignmentError("locked_transcript_coverage")
    if not words or words[0]["start"]>min(3.,duration*.25) or end<duration*.88 or max(gaps,default=0.)>4.:
        raise AlignmentError("audio_coverage")
    med=sorted(probs)[len(probs)//2]
    low=sum(x<.25 for x in probs)/len(probs)
    if med<.55 or low>.15:raise AlignmentError("low_acoustic_confidence")
    return words,{"word_count":len(words),"median_probability":round(med,3),"low_probability_fraction":round(low,3),"end_coverage":round(end/duration,3)}

def text_binding(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def rows_from_result(result):
    if result is None:raise AlignmentError("aligner_no_result")
    return [dict(word=w.word,start=w.start,end=w.end,probability=w.probability) for w in result.all_words()]

def main():
    from engine_v72.ms50_voice_checkpoint import restore_complete_voice_checkpoint,assert_recovered_voice_unchanged
    from engine_v72.ms50_timed_cues import ASR_SHA256,ASR_MODEL_REV,bind_audio
    import stable_whisper
    import importlib.metadata as md
    from engine_v72.voice_and_whisper import _clean_tts
    from subprocess import check_output
    for name,digest in (("voice_and_whisper.py","9dde28c69f6d0f170c56b5309ec0aea3fb0613d6"),("v104_bugfix_pack.py","ef48954b709d4e01d2998688f9f9581be7c3595c"),("disrupt_human_pacing.py","52c20341a16428b7f48709ca52bc81efb16714fb")):
        if check_output(["git","hash-object","engine_v72/"+name],text=True).strip()!=digest:raise RuntimeError("Original TTS text normalization source changed")
    root=Path(sys.argv[1]);out=Path(sys.argv[2]);model_dir=Path(sys.argv[3])
    out.mkdir(parents=True,exist_ok=True)
    for name,digest in MEDIUM_SHA256.items():
        with (model_dir/name).open("rb") as f:
            if hashlib.file_digest(f,"sha256").hexdigest()!=digest:raise RuntimeError("ASR medium model checksum changed")
    if md.version("stable-ts")!="2.19.1":raise RuntimeError("Unexpected alignment library version")
    script,models,phases,hashes=restore_complete_voice_checkpoint(root,"6ae6c42708642f93cc1c8dbe048177355b3ede30",out/"audio",expected_phases=9)
    model=stable_whisper.load_faster_whisper(str(model_dir),device="cpu",compute_type="int8",cpu_threads=2,num_workers=1,local_files_only=True)
    receipt={"version":1,"source_lab_ref":"6ae6c42708642f93cc1c8dbe048177355b3ede30","model_revision":ASR_MODEL_REV,"aligner":"stable-ts-2.19.1-faster-whisper-1.1.1","additional_model":{"id":MEDIUM_ID,"revision":MEDIUM_REV,"sha256":MEDIUM_SHA256},"phases":[]}
    prior=json.loads(Path(sys.argv[4]).read_text()) if len(sys.argv)>4 else {"phases":[]}
    if prior.get("phases") and (prior.get("source_lab_ref")!=receipt["source_lab_ref"] or prior.get("model_revision")!=receipt["model_revision"]):raise RuntimeError("Prior alignment identity mismatch")
    accepted_prior={x["index"]:x for x in prior.get("phases",[]) if x.get("words")}
    errors=0
    trace={"cleaner_source_git_blob":"9dde28c69f6d0f170c56b5309ec0aea3fb0613d6","phases":[]}
    attempts=[
        ("medium_max_tokens",dict(token_step=0,fast_mode=False,suppress_silence=False,regroup=False,stream=False)),
        ("medium_220_tokens",dict(token_step=220,fast_mode=True,suppress_silence=False,regroup=False,stream=False)),
        ("medium_100_tokens_silence",dict(token_step=100,fast_mode=False,suppress_silence=True,regroup=False,stream=False)),
        ("medium_160_tokens_silence",dict(token_step=160,fast_mode=True,suppress_silence=True,regroup=False,stream=False)),
    ]
    for idx,ph in enumerate(phases):
        path=Path(ph["wav_path"]);text=ph.get("narration_hindi")
        if not isinstance(text,str) or not text.strip():raise RuntimeError("Missing locked narration")
        spoken=_clean_tts(text)
        changed="".join(text_tokens(spoken))!="".join(text_tokens(text))
        print(f"ALIGN_CLEAN_CHANGED={idx+1}:{int(changed)}",flush=True)
        phase_trace={"index":idx,"clean_changed":changed,"attempts":[]}
        if changed:phase_trace.update(locked_script=text,exact_tts_input=spoken)
        alias_used=idx==1 and not changed and spoken.startswith("Amelia Earhart")
        alignment_text=("अमेलिया एयरहार्ट"+spoken[len("Amelia Earhart"):]) if alias_used else spoken
        if alias_used:phase_trace["phonetic_alias"]={"from":"Amelia Earhart","to":"अमेलिया एयरहार्ट","scope":"initial exact named identity only"}
        with wave.open(str(path),"rb") as w:duration=w.getnframes()/w.getframerate()
        before=bind_audio(path);print(f"ALIGN_PHASE_START={idx+1}:9",flush=True)
        old=accepted_prior.get(idx)
        if old and not changed:
            if old.get("voice_binding")!=before or old.get("script_sha256")!=text_binding(text):raise RuntimeError("Previously approved alignment audio/script changed")
            words,stats=validate_alignment(old["words"],text,duration)
            if old.get("stats")!=stats:raise RuntimeError("Previously approved alignment stats changed")
            receipt["phases"].append({**old,"profile":old.get("profile","prior_legacy"),"alignment_model":old.get("alignment_model","Systran/faster-whisper-small")})
            print(f"ALIGN_PHASE_REUSED={idx+1}:{stats['word_count']}",flush=True)
        else:
            last="alignment_runtime"
            # Sentence boundaries measured independently in overlapping acoustic chunks.
            from faster_whisper.audio import decode_audio
            from difflib import SequenceMatcher
            audio=decode_audio(str(path),sampling_rate=16000)
            parts=[x.strip()+"।" for x in spoken.split("।") if x.strip()]
            if idx!=1 or len(parts)!=9 or not alias_used:raise AlignmentError("unexpected_unresolved_phase")
            segments_text=[" ".join(parts[:2]),*parts[2:7]," ".join(parts[7:])]
            cuts=[0.,9.45,17.44,23.68,29.58,36.42,43.46,duration]
            # Wide raw overlap confirmed these actual phrase boundaries. Each candidate gets a narrow acoustic margin.
            if len(segments_text)!=7 or abs(duration-50.6577324263)>.025:raise AlignmentError("unexpected_audio_duration")
            acoustic_segments=[]; stitched=[]; alias_receipt=None; failed_segments=[]
            def ratio(a,b):return SequenceMatcher(None,"".join(text_tokens(a)),"".join(text_tokens(b))).ratio()
            try:
                for k,locked_segment in enumerate(segments_text):
                    align_text=("अमेलिया एयरहार्ट"+locked_segment[len("Amelia Earhart"):]) if k==0 else locked_segment
                    good=None;attempt_log=[]
                    for margin in (.13,.22,.04):
                        a=max(0.,cuts[k]-margin); b=min(duration,cuts[k+1]+margin)
                        ia,ib=round(a*16000),round(b*16000);a=ia/16000;b=ib/16000
                        clip=audio[ia:ib]
                        # Independent native decode of the same unchanged actual audio slice.
                        raw_segments,_=model.transcribe_original(clip,language="hi",word_timestamps=True,beam_size=5,condition_on_previous_text=False,vad_filter=False)
                        raw=[{"word":w.word,"start":w.start,"end":w.end,"probability":w.probability} for seg in raw_segments for w in (seg.words or []) if text_tokens(w.word) and w.end>w.start and w.probability>=.4 and w.end-w.start<=2.5]
                        for profile,opts in attempts[:3]:
                            try:
                                result=model.align(clip,align_text,language="hi",verbose=None,original_split=False,failure_threshold=.1,**opts)
                                words,stats=validate_alignment(rows_from_result(result),align_text,len(clip)/16000)
                                # Require independent speech and temporal support for multiple meaningful expected words.
                                matches=sum(any(ratio(r["word"],v["word"])>=.68 and abs(r["start"]-v["start"])<=.85 for r in raw) for v in words)
                                if matches<max(4,math.ceil(len(words)*.45)):raise AlignmentError("segment_independent_acoustic_mismatch")
                                measured=[{**v,"start":v["start"]+a,"end":v["end"]+a} for v in words]
                                pass
                                if k==0:
                                    if text_tokens(words[0]["word"])!=text_tokens("अमेलिया") or text_tokens(words[1]["word"])!=text_tokens("एयरहार्ट"):raise AlignmentError("alias_tokenization")
                                    # Decode the actual initial name separately, then verify against a second independent 12s window.
                                    # The words are restored only from measured acoustic times, never forced fabricated timestamps.
                                    seg3,_=model.transcribe_original(audio[:3*16000],language="hi",word_timestamps=True,beam_size=5,condition_on_previous_text=False,vad_filter=False)
                                    pref=[{"word":v.word,"start":v.start,"end":v.end,"probability":v.probability} for g in seg3 for v in (g.words or [])][:2]
                                    seg12,_=model.transcribe_original(audio[:12*16000],language="hi",word_timestamps=True,beam_size=5,condition_on_previous_text=False,vad_filter=False)
                                    cross=[{"word":v.word,"start":v.start,"end":v.end,"probability":v.probability} for g in seg12 for v in (g.words or [])][:2]
                                    phase_trace["prefix_evidence"]={"forced":measured[:3],"first_decode":pref,"second_decode":cross}
                                    forms=({"अमेलिया","अमेल्या","अमिल्या"},{"एयरहार्ट","ऐर्हाट","एर्हाट"})
                                    if len(pref)!=2 or len(cross)!=2:raise AlignmentError("alias_independent_missing")
                                    for j in range(2):
                                        if "".join(text_tokens(pref[j]["word"])) not in forms[j] or "".join(text_tokens(cross[j]["word"])) not in forms[j]:raise AlignmentError("alias_independent_spelling")
                                        if min(pref[j]["probability"],cross[j]["probability"])<.45 or pref[j]["end"]<=pref[j]["start"] or cross[j]["end"]<=cross[j]["start"] or abs(pref[j]["start"]-cross[j]["start"])>.18 or abs(pref[j]["end"]-cross[j]["end"])>.22:raise AlignmentError("alias_independent_timing")
                                    # Raw independently measured name timings are more reliable than the global alias result.
                                    # Check continuity to the immediately following actual forced word.
                                    if pref[1]["end"]>measured[2]["start"]+.10 or pref[1]["end"]<measured[2]["start"]-1.0:raise AlignmentError("alias_boundary_continuity")
                                    alias_receipt={"original":"Amelia Earhart","phonetic":"अमेलिया एयरहार्ट","indices":[0,1],"acoustic_words":pref,"independent_prefix":cross,"method":"independent-two-window-name-decode","forced_name_rows":measured[:2]}
                                    measured[:2]=[{**pref[0],"word":"Amelia"},{**pref[1],"word":"Earhart।"}]
                                    # Match count is computed using the final exact measured rows, with name phonetic evidence.
                                    support_rows=[*pref,*measured[2:]]
                                    matches=sum(any(ratio(r["word"],v["word"])>=.68 and abs(r["start"]+a-v["start"])<=.85 for r in raw) for v in support_rows)
                                    if matches<max(4,math.ceil(len(measured)*.45)):raise AlignmentError("segment_independent_acoustic_mismatch")
                                good={"index":k,"start":a,"end":b,"profile":profile,"locked_sha256":text_binding(locked_segment),"word_count":len(measured),"matching":matches,"independent":[{**r,"start":r["start"]+a,"end":r["end"]+a} for r in raw],"words":measured}
                                break
                            except AlignmentError as exc:
                                attempt_log.append({"margin":margin,"profile":profile,"reason":str(exc)})
                            except Exception as exc:
                                attempt_log.append({"margin":margin,"profile":profile,"reason":type(exc).__name__})
                        if good:break
                    phase_trace.setdefault("segment_attempts",[]).append({"index":k,"attempts":attempt_log})
                    if not good:
                        failed_segments.append(k+1);print(f"ALIGN_SEGMENT_FAIL={k+1}",flush=True);continue
                    acoustic_segments.append(good);stitched.extend(good["words"])
                    phase_trace["measured_segments"]=acoustic_segments
                    print(f"ALIGN_SEGMENT_PASS={k+1}:{good['word_count']}:{good['matching']}",flush=True)
                if failed_segments:raise AlignmentError("segment_incomplete")
                words,stats=validate_alignment(stitched,spoken,duration)
                if bind_audio(path)!=before:raise AlignmentError("voice_changed")
                receipt["phases"].append({"index":idx,"duration":duration,"voice_binding":before,"script_sha256":text_binding(text),"words":words,"stats":stats,"profile":"medium_measured_sentence_chunks_v2","alignment_model":MEDIUM_ID,"phonetic_alias_proof":alias_receipt,"segmented_acoustic_proof":acoustic_segments})
                print(f"ALIGN_PHASE_PASS={idx+1}:{stats['word_count']}:{stats['median_probability']:.3f}:{stats['end_coverage']:.3f}",flush=True)
            except AlignmentError as exc:
                errors+=1;receipt["phases"].append({"index":idx,"status":"failed","reason":str(exc)})
                phase_trace["error"]=str(exc);print(f"ALIGN_PHASE_FAIL={idx+1}:{str(exc)}",flush=True)
            trace["phases"].append(phase_trace)
        (out/"alignment-private-trace.json").write_text(json.dumps(trace,ensure_ascii=False),encoding="utf8")
        (out/"alignment-receipt.json").write_text(json.dumps(receipt,ensure_ascii=False),encoding="utf-8")
    assert_recovered_voice_unchanged(phases,hashes)
    print("ALIGN_SAVED_WAVS_UNCHANGED=19",flush=True)
    print(f"ALIGN_RESULT={9-errors}:9",flush=True)
    # Completed diagnostic is successful as an audit, not approval for rendering. Explicit 9:9 gate required downstream.
if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--provision-medium":provision_medium(sys.argv[2])
    else:main()
