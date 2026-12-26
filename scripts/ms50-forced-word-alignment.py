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
            # Decode overlapping short chunks independently, whether global alignment passes or not.
            from faster_whisper.audio import decode_audio
            import numpy as np
            audio=decode_audio(str(path),sampling_rate=16000)
            phase_trace["locked_script"]=text
            phase_trace["exact_tts_input"]=spoken
            phase_trace["independent_chunks"]=[]
            for a,b in [(0.,12.),(10.,22.),(20.,32.),(30.,42.),(40.,duration)]:
                clip=audio[round(a*16000):round(b*16000)]
                if len(clip)<1600:continue
                segments,_=model.transcribe_original(clip,language="hi",word_timestamps=True,beam_size=5,condition_on_previous_text=False,vad_filter=False)
                raw=[{"word":w.word,"start":round(a+w.start,3),"end":round(a+w.end,3),"probability":w.probability} for seg in segments for w in (seg.words or [])]
                slices=[]
                for n in range(0,len(clip),16000):
                    x=clip[n:n+16000].astype(float)
                    slices.append(round(float(np.sqrt(np.mean(x*x))),6))
                phase_trace["independent_chunks"].append({"start":a,"end":b,"rms_per_second":slices,"words":raw})
                print(f"ALIGN_PHASE_CHUNK={idx+1}:{round(a)}:{round(b)}:{len(raw)}",flush=True)
            # Preserve exact approved rows for all other phases; this is a diagnostic, not timing approval.
            errors+=1
            receipt["phases"].append({"index":idx,"status":"failed","reason":"independent_chunk_diagnostic"})
            trace["phases"].append(phase_trace)
            print(f"ALIGN_PHASE_FAIL={idx+1}:independent_chunk_diagnostic",flush=True)
        (out/"alignment-private-trace.json").write_text(json.dumps(trace,ensure_ascii=False),encoding="utf8")
        (out/"alignment-receipt.json").write_text(json.dumps(receipt,ensure_ascii=False),encoding="utf-8")
    assert_recovered_voice_unchanged(phases,hashes)
    print("ALIGN_SAVED_WAVS_UNCHANGED=19",flush=True)
    print(f"ALIGN_RESULT={9-errors}:9",flush=True)
    # Completed diagnostic is successful as an audit, not approval for rendering. Explicit 9:9 gate required downstream.
if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--provision-medium":provision_medium(sys.argv[2])
    else:main()
