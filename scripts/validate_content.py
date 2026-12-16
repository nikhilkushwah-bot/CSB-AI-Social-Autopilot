#!/usr/bin/env python3
"""Validate a content-record.json file without requiring third-party packages."""
import json
import sys
from pathlib import Path

path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("templates/content-record.json")
data = json.loads(path.read_text(encoding="utf-8"))
required = ["topic", "hook", "voiceover_script", "scenes", "instagram", "youtube", "qa", "status"]
missing = [key for key in required if key not in data]
if missing:
    print("Missing keys:", ", ".join(missing))
    raise SystemExit(1)
if not isinstance(data["scenes"], list) or not data["scenes"]:
    print("Scenes must be a non-empty list.")
    raise SystemExit(1)
print("Content record structure: OK")
print("Note: this validates structure only; it does not generate or publish videos.")
