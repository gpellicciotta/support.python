"""Parse every jsonc/json example in Markdown files after stripping // comments; report counts and failures."""
import json
import re
import sys

failed = 0
for path in sys.argv[1:]:
    text = open(path, encoding="utf-8").read()
    blocks = re.findall(r"^```(jsonc?)\n(.*?)^```$", text, re.S | re.M)
    for lang, body in blocks:
        stripped = re.sub(r"\s//\s.*$", "", body, flags=re.M)
        try:
            json.loads(stripped)
        except ValueError as exc:
            failed += 1
            print(f"{path}: {lang} block failed: {exc}: {body[:60]!r}")
    print(f"{path}: {len(blocks)} blocks, {sum(1 for lang, _ in blocks if lang == 'jsonc')} jsonc")
sys.exit(1 if failed else 0)
