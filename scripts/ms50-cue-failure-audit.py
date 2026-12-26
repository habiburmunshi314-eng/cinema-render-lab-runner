import re,sys
from pathlib import Path
s=Path(sys.argv[1]).read_text(errors="replace")
patterns={
"WORD_PARTITION":r"Cue plan is not an exact contiguous word partition",
"ANCHOR":r"Cue anchor not verbatim",
"SUBJECT":r"mapped to wrong subject",
"EARLY_CUE":r"starts too early",
"OMITTED_WORDS":r"Cue plan omitted spoken words",
"SEMANTIC_REVIEW":r"Independent per-word semantic QA rejected or missing",
"NO_STRUCTURED_CUES":r"Narration editor returned no structured cues",
"LOW_ASR_CONFIDENCE":r"Low ASR word confidence",
"ASR_GAP":r"ASR missed substantial audio",
"ASR_COUNT":r"Recognized word count differs",
"INVALID_CUE":r"Invalid cue subject/action/translation/assertion",
"TIMED_CUE_VALIDATION_RETRY":r"\[TIMED_CUE_VALIDATION_RETRY\]",
"TIMED_CUE_REVIEW_RETRY":r"\[TIMED_CUE_REVIEW_RETRY\]",
}
print("CUE_DIAGNOSTIC="+",".join(f"{k}:{len(re.findall(v,s))}" for k,v in patterns.items() if re.search(v,s)))
