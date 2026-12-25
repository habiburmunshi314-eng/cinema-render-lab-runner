"""Redact credentials in private diagnostics without printing values."""
import os
import re
import sys
from pathlib import Path

src, dst = (Path(x) for x in sys.argv[1:])
text = src.read_text(encoding="utf-8", errors="replace")
secrets = set()
for key, value in os.environ.items():
    if any(term in key.upper() for term in ("API_KEY", "KEYS_POOL", "AUTH_MODES", "TOKEN", "PASSWORD", "SECRET")):
        if len(value) >= 8:
            secrets.add(value)
        for token in re.findall(r"[A-Za-z0-9_.-]{16,}", value):
            secrets.add(token)
for value in sorted(secrets, key=len, reverse=True):
    text = text.replace(value, "[REDACTED]")
text = re.sub(r"AIza[0-9A-Za-z_-]{35}|gh[pousr]_[A-Za-z0-9]{30,}|sk-[A-Za-z0-9_-]{25,}", "[REDACTED]", text)
dst.write_text(text, encoding="utf-8")
src.unlink()
