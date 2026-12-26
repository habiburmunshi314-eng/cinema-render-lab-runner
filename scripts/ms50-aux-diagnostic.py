import re,sys
from pathlib import Path
s=Path(sys.argv[1]).read_text(errors="replace")
tail=s[-24000:]
for name,num in re.findall(r'File "[^"\n]*[/\\]([A-Za-z0-9_]+\.py)", line ([0-9]{1,5})',tail):
    if name in ("matrix_v85.py","security_squad_v92.py","ms50_level_hooks.py","voice_and_whisper.py","ms50_timed_cues.py","disrupt_voice_pacer.py"):
        print("SAFE_AUX_FRAME="+name+":"+num)
checks={"LABEL_UNAVAILABLE":r"Sadachbia level/chapter callout unavailable","AUX_INVALID_FORMAT":r"Invalid level helper WAV format|Silent/invalid level helper voice|Invalid level helper WAV","ROOM_MISSING":r"Missing verified level hook|Level hook was changed after validation|Level hook evidence ID changed","ROOM_RETAKE":r"Level hook voice needs a new short, natural take|Shorter room wording|Rephrase the rejected line","ROOM_ASR":r"Missing actual audio word timestamps|Insufficient recognized words|ASR|Nonmonotonic","TYPE":r"TypeError:|AttributeError:|NameError:|KeyError:","FFMPEG":r"CalledProcessError|ffmpeg.*failed","NATURAL_AUX_MASTER":r"level helper mastering failed|Level helper audio mastering failed","NETWORK":r"rate limit|429 Too Many Requests|TimeoutError|ConnectionError","SADACHBIA_UNAVAILABLE":r"Sadachbia-only narration unavailable|alternative voice refused"}
print("SAFE_AUX_CLASS="+(",".join(k for k,v in checks.items() if re.search(v,tail,re.I)) or "UNCLASSIFIED"))
for line in tail.splitlines():
    if re.fullmatch(r"\s*(?:RuntimeError|ValueError|TypeError|KeyError|AttributeError|NameError|OSError|FileNotFoundError|RoomDurationError|CueError):.*", line):
        typ=line.strip().split(":",1)[0]
        print("SAFE_AUX_EXCEPTION="+typ)
