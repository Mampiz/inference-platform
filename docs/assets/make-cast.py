#!/usr/bin/env python3
"""Turn the log of an e2e run into the recording of the README.

Usage: gh run view RUN_ID --log > run.log && docs/assets/make-cast.py run.log

Every event keeps the moment it really happened at. Rendering with
--idle-time-limit shortens the waits.
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

GREEN, RED, DIM, BOLD, OFF = ("\x1b[32m", "\x1b[31m", "\x1b[2m", "\x1b[1m", "\x1b[0m")
events = []
for line in open(sys.argv[1], encoding="utf-8-sig"):
    parts = line.rstrip("\n").split("\t", 2)
    if len(parts) < 3 or parts[1] != "Verify the platform":
        continue
    match = re.match(r"\ufeff?(\S+)Z (.*)", parts[2])
    if not match:
        continue
    when, text = datetime.fromisoformat(match[1][:26]).timestamp(), match[2]
    if text.startswith("##[group]Run "):
        text = f"{BOLD}$ {text[len('##[group]Run '):]}{OFF}"
    elif re.match(r"\s+PASS", text):
        text = text.replace("PASS", f"{GREEN}PASS{OFF}")
    elif re.match(r"\s+FAIL", text):
        text = text.replace("FAIL", f"{RED}FAIL{OFF}")
    elif re.match(r"\s+first answer", text):
        text = f"{DIM}{text}{OFF}"
    elif not re.match(r"\d\. |.*verified", text):
        continue
    events.append((when, text + "\r\n"))

with open(Path(__file__).parent / "verify.cast", "w") as out:
    out.write(json.dumps({"version": 2, "width": 84, "height": len(events) + 1}) + "\n")
    for when, text in events:
        out.write(json.dumps([round(when - events[0][0], 3), "o", text]) + "\n")
