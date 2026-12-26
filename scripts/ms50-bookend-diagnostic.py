"""Emit only an allowlisted classification of an existing redacted private log."""
import json, re, sys
from pathlib import Path
PATTERNS = {
 "TRANSLATION": r"translat|equivalen|hindi|english|hinglish|meaning|language|bilingual",
 "SPOILER": r"spoiler|reveal|no.spoiler|final answer|give away|ending|resolution",
 "UNSUPPORTED": r"unsupported|not supported|not in (?:the |provided )?evidence|not (?:established|documented|grounded|mentioned|stated)|invent|fabricat|mislead|unsubstantiat|inaccurate|unverified",
 "FACT_DETAIL": r"number|date|year|quantit|detail|claim|fact|incorrect|contradict|specific",
 "GENERIC": r"generic|stock|clich[eé]|vague|boilerplate|not specific|repetit",
 "VISUAL_CUE": r"visual|hook.cue|anchor|first sentence|on.screen|scene",
 "WRONG_CASE_ERA": r"wrong (?:case|era|period|genre)|retained case|case title|identity|anachron|historical",
 "OUTRO_QUESTION": r"unresolved|question|conclusion|closing|outro",
 "INTRO": r"intro|opening|first sentence",
 "HYPOTHESIS": r"hypothes|speculat|inference|theor|uncertain|possibil|assert|presented as fact",
 "INVALID_REVIEW": r"no valid pass and no specific issues",
}
def classify(s):
    rows=[]
    for line in s.splitlines():
        m=re.fullmatch(r".*?\[BOOKEND_REVIEW_RETRY\]\s+([1-3])\s+(\[.*\])\s*",line)
        if not m: continue
        try:
            issues=json.loads(m.group(2))
        except (ValueError,TypeError): continue
        if not isinstance(issues,list) or not all(isinstance(i,str) for i in issues): continue
        for i,issue in enumerate(issues[:5],1):
            codes=[key for key,pattern in PATTERNS.items() if re.search(pattern,issue,re.I)]
            rows.append((int(m.group(1)),i,",".join(codes) or "OTHER"))
    return rows
def main():
    try:
        data=Path(sys.argv[1]).read_text(errors="replace")
        rows=classify(data)
    except Exception:
        print("BOOKEND_DIAGNOSTIC=READ_ERROR")
        return 2
    print("BOOKEND_DIAGNOSTIC=OK")
    print("BOOKEND_REVIEW_ROWS="+str(min(15,len(rows))))
    for a,b,c in rows[:15]:
        print(f"BOOKEND_ISSUE={a}:{b}:{c}")
    return 0
if __name__=="__main__":raise SystemExit(main())
