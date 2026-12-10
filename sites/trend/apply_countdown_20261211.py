"""2026-12-11: a count written as "today <date>, N days left" went stale the next day; keep the date, drop "today"."""
import glob
import os
import re

CONTENT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "content")
PAT = re.compile(r"(?:今日|きょう)(12月\d+日)から(?!数えると)(?=[^。\"<>]{0,40}(?:あと\d+日|\d+日後))")

for path in sorted(glob.glob(os.path.join(CONTENT, "*.json"))):
    with open(path, encoding="utf-8", newline="") as fh:
        text = fh.read()
    new, n = PAT.subn(lambda m: m.group(1) + "から数えると、", text)
    new = new.replace("から数えると、、", "から数えると、")
    if n:
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(new)
        print(n, os.path.basename(path))
