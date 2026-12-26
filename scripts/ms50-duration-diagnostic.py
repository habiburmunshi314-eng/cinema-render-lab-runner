import re, sys
from pathlib import Path
s=Path(sys.argv[1]).read_text(errors="replace")
m=list(re.finditer(r"Actual audio timeline ([0-9]{1,5}\.[0-9])s outside requested ([0-9]{1,5})[–-]([0-9]{1,5})s; no render dispatch",s))
if not m:
    print("DURATION_DIAGNOSTIC=NOT_FOUND")
    raise SystemExit(1)
print("DURATION_DIAGNOSTIC=OK")
for x in m[-3:]:
    print("DURATION_NUMBERS="+":".join(x.groups()))
