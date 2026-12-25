import re,sys
from pathlib import Path
s=Path(sys.argv[1]).read_text(errors="replace")
checks={
    "ASR_SHA_MISMATCH":r"Pinned ASR SHA256 mismatch",
    "ASR_FILES_INCOMPLETE":r"Pinned ASR model incomplete",
    "ASR_HF_NETWORK_OR_DOWNLOAD":r"(?:LocalEntryNotFoundError|HfHubHTTPError|RepositoryNotFoundError|huggingface_hub.*(?:ConnectionError|HTTPError)|snapshot_download.*(?:Error|failed))",
    "DEPTH_MODEL_SHA_MISMATCH":r"Pinned licensed small depth model absent or checksum mismatch",
    "DEPTH_MODEL_HTTP_ERROR":r"HTTPError:.*(?:huggingface|model_quantized|403|429|404)",
    "MODEL_SETUP_MODULE_MISSING":r"ModuleNotFoundError",
    "SCRIPT_CASE_COUNT_CONTRACT":r"Episode target requires exact case count|case count .* exceeds cap|case cap .* below requested",
    "SCRIPT_CASE_IDENTITY_CONTRACT":r"generated case identities/order differ|explicit case plan missing|case source identity changed|chart does not exactly match",
    "SHORT_HOOK_EVIDENCE_GROUNDING":r"Hook is not grounded in the actual next retained case|evidence ID unavailable for the actual next retained case|Level hook evidence ID changed",
    "SHORT_HOOK_WORD_BUDGET":r"Level hook outside short spoken budget|short spoken budget: Hindi=|Single-level word budget repair failed",
    "SHARD_OR_MERGE_MEDIA":r"MS50_FINAL_MEDIA_QA|nonblank|frame count mismatch|audio drift|visual motion|silent waveform|frozen clip",
    "ASSET_PACK_INTEGRITY":r"PackError:|Manifest digest mismatch|Source changed|Asset digest mismatch|Unapproved.*source",
    "SHORT_HOOK_REVIEW":r"Short factual level hooks failed|Short level hooks require",
    "BOOKEND_REVIEW":r"Topic-specific bookends failed validation|Independent topic bookend review did not pass",
    "VOICE_IDENTITY_OR_SILENCE":r"voice QA blocked|wrong voice|Silent WAV|voice identity mismatch",
    "ROOM_DURATION_GUARD":r"room.*(?:overlong|5\.5|duration)|Level hook.*duration",
    "EPISODE_DURATION":r"Actual audio timeline .* outside requested",
    "ASR_ALIGNMENT":r"CueError:|actual audio.*(?:drift|timing)|ASR.*(?:mismatch|not verified)|Missing cue plan|Concrete spoken cue",
    "NATIVE_OR_DEPTH_COVERAGE":r"strict 3D prep quality gate|Timed cue exceeds|missing qualified neighboring scenes|Cue cannot be responsibly reconstructed",
    "DEPTH_IMAGE_UNAVAILABLE":r"No exact-cue illustration available|Source size/composition below quality floor|No qualified depth surface|Flat or low-depth image|Duplicate shot source",
    "DEPTH_REVIEW_REJECTED":r"Exact cue image rejected|Exact illustrated cue review unavailable|Existing Gemini vision authentication|Vision review service did not return success|Missing exact-cue review",
    "DEPTH_BUDGET":r"More than 60 exact-cue recovery assets",
    "LLM_RATE_LIMIT":r"(?:429 Too Many Requests|Resource exhausted|RESOURCE_EXHAUSTED|API quota|rate limit)",
    "CODE_IMPORT_ERROR":r"(?:ImportError|ModuleNotFoundError):",
    "CODE_RUNTIME_TYPE_ERROR":r"(?:TypeError|AttributeError|NameError|KeyError):",
    "NETWORK_TIMEOUT":r"(?:TimeoutError|ReadTimeout|ConnectTimeout|ConnectionError):",
}
tail=s[-24000:]
matches=[key for key,expr in checks.items() if re.search(expr,tail,re.I)]
# Fixed stage codes and numeric line numbers only, no arbitrary log or file contents.
known={
   "ms50_prepare_local_asr.py":"ASR_PROVISION",
   "ms50_prepare_depth.py":"DEPTH_PROVISION",
   "matrix_v85.py":"MATRIX",
   "ms50_depth_cues.py":"DEPTH_CUE",
   "ms50_timed_cues.py":"TIMED_CUE",
   "ms50_level_hooks.py":"LEVEL_HOOK",
   "ms50_opening_pacing.py":"BOOKEND",
   "v13_multistyle_50_bridge.py":"VISUAL_BRIDGE",
   "voice_and_whisper.py":"VOICE",
   "llm_and_reddit.py":"LLM",
}
frames=[]
for name,num in re.findall(r'File "[^"\n]*[/\\]([A-Za-z0-9_]+\.py)", line ([0-9]{1,5})',tail):
   if name in known: frames.append(known[name]+":"+num)
print("SAFE_STAGE_DIAGNOSTIC")
print("LEVEL_HOOK_CARDINALITY_REPAIR="+str(min(99,len(re.findall(r"\[LEVEL_HOOK_CARDINALITY_REPAIR\]",s)))))
print("BOOKEND_RETRY_COUNT="+str(min(99,len(re.findall(r"\[BOOKEND_REVIEW_RETRY\]",s)))))
print("LEVEL_HOOK_RETRY_COUNT="+str(min(99,len(re.findall(r"\[LEVEL_HOOK_REVIEW_RETRY\]",s)))))
print("CLASSIFICATION="+(",".join(matches) if matches else "UNKNOWN"))
print("KNOWN_FRAMES="+(",".join(frames[-8:]) if frames else "NONE"))
for lv,hi,en in re.findall(r"Level ([0-9]{1,2}): short spoken budget: Hindi=([0-9]{1,3}) .*?English=([0-9]{1,3})",tail)[-6:]:
    print("HOOK_WORD_COUNTS="+lv+":"+hi+":"+en)


for level,attempt,measured,max_duration in re.findall(r"\[LEVEL_ROOM_DURATION_RETRY\] level=([1-5]) attempt=([1-3]) measured=([0-9]{1,4}\.[0-9]{3}) max=([0-9]{1,3}\.[0-9]{3})",tail)[-8:]:
    print("ROOM_DURATION_COUNTS="+level+":"+attempt+":"+measured+":"+max_duration)
